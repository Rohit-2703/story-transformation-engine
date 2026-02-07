"""Generates complete narrative from transformed elements"""
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, List, Any, Tuple
from openai import OpenAI
from src.utils.prompts import SCENE_GENERATION_PROMPT, TITLE_GENERATION_PROMPT
from src.utils.retry import retry_api_call
import config


class StoryAssembler:
    """Assembles transformed elements into narrative"""
    
    def __init__(self, client: OpenAI):
        self.client = client
    
    def generate_scene(
        self,
        act_summary: str,
        characters: Dict[str, Dict[str, Any]],
        universe: Dict[str, Any],
        themes: List[Dict[str, Any]],
        scene_purpose: str,
        style_profile: Dict[str, Any],
    ) -> str:
        """Generate a scene for the story"""
        # Ensure scene_purpose is always a string
        if isinstance(scene_purpose, dict):
            scene_purpose = scene_purpose.get('event_description', str(scene_purpose))
        else:
            scene_purpose = str(scene_purpose)
        
        if config.VERBOSE:
            print(f"  Generating scene: {scene_purpose[:40]}...")
        
        # Select relevant characters
        main_chars = {
            k: {
                'original_name': v.get('original_name'),
                'new_name': v.get('new_name'),
                'new_role': v.get('new_role'),
                'preserved_traits': v.get('preserved_traits', {}),
            }
            for k, v in list(characters.items())[:4]
        }

        prompt = SCENE_GENERATION_PROMPT.format(
            act_summary=act_summary,
            characters=json.dumps(main_chars),
            universe=json.dumps(universe.get('world_rules', {})),
            themes=json.dumps([t['theme'] for t in themes[:3]]),
            scene_purpose=scene_purpose,
            style_profile=json.dumps(style_profile),
        )
        
        try:
            response = retry_api_call(
                lambda: self.client.chat.completions.create(
                    model=config.MODEL,
                    messages=[
                        {
                            "role": "system",
                            "content": (
                                "You are a skilled narrative writer.\n\n"
                                "You are currently writing in the following narrative style profile:\n"
                                f"{json.dumps(style_profile, indent=2)}\n\n"
                                "CRITICAL REQUIREMENTS:\n"
                                "1. You MUST write a scene that directly depicts the specific plot event provided in the user's prompt. "
                                "This is not optional—the scene must show that exact event happening.\n"
                                "2. Always follow the style profile for tone, emotional intensity, dialogue, "
                                "cultural elements, and preferred set pieces.\n"
                                "3. The style profile should guide HOW you write the scene, but the plot event determines WHAT happens."
                            ),
                        },
                        {"role": "user", "content": prompt},
                    ],
                    temperature=getattr(config, 'SCENE_GENERATION_TEMPERATURE', 0.85),
                    max_tokens=600,
                ),
                operation_name=f"Scene generation: {scene_purpose[:40]}..."
            )
            
            scene = response.choices[0].message.content.strip()
            return scene
            
        except Exception as e:
            from src.utils.error_messages import get_user_friendly_error
            if config.VERBOSE:
                friendly_msg = get_user_friendly_error(
                    e,
                    f"generating scene for plot event: {scene_purpose[:50]}...",
                    scene_purpose=scene_purpose[:50]
                )
                print(f"⚠ Warning: {friendly_msg}")
                print(f"   Using fallback scene description")
            else:
                print(f"⚠ Warning: Scene generation failed, using fallback")
            return f"[Scene: {scene_purpose}]\n{act_summary}"
    
    def generate_scenes_for_acts(
        self,
        transformed_acts: List[Dict[str, Any]],
        characters: Dict[str, Dict[str, Any]],
        universe: Dict[str, Any],
        themes: List[Dict[str, Any]],
        style_profile: Dict[str, Any],
    ) -> Dict[int, List[str]]:
        """Generate key scenes for each act"""
        scenes_by_act: Dict[int, List[str]] = {}

        # Prepare all scene tasks
        tasks: List[Tuple[int, int, Dict[str, Any], str]] = []
        for act in transformed_acts:
            act_num = act.get('act_number')
            if config.VERBOSE:
                print(f"Generating scenes for Act {act_num}")

            key_events = act.get('key_events', [])
            num_scenes = 2 if act_num in [1, 5] else 3

            for idx, event in enumerate(key_events[:num_scenes]):
                tasks.append(
                    (
                        act_num,
                        idx,
                        act,
                        event,
                    )
                )

        # Generate scenes in parallel
        with ThreadPoolExecutor(max_workers=config.MAX_PARALLEL_REQUESTS) as executor:
            future_to_meta = {
                executor.submit(
                    self.generate_scene,
                    act_summary=act.get('new_summary', ''),
                    characters=characters,
                    universe=universe,
                    themes=themes,
                    scene_purpose=(
                        event.get('event_description', '') if isinstance(event, dict) 
                        else str(event)
                    ) or str(event),
                    style_profile=style_profile,
                ): (act_num, idx)
                for act_num, idx, act, event in tasks
            }

            # Initialize scene containers
            for act in transformed_acts:
                act_num = act.get('act_number')
                scenes_by_act[act_num] = []

            # Collect scene results
            for future in as_completed(future_to_meta):
                act_num, idx = future_to_meta[future]
                try:
                    scene = future.result()
                except Exception as e:
                    print(f"Unexpected error generating scene for Act {act_num}: {e}")
                    scene = "[Scene generation failed]"

                # Resize list if needed
                while len(scenes_by_act[act_num]) <= idx:
                    scenes_by_act[act_num].append("")
                scenes_by_act[act_num][idx] = scene

        return scenes_by_act
    
    def generate_title(
        self,
        original_title: str,
        original_summary: str,
        transformed_acts: List[Dict[str, Any]],
        transformed_characters: Dict[str, Dict[str, Any]],
        universe: Dict[str, Any],
        style_profile: Dict[str, Any],
    ) -> str:
        """Generate a compelling title for the transformed story"""
        if config.VERBOSE:
            print("Generating title...")
        
        # Get main characters
        main_chars = []
        for char in list(transformed_characters.values())[:3]:
            name = char.get('new_name', '')
            role = char.get('new_role', '')
            if name:
                main_chars.append(f"{name} ({role})" if role else name)
        characters_str = ", ".join(main_chars) if main_chars else "Unknown characters"
        
        # Get first act summary
        first_act_summary = transformed_acts[0].get('new_summary', '') if transformed_acts else ''
        
        # Get universe description
        universe_desc = universe.get('description', '')
        
        # Get style name
        style_name = style_profile.get('name', '')
        
        prompt = TITLE_GENERATION_PROMPT.format(
            original_title=original_title,
            original_summary=original_summary[:500],  # Limit length
            characters=characters_str,
            first_act_summary=first_act_summary[:300],  # Limit length
            universe_description=universe_desc,
            style_name=style_name,
        )
        
        try:
            response = retry_api_call(
                lambda: self.client.chat.completions.create(
                    model=config.MODEL,
                    messages=[
                        {
                            "role": "system",
                            "content": "You are a skilled title generator for stories. Generate compelling, evocative titles that capture the essence of narratives."
                        },
                        {"role": "user", "content": prompt},
                    ],
                    temperature=0.8,
                    max_tokens=50,
                ),
                operation_name="Title generation"
            )
            
            title = response.choices[0].message.content.strip()
            # Remove quotes if present
            title = title.strip('"\'')
            return title
            
        except Exception as e:
            if config.VERBOSE:
                print(f"⚠ Warning: Title generation failed: {e}")
                print("   Using fallback title")
            # Fallback to simple concatenation
            style_first_word = style_profile.get('name', '').split()[0] if style_profile.get('name') else ''
            universe_first = universe_desc.split(',')[0] if universe_desc else ''
            if style_first_word and universe_first:
                return f"{original_title} — {style_first_word} {universe_first}"
            elif style_first_word:
                return f"{original_title} — {style_first_word}"
            else:
                return original_title
    
    def assemble_complete_story(
        self,
        title: str,
        transformed_acts: List[Dict[str, Any]],
        scenes_by_act: Dict[int, List[str]],
        characters: Dict[str, Dict[str, Any]],
        universe: Dict[str, Any],
        style_profile: Dict[str, Any],
    ) -> str:
        """Assemble all elements into complete narrative"""
        if config.VERBOSE:
            print("Assembling complete narrative...")
        
        # Build story structure
        story_parts = {
            'title': title,
            'acts': [
                {
                    'number': act.get('act_number'),
                    'summary': act.get('new_summary'),
                    'scenes': scenes_by_act.get(act.get('act_number'), []),
                }
                for act in transformed_acts
            ],
            'closing': self._create_closing(transformed_acts[-1], characters, style_profile),
        }
        
        # Build narrative
        narrative = self._build_narrative(story_parts)
        
        if config.VERBOSE:
            word_count = len(narrative.split())
            print(f"✓ Story assembled: {word_count} words")
        
        return narrative
    
    def _create_closing(
        self,
        last_act: Dict[str, Any],
        characters: Dict[str, Dict[str, Any]],
        style_profile: Dict[str, Any],
    ) -> str:
        """Create closing"""
        # Find protagonist
        protagonist = None
        for char in characters.values():
            if char.get('role') == 'protagonist' or char.get('role') == 'deuteragonist':
                protagonist = char
                break
        if not protagonist:
            for char in characters.values():
                if char.get('original_name'):
                    protagonist = char
                    break
        if not protagonist and characters:
            protagonist = list(characters.values())[0]

        protagonist_name = protagonist.get('new_name', 'The protagonist') if protagonist else "The protagonist"
        
        # Generate closing based on style
        tone = style_profile.get("narrative_tone", "grounded").lower()
        emotional_intensity = style_profile.get("emotional_intensity", "moderate").lower()
        custom_desc = style_profile.get("custom_description", "")
        
        if "bollywood" in (style_profile.get("name") or "").lower() or "melodramatic" in tone:
            return (
                f"The music had stopped, but its echo clung to the hall like the memory of a promise. {protagonist_name} was gone, "
                "leaving garlands, broken vows, and a silence that no apology could fill.\n\n"
                "Parents, rivals, and bystanders stood in the wreckage of their own expectations, "
                "forced at last to see the cost of pride spoken in the language of grief.\n\n"
                "Some tragedies end with forgiveness. This one ended with an empty seat at every future celebration."
            )
        elif "gothic" in (style_profile.get("name") or "").lower() or "atmospheric" in tone:
            return (
                f"The house would stand for another hundred years, its windows blank and watching. {protagonist_name}'s name "
                "fell out of stories, but the chill in the corridor where they once stood never quite left.\n\n"
                "In the end, it was not curses or omens that doomed them, but choices made in rooms with no witnesses. "
                "The world moved on. The walls remembered."
            )
        elif "anime" in (style_profile.get("name") or "").lower() or "poetic" in tone or "bittersweet" in custom_desc.lower():
            return (
                f"Like the station's artificial seasons, {protagonist_name} had learned that some cycles were meant to complete themselves. "
                "The nebula outside still burned with the same light it had shown on the day they first understood what duty truly meant.\n\n"
                "They had chosen honor over desire, and in that choice, found something harder-won than happiness: "
                "the knowledge that some loves, like stars, shine brightest when observed from a distance.\n\n"
                "The work continued. The story had changed them, but the light—the light remained constant."
            )
        else:
            # Default closing
            return (
                f"The systems continued their cycles, indifferent to the choices made and the sacrifices given. {protagonist_name} "
                "stood at the edge of what they'd changed—no longer a myth of control, but a reminder that even rigged systems can be rewritten.\n\n"
                "The world would move on to the next crisis, the next launch, the next fall from grace. "
                "But in quiet corners and late-night conversations, people would point back to this moment and say: "
                "that was when the story stopped obeying the old rules."
            )
    
    def _build_narrative(self, story_parts: Dict[str, Any]) -> str:
        """Build complete narrative from parts"""
        narrative = f"# {story_parts['title']}\n\n"
        
        for i, act in enumerate(story_parts['acts']):
            narrative += f"## Act {act['number']}\n\n"
            
            # Add scenes
            for j, scene in enumerate(act['scenes']):
                narrative += f"{scene}\n\n"
                
                # Add transition between scenes
                if j < len(act['scenes']) - 1:
                    narrative += "---\n\n"
            
            # Add transition between acts
            if i < len(story_parts['acts']) - 1:
                narrative += f"\n"
        
        narrative += f"\n---\n\n{story_parts['closing']}"
        
        return narrative
    
    def create_metadata_report(
        self,
        original_story: str,
        transformed_characters: Dict[str, Dict[str, Any]],
        transformed_acts: List[Dict[str, Any]],
        universe: Dict[str, Any]
    ) -> str:
        """Create metadata report"""
        report = "# TRANSFORMATION METADATA\n\n"
        report += f"**Source Story:** {original_story}\n"
        report += f"**Target Universe:** {universe.get('description', 'Unknown')}\n\n"
        
        report += "## Character Transformations\n\n"
        for char in transformed_characters.values():
            report += f"- **{char.get('original_name')}** → **{char.get('new_name')}**\n"
            report += f"  - Role: {char.get('new_role', 'Unknown')}\n"
            if 'preserved_traits' in char:
                traits = list(char['preserved_traits'].keys())[:3]
                report += f"  - Key Traits: {', '.join(traits)}\n"
            report += "\n"
        
        report += "## Plot Structure\n\n"
        for act in transformed_acts:
            report += f"**Act {act.get('act_number')}:** {act.get('original_name')} → {act.get('new_summary', '')[:100]}...\n\n"
        
        report += "## Universe Rules\n\n"
        if 'world_rules' in universe:
            for rule, desc in universe['world_rules'].items():
                report += f"- **{rule.title()}:** {desc}\n"
        
        return report
