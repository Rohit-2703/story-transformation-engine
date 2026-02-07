"""Prompt templates"""

DNA_EXTRACTION_PROMPT = """You are a narrative analysis expert. Extract the core "DNA" of this character for story transformation purposes.

Character Name: {character_name}
Character Summary Data (name, role, archetype, core traits, motivations, relationships, arc): {character_data}

Extract and return a JSON object with:
1. personality_core: 5-7 fundamental personality traits that define this character
2. motivation_drivers: What fundamentally drives this character's decisions
3. relationship_patterns: How they relate to others (leadership style, loyalty patterns, etc.)
4. transformation_constraints: What aspects MUST be preserved for the character to remain recognizable
5. archetype_signature: The core archetype pattern (e.g., "reluctant hero", "tragic villain")
6. emotional_signature: How this character expresses emotion (stoic acceptance, fierce resistance, quiet dignity, etc.)
7. vulnerability_patterns: When and how this character shows vulnerability or emotional weakness
8. internal_conflict_style: How this character handles impossible choices or moral dilemmas

Return ONLY valid JSON, no additional text."""

UNIVERSE_DESIGN_PROMPT = """You are a world-building expert. Design a coherent universe for story transformation.

Target Universe: {universe_description}
Source Story Themes (names only): {themes}
Source Conflicts (type + short description): {conflicts}

Design and return a JSON object with:
1. world_rules: Core rules/physics of this universe (technology, society, power structures)
2. conflict_mechanisms: How conflicts manifest in this world (corporate warfare, tech battles, etc.)
3. power_structures: Hierarchies and systems of power
4. key_locations: Important places and their significance
5. transformation_logic: How source elements map to this universe

Return ONLY valid JSON, no additional text."""

CHARACTER_TRANSFORMATION_PROMPT = """Transform this character into the target universe while preserving their DNA.

Character DNA (JSON):
{character_dna}

Original Context (brief story summary): {original_context}
Target Universe (description, world rules, power structures, key mappings): {target_universe}

Transform and return a JSON object with:
1. new_name: Character's name in new universe
2. new_role: Their position/occupation
3. preserved_traits: How original traits manifest in new context
4. relationship_mappings: How their relationships translate
5. arc_adaptation: How their character arc fits the new world

Return ONLY valid JSON, no additional text."""

PLOT_TRANSFORMATION_PROMPT = """Transform this plot beat/act into the target universe while preserving narrative structure and themes, and aligning with the target narrative style.

Original Act (number, name, summary, key events):
{act_data}

Transformed Characters (original name, new name/role, preserved traits): {characters}
Target Universe (description, world rules, key locations, mappings): {universe}
Themes to Preserve (with descriptions): {themes}
Target Narrative Style Profile (tone, emotional intensity, dialogue, set pieces): {style_profile}
Critical Moments from Original Story (use when they make sense for this act): {critical_moments}

Transform and return a JSON object with:
1. new_summary: The act in the new universe (concise, not verbose)
2. key_events: Transformed events that parallel the original - VARY the types of obstacles:
   - Mix external conflicts (security, tech barriers) with internal conflicts (moral dilemmas, loyalty tests, strategic choices)
   - Vary action types: some hacking, some dialogue confrontations, some stealth, some ethical decisions
3. theme_manifestation: How original themes appear in new context - MUST show themes through character actions/choices, NOT just state them. Be specific about what characters DO that demonstrates each theme.
4. conflict_evolution: How conflicts develop in this act - include both plot progression AND character development
5. character_moments: Key moments that reveal character through action/choice, not just dialogue

CRITICAL REQUIREMENTS:
- Themes must be SHOWN through character actions/choices, not stated or mentioned
- If any critical moments from the original story fit this act, adapt them (suggestively, not forced) - preserve their emotional state and thematic significance
- Add moral complexity when appropriate. Heroes should face hard choices. Avoid making obstacles purely technical.

Return ONLY valid JSON, no additional text."""

SCENE_GENERATION_PROMPT = """Generate a vivid scene for the transformed story that reflects the target narrative style.

Act Summary: {act_summary}
Characters Involved: {characters}
Universe Context: {universe}
Themes: {themes}
REQUIRED PLOT EVENT TO DEPICT: {scene_purpose}
Target Narrative Style Profile: {style_profile}

CRITICAL REQUIREMENT: You MUST write a scene that directly depicts the specific plot event described in "REQUIRED PLOT EVENT TO DEPICT" above. This is not a suggestion—this is the exact story beat you must show happening in this scene. Do not write about other events or generic action. Write about THIS specific event.

Write a compelling scene (300-400 words) that:
1. DIRECTLY SHOWS the plot event from "REQUIRED PLOT EVENT TO DEPICT" happening—this is the core requirement
2. Follows the narrative tone and emotional intensity described in the style profile
3. Adapts dialogue to the style profile's guidelines (how characters speak, how directly they express emotion)
4. Uses cultural elements and set-piece patterns from the style profile whenever appropriate
5. Shows emotional reactions through action, dialogue, and internal thought—don't just state emotions
6. Makes internal conflict visible through character choices, hesitation, or conflicting actions—not just dialogue
7. For scenes involving injustice or cruelty, SHOW the injustice/cruelty happening—don't just mention it happened
8. Shows character vulnerability when appropriate—through their actions, not just words
9. Shows characters in action with SHARP, style-appropriate dialogue
10. Varies sentence length and rhythm - avoid monotone pacing
11. Focuses on ONE key moment with clarity, not sprawling description

CRITICAL: Let the style profile drive how big the emotions are, how public confrontations feel, and how family/society/rituals or equivalent style elements show up. But above all, you MUST depict the specific plot event provided. Show emotions and conflicts, don't just tell about them.

Write in an engaging narrative style with strong character voices. Return only the scene text."""

CRITICAL_MOMENT_EXTRACTION_PROMPT = """You are a narrative analysis expert. Extract critical emotional moments from this story that define its emotional core.

Story Summary: {story_summary}
Acts: {acts}
Themes: {themes}

Identify and return a JSON object with:
- critical_moments: An array of critical emotional moments, each with:
  1. event_description: What happens in this moment (brief)
  2. emotional_state: The emotional state/vulnerability shown (e.g., "stoic acceptance", "fierce resistance", "public humiliation")
  3. thematic_significance: Why this moment matters thematically
  4. manifestation_requirement: How it should be shown (e.g., "must show character accepting without anger", "must show injustice publicly")

Focus on moments that:
- Define character through emotional response
- Show vulnerability or internal conflict
- Demonstrate themes through action/choice
- Are emotionally devastating or transformative

Return ONLY valid JSON with a top-level 'critical_moments' key, no additional text."""

CHARACTER_LIST_EXTRACTION_PROMPT = """From the following story text, identify the MAIN characters and return a structured JSON object.

Story Text:
{story_text}

Focus on characters that actually drive the plot or emotional core of the story.

Return a JSON object with:
- characters: an array where each item has:
  - name: character's name as used in the story
  - role: high-level role in the story (e.g., protagonist, deuteragonist, antagonist, mentor, supporting)
  - archetype: short archetype label (e.g., 'Reluctant Hero', 'Tragic Lover', 'Devoted Caregiver')
  - core_traits: 4-7 adjectives describing their personality
  - motivations: 2-5 short phrases describing what drives them
  - relationships: map of other character names to short relationship labels (e.g., 'father', 'rival', 'beloved')
  - arc: 1–2 sentence description of how they change (or fail to change) over the story

Return ONLY valid JSON with a top-level 'characters' key, no additional text."""

TITLE_GENERATION_PROMPT = """Generate a compelling title for a transformed story.

Original Story:
- Title: {original_title}
- Summary: {original_summary}

Transformed Story Elements:
- Main Characters: {characters}
- First Act Summary: {first_act_summary}
- Target Universe: {universe_description}
- Narrative Style: {style_name}

Generate a title (2-8 words) that:
1. Reflects the core conflict or theme of the transformed story
2. Captures the essence of the target universe and narrative style
3. Is evocative and memorable, not generic
4. Avoids directly copying the original title unless it truly fits the new context
5. Uses language appropriate to the narrative style (e.g., poetic for atmospheric styles, direct for thriller styles)

Return ONLY the title text, nothing else. No quotes, no explanation."""
