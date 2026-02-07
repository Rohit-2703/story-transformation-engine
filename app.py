import json
from pathlib import Path
from typing import Dict, Any

import streamlit as st

from engine import StoryTransformationEngine
from src.utils.validators import StorySchemaValidator
from src.utils.styles import validate_style_key, build_custom_style_profile, validate_custom_style_profile
from src.utils.error_messages import get_user_friendly_error, ErrorMessageFormatter
from src.extractors.character_list_extractor import CharacterListExtractor


EXAMPLE_STORIES = {
    "Ramayana (Epic)": "data/ramayana_base.json",
    "Romeo & Juliet (Play)": "data/romeo_juliet_base.json",
    "Nosferatu (Film)": "data/nosferatu_base.json",
}

EXAMPLE_UNIVERSES = {
    "Cyberpunk Corporate Espionage (2089)": "Cyberpunk Corporate Espionage (2089) - Megacorporations dominate, AI warfare, neon cities, digital consciousness",
    "Rival AI Research Labs": "Near-future academic-industrial complex where rival AI labs compete for breakthroughs under political and ethical pressure",
    "Solar-Punk Floating City": "Solar-punk floating city where bio-engineered ecosystems, community-driven governance, and climate-tech define power and conflict",
    "Mumbai Family Business Feud": "Modern Mumbai family-run conglomerates locked in a bitter corporate feud, where weddings, festivals, and boardrooms are all battlegrounds",
    "Noir Megacity Underworld": "Rain-soaked, neon-flickering megacity where detectives, fixers, and syndicates trade secrets and favors in the shadows",
    "Deep-Space Fleet War": "Interstellar armadas, contested wormholes, and fragile political alliances on the brink of total war",
}

STYLE_OPTIONS = {
    "Cyberpunk Corporate Thriller (grounded, tense)": "cyberpunk_corporate_thriller",
    "Bollywood Tragic Romance (big emotions, family + society)": "bollywood_tragic_romance",
    "Gothic Horror (slow-burn dread)": "gothic_horror",
    # Additional labels can still map onto the same base profiles
    "Noir Detective Drama": "cyberpunk_corporate_thriller",
    "Light-hearted Adventure with Emotional Peaks": "bollywood_tragic_romance",
}


def build_story_json_from_text(title: str, text: str) -> Dict[str, Any]:
    """Convert free-form text to structured story format"""
    text = text.strip()
    if not title:
        title = "Custom Story"

    # Use sentence splits for key events
    raw_sentences = [s.strip() for s in text.replace("\n", " ").split(".") if s.strip()]
    key_events = raw_sentences[:4] if raw_sentences else ["Inciting situation", "Rising tension", "Climax", "Resolution"]

    story: Dict[str, Any] = {
        "title": title,
        "source_type": "custom",
        "origin": "User-provided narrative",
        "summary": text,
        "structure": {
            "acts": [
                {
                    "act_number": 1,
                    "name": "Core Narrative",
                    "summary": text,
                    "key_events": key_events,
                }
            ]
        },
        # Characters populated via LLM extraction
        "characters": [],
        "themes": [
            {
                "theme": "Conflict and Change",
                "description": "Characters or forces in tension leading to change",
                "manifestations": [],
            },
            {
                "theme": "Choice and Consequence",
                "description": "Decisions create meaningful outcomes",
                "manifestations": [],
            },
        ],
        "conflicts": [
            {
                "type": "unspecified",
                "description": "Core tensions implied by the narrative",
                "stakes": "Emotional and situational stakes derived from the story",
            }
        ],
        "symbolic_elements": [],
    }

    # Extract characters using LLM
    try:
        extractor = CharacterListExtractor()
        extracted_chars = extractor.extract_characters(text)
        story["characters"] = extracted_chars
        if not extracted_chars:
            # Log warning but don't use st.warning here since this may be called outside Streamlit context
            print("WARNING: Character extraction returned no characters. DNA validation will be skipped.")
        else:
            print(f"✓ Extracted {len(extracted_chars)} characters from custom story")
    except Exception as e:
        # If character extraction fails, fall back gracefully to an empty character list.
        import traceback
        print(f"ERROR: Character extraction failed: {e}")
        print(f"Traceback: {traceback.format_exc()}")
        print("WARNING: Proceeding without structured characters. DNA extraction and validation will be skipped.")
        story["characters"] = []

    return story


def main():
    st.set_page_config(page_title="Story Transformation Engine", layout="wide")
    st.title("Story Transformation Engine")
    st.write(
        "Reimagine classic or custom stories in new universes while preserving their narrative DNA."
    )

    col_source, col_universe = st.columns(2)

    # --- Source story selection ---
    with col_source:
        st.subheader("1. Source Story")
        st.markdown(
            "_This is the narrative whose **characters, conflicts, and themes** you want to preserve in a new setting._"
        )
        source_mode = st.radio(
            "Choose source story type:",
            ["Use example story", "Paste your own story"],
            index=0,
            help="Example stories are pre-structured JSON files. Pasting your own text lets you quickly prototype with any story.",
        )

        source_story_path = None
        custom_story_json = None

        if source_mode == "Use example story":
            example_label = st.selectbox(
                "Example stories:",
                list(EXAMPLE_STORIES.keys()),
                help=(
                    "Pick a classic, pre-structured story. The engine will keep its core character arcs "
                    "and themes while changing the universe and narrative style."
                ),
            )
            source_story_path = EXAMPLE_STORIES[example_label]
            st.caption(f"Selected: {example_label}")
        else:
            custom_title = st.text_input(
                "Story title",
                value="My Custom Story",
                help="Used in the final transformed title and metadata.",
            )
            custom_text = st.text_area(
                "Paste your story (1–5 paragraphs)",
                height=220,
                help=(
                    "Write or paste the story you want to transform. Clear conflicts and a rough beginning–middle–end "
                    "help the engine create stronger plots."
                ),
            )
            if custom_text.strip():
                # Note: Character extraction will happen when the button is clicked, not here
                # This is just to show the user that their input is ready
                custom_story_json = {"title": custom_title, "text": custom_text}
                st.caption("Your story will be auto-structured into acts, themes, and conflicts when you click Generate.")

    # --- Target universe selection + style ---
    with col_universe:
        st.subheader("2. Target Universe")
        st.markdown(
            "_This defines **where** your story is reimagined: technology level, power structures, and key locations._"
        )
        universe_mode = st.radio(
            "Choose universe type:",
            ["Use example universe", "Write your own universe description"],
            index=0,
            help="Example universes are rich presets. A custom description lets you define your own world rules.",
        )

        target_universe_description = ""
        if universe_mode == "Use example universe":
            uni_label = st.selectbox(
                "Example universes:",
                list(EXAMPLE_UNIVERSES.keys()),
                help=(
                    "Choose a predefined world. This changes the setting, technology, and sources of power "
                    "while keeping the original story’s emotional DNA."
                ),
            )
            target_universe_description = EXAMPLE_UNIVERSES[uni_label]
            st.caption(f"Selected: {uni_label}")
        else:
            target_universe_description = st.text_area(
                "Describe your target universe",
                value="Near-future world with pervasive AI systems and shifting power structures.",
                height=220,
                help=(
                    "Describe the world’s technology, culture, sources of power, and typical conflicts. "
                    "The clearer this is, the more coherent and specific the transformed world will feel."
                ),
            )

        st.subheader("3. Narrative Style")
        st.markdown(
            "_This controls **how** the story feels on the page: tone, emotional loudness, dialogue, and cultural texture._"
        )
        style_mode = st.radio(
            "How do you want to specify the narrative style?",
            ["Use example style", "Modify example style", "Create custom style from scratch"],
            index=0,
            help=(
                "**Use example style**: Pick a predefined style (fastest option).\n"
                "**Modify example style**: Start with a preset and add your own description.\n"
                "**Create custom style**: Build your own style profile with full control over all fields."
            ),
        )

        target_style = "cyberpunk_corporate_thriller"
        style_overrides: Dict[str, Any] | None = None
        custom_style_profile: Dict[str, Any] | None = None

        if style_mode == "Use example style":
            style_label = st.selectbox(
                "Choose target narrative style:",
                list(STYLE_OPTIONS.keys()),
                index=0,
                help=(
                    "Each style profile changes tone (restrained vs melodramatic), how characters speak, "
                    "and what kind of big scenes (public confrontations, quiet duels, rituals, etc.) the story favors."
                ),
            )
            target_style = STYLE_OPTIONS[style_label]
            st.caption(
                "Example: Bollywood tragic romance → bigger emotions, family pressure, public showdowns; "
                "Gothic horror → slow dread, secrets, and atmosphere."
            )
        elif style_mode == "Modify example style":
            base_style_label = st.selectbox(
                "Base style to start from:",
                list(STYLE_OPTIONS.keys()),
                index=0,
                help=(
                    "Pick the closest preset (e.g., Bollywood tragic romance), then refine it with your own description below."
                ),
            )
            target_style = STYLE_OPTIONS[base_style_label]
            custom_style_text = st.text_area(
                "Describe your narrative style (tone, emotion, dialogue, cultural flavor, typical big scenes)",
                height=180,
                help=(
                    "Explain how you want the story to *feel*: how intense emotions should be, how people talk, "
                    "what cultural details matter, and what kind of big moments you expect (wedding showdowns, "
                    "courtroom reversals, quiet tragedies, etc.)."
                ),
            )
            if custom_style_text.strip():
                style_overrides = {"custom_description": custom_style_text.strip()}
        else:  # Create custom style from scratch
            st.info(
                "Build your own style profile by filling in all fields below. "
                "This gives you complete control over how the story will be written."
            )
            
            custom_name = st.text_input(
                "Style name",
                value="My Custom Style",
                help="A descriptive name for your custom style (e.g., 'Noir Detective Drama', 'Light-hearted Adventure')",
            )
            
            custom_tone = st.text_area(
                "Narrative tone",
                value="",
                height=80,
                help=(
                    "Describe the overall writing tone (e.g., 'grounded but tense', 'openly emotional and heightened', "
                    "'atmospheric and slow-burn'). This affects the prose style."
                ),
                placeholder="Example: grounded but tense, with a mix of quiet reflection and sharp action",
            )
            
            custom_emotion = st.text_input(
                "Emotional intensity",
                value="",
                help=(
                    "How big should emotions be? (e.g., 'medium-high', 'very high', 'high but internalized'). "
                    "This controls how directly emotions are expressed."
                ),
                placeholder="Example: medium-high but often expressed through subtext",
            )
            
            st.markdown("**Dialogue guidelines** (one per line):")
            dialogue_text = st.text_area(
                "How should characters speak?",
                value="",
                height=100,
                help=(
                    "List guidelines for dialogue style, one per line. "
                    "Examples: 'short, pointed lines', 'declarative, quotable lines', 'formal or archaic touches'"
                ),
                placeholder="short, pointed lines\ntechnical slang\ncharacters rarely say exactly what they feel",
            )
            dialogue_guidelines = [line.strip() for line in dialogue_text.split("\n") if line.strip()]
            
            st.markdown("**Cultural elements** (one per line):")
            cultural_text = st.text_area(
                "What cultural/setting details should appear?",
                value="",
                height=100,
                help=(
                    "List cultural elements, settings, or details to include, one per line. "
                    "Examples: 'neon-drenched cityscapes', 'family gatherings and festivals', 'old mansions and storms'"
                ),
                placeholder="megacorporations as feudal powers\nneon-drenched cityscapes\nboardrooms and data centers",
            )
            cultural_elements = [line.strip() for line in cultural_text.split("\n") if line.strip()]
            
            st.markdown("**Set piece patterns** (one per line):")
            set_pieces_text = st.text_area(
                "What types of big scenes should the story favor?",
                value="",
                height=100,
                help=(
                    "List types of major scenes or moments, one per line. "
                    "Examples: 'stealth infiltrations', 'major public confrontations', 'night-time revelations'"
                ),
                placeholder="stealth infiltrations\nhigh-stakes negotiations\ndigital heists with real-world stakes",
            )
            set_piece_patterns = [line.strip() for line in set_pieces_text.split("\n") if line.strip()]
            
            # Build custom style profile if all fields are provided
            if (custom_name.strip() and custom_tone.strip() and custom_emotion.strip() and 
                dialogue_guidelines and cultural_elements and set_piece_patterns):
                try:
                    custom_style_profile = build_custom_style_profile(
                        name=custom_name,
                        narrative_tone=custom_tone,
                        emotional_intensity=custom_emotion,
                        dialogue_guidelines=dialogue_guidelines,
                        cultural_elements=cultural_elements,
                        set_piece_patterns=set_piece_patterns,
                    )
                    st.success("✓ Custom style profile created")
                except Exception as e:
                    friendly_error = get_user_friendly_error(
                        e,
                        "building custom style profile"
                    )
                    st.error(friendly_error)
            elif custom_name.strip() or custom_tone.strip() or custom_emotion.strip():
                st.warning("⚠ Please fill in all style fields to create a custom style profile.")

    st.markdown("---")
    run_button = st.button("Generate Transformed Story", type="primary")

    if run_button:
        if not target_universe_description.strip():
            st.error("Please provide a target universe description.")
            return
        
        # Validate style profile before proceeding
        if custom_style_profile:
            # Validate custom style profile
            is_valid, error_message = validate_custom_style_profile(custom_style_profile)
            if not is_valid:
                st.error(f"**Invalid custom style profile:**\n\n{error_message}")
                st.info("Please ensure all required fields are filled in correctly.")
                return
        else:
            # Validate predefined style key
            is_valid, error_message = validate_style_key(target_style)
            if not is_valid:
                st.error(f"**Invalid style profile:**\n\n{error_message}")
                st.info("Please select a valid style from the dropdown or use a custom description with a valid base style.")
                return

        try:
            engine = StoryTransformationEngine()
        except ValueError as e:
            error_msg = str(e)
            if "API key" in error_msg.lower() or "openai" in error_msg.lower():
                st.error(
                    "**OpenAI API Key Not Configured**\n\n"
                    "The OpenAI API key is required to run transformations.\n\n"
                    "**How to fix:**\n"
                    "1. Create a `.env` file in the project root\n"
                    "2. Add: `OPENAI_API_KEY=your-key-here`\n"
                    "3. Or set the environment variable: `export OPENAI_API_KEY=your-key-here`\n\n"
                    "Get your API key from: https://platform.openai.com/api-keys"
                )
            else:
                st.error(f"**Configuration Error:**\n\n{error_msg}")
            st.code(str(e))
            return

        with st.spinner("Transforming story... this may take a few minutes."):
            # Choose or build source story
            if custom_story_json is not None:
                # Build the full story JSON with character extraction
                full_story_json = build_story_json_from_text(
                    custom_story_json.get("title", "Custom Story"),
                    custom_story_json.get("text", "")
                )
                
                # Validate the generated story JSON before proceeding
                is_valid, error_message = StorySchemaValidator.validate_story_schema(full_story_json)
                if not is_valid:
                    st.error(f"**Story validation failed:**\n\n{error_message}")
                    st.info(
                        "The story structure is invalid. Please ensure your story text has clear narrative elements. "
                        "The system will attempt to auto-structure it, but some stories may need manual adjustment."
                    )
                    return
                
                # Write to a temporary JSON file and feed it into the existing pipeline
                tmp_path = Path("data/custom_story_ui.json")
                tmp_path.write_text(json.dumps(full_story_json, indent=2), encoding="utf-8")
                source_path = str(tmp_path)
            else:
                source_path = source_story_path or "data/ramayana_base.json"
                
                # Validate example story as well (in case file is corrupted)
                try:
                    with open(source_path, 'r', encoding='utf-8') as f:
                        example_story = json.load(f)
                    is_valid, error_message = StorySchemaValidator.validate_story_schema(example_story)
                    if not is_valid:
                        st.error(f"**Example story validation failed:**\n\n{error_message}")
                        st.info("The selected example story file appears to be corrupted or invalid.")
                        return
                except FileNotFoundError as e:
                    formatter = ErrorMessageFormatter()
                    st.error(formatter.format_file_error(
                        e, source_path, "reading"
                    ))
                    return
                except Exception as e:
                    friendly_error = get_user_friendly_error(
                        e,
                        "loading example story",
                        file_path=source_path,
                        file_operation="reading"
                    )
                    st.error(friendly_error)
                    return

            try:
                results = engine.transform_story(
                    source_story_path=source_path,
                    target_universe_description=target_universe_description,
                    output_dir="outputs/ui_run",
                    target_style=target_style,
                    style_overrides=style_overrides,
                    custom_style_profile=custom_style_profile,
                )
            except ValueError as e:
                # Catch validation errors from the engine - these are already user-friendly
                error_str = str(e)
                if "Invalid story JSON schema" in error_str:
                    st.error(f"**Story Validation Error**\n\n{error_str}")
                    st.info(
                        "💡 **Tip:** Make sure your story has all required fields:\n"
                        "- title, structure.acts (with act_number, name, summary, key_events)\n"
                        "- characters (can be empty), themes, conflicts\n\n"
                        "See example stories in the dropdown for reference."
                    )
                elif "Invalid style profile" in error_str or "Invalid custom style profile" in error_str:
                    st.error(f"**Style Validation Error**\n\n{error_str}")
                    st.info(
                        "💡 **Tip:** Select a valid style from the dropdown, or ensure all custom style fields are filled."
                    )
                else:
                    st.error(f"**Validation Error**\n\n{error_str}")
                return
            except Exception as e:
                # Catch all other errors and format them nicely
                friendly_error = get_user_friendly_error(
                    e, 
                    "story transformation",
                    phase="Transformation Pipeline"
                )
                st.error(friendly_error)
                
                # Show expandable details for debugging
                with st.expander("🔍 Technical Details (for debugging)"):
                    import traceback
                    st.code(traceback.format_exc())
                return

        st.success("Transformation complete.")

        # --- Display outputs ---
        st.subheader("Transformed Story")
        st.markdown(results["story"])

        with st.expander("Transformation Metadata"):
            st.markdown(results["metadata"])

        with st.expander("Character DNA (if available)"):
            st.json(results.get("character_dna", {}))

        with st.expander("Universe Design"):
            st.json(results.get("universe", {}))

        with st.expander("Transformed Characters"):
            st.json(results.get("characters", {}))

        with st.expander("Transformed Plot Acts"):
            st.json(results.get("acts", []))


if __name__ == "__main__":
    main()

