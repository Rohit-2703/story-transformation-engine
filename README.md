# Story Transformation Engine

A systematic AI-powered system for transforming classic narratives across different universes while preserving their essential thematic DNA.

## Overview

This project demonstrates a **framework-based approach** to narrative transformation, treating stories as structured data with invariant properties that can be systematically adapted to new contexts.

### Key Innovation: Character DNA Extraction & Emotional Depth Preservation

The standout feature is the **Character DNA Extractor** - a system that identifies and preserves the fundamental "genetic code" of characters during transformation:
- Personality core traits
- Motivation drivers
- Relationship patterns
- Archetype signatures
- Transformation constraints
- **Emotional signature** (how characters express emotion)
- **Vulnerability patterns** (when/how they show vulnerability)
- **Internal conflict style** (how they handle impossible choices)

Additionally, the **Critical Moment Extractor** preserves key emotional beats from the original story, ensuring the emotional core is maintained during transformation.

This ensures characters remain recognizable and emotionally authentic even when transported to radically different universes.

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         INPUT LAYER                             │
│  • Source Story JSON (Ramayana, Romeo & Juliet, etc.)           │
│  • Target Universe Description (Cyberpunk 2089, Space Opera)    │
│  • Narrative Style Profile (optional)                           │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│              PHASE 1: STORY LOADING & VALIDATION                │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ StorySchemaValidator                                     │   │
│  │  • Validate JSON schema                                  │   │
│  │  • Check required fields (title, acts, characters )      │   │
│  │  • Verify data types and structure                       │   │
│  └──────────────────────────────────────────────────────────┘   │
│  Output: Validated source_story dict                            │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│              PHASE 2: CHARACTER DNA EXTRACTION                  │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ CharacterDNAExtractor                                    │   │
│  │  • Extract personality_core (5-7 fundamental traits)     │   │
│  │  • Extract motivation_drivers (what drives decisions)    │   │
│  │  • Extract relationship_patterns (how they relate)       │   │
│  │  • Define transformation_constraints (what must persist) │   │
│  │  • Identify archetype_signature (core pattern)           │   │
│  │  • Extract emotional_signature (how they express emotion)│   │
│  │  • Extract vulnerability_patterns (when/how vulnerable) │   │
│  │  • Extract internal_conflict_style (handling dilemmas)    │   │
│  │  • Parallel processing for multiple characters           │   │
│  └──────────────────────────────────────────────────────────┘   │
│  Output: character_dna.json (structured DNA for each char)      │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│         PHASE 2.5: CRITICAL MOMENT EXTRACTION                   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ CriticalMomentExtractor                                  │   │
│  │  • Extract global list of critical emotional moments    │   │
│  │  • Capture event description, emotional state          │   │
│  │  • Identify thematic significance                       │   │
│  │  • Define manifestation requirements                    │   │
│  └──────────────────────────────────────────────────────────┘   │
│  Output: critical_moments.json (key emotional beats)            │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│              PHASE 3: UNIVERSE DESIGN                           │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ UniverseDesigner                                         │   │
│  │  • Define world_rules (tech, society, power structures)  │   │
│  │  • Map conflict_mechanisms (how conflicts manifest)      │   │
│  │  • Establish power_structures (hierarchies)              │   │
│  │  • Create transformation_logic (old → new mappings)      │   │
│  │  • Design key_locations (important places)               │   │
│  └──────────────────────────────────────────────────────────┘   │
│  Output: universe_design.json (coherent world specification)    │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│              PHASE 4: CHARACTER TRANSFORMATION                  │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ CharacterTransformer                                     │   │
│  │  • Transform using DNA constraints                       │   │
│  │  • Map old→new roles (prince → CEO)                      │   │
│  │  • Preserve trait manifestations (dutiful → corporate)   │   │
│  │  • Adapt character arcs to new context                   │   │
│  │  • Maintain relationship mappings                        │   │
│  │  • Parallel processing for multiple characters           │   │
│  └──────────────────────────────────────────────────────────┘   │
│  Output: transformed_characters.json (new identities)           │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│              PHASE 5: PLOT TRANSFORMATION                       │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ PlotTransformer                                          │   │
│  │  • Transform each act maintaining structure              │   │
│  │  • Adapt key events to new universe                      │   │
│  │  • Preserve thematic elements (shown through actions)   │   │
│  │  • Maintain narrative beats                              │   │
│  │  • Apply narrative style profile                         │   │
│  │  • Use critical moments as suggestive beats              │   │
│  │  • Require themes shown through character actions        │   │
│  │  • Parallel processing for multiple acts                 │   │
│  └──────────────────────────────────────────────────────────┘   │
│  Output: transformed_plot.json (adapted narrative structure)    │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│              PHASE 6: SCENE GENERATION                          │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ StoryAssembler.generate_scenes_for_acts()                │   │
│  │  • Generate vivid scenes for each key event              │   │
│  │  • Include dialogue and action                           │   │
│  │  • Demonstrate universe vividly                          │   │
│  │  • Weave in themes naturally                             │   │
│  │  • Show emotional reactions through action/dialogue      │   │
│  │  • Make internal conflict visible through choices        │   │
│  │  • Show injustice/cruelty happening, not just mentioned  │   │
│  │  • Show character vulnerability when appropriate         │   │
│  │  • Follow narrative style profile                        │   │
│  │  • Parallel processing for multiple scenes               │   │
│  └──────────────────────────────────────────────────────────┘   │
│  Output: scenes_by_act dict (scenes organized by act number)    │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│              PHASE 7: NARRATIVE ASSEMBLY                        │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ StoryAssembler.generate_title()                          │   │
│  │  • Generate compelling title using LLM                   │   │
│  │  • Based on original story, transformed elements         │   │
│  │  • Reflects target universe and narrative style          │   │
│  └──────────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ StoryAssembler.assemble_complete_story()                 │   │
│  │  • Assemble acts and scenes with transitions             │   │
│  │  • Ensure narrative flow                                 │   │
│  │  • Add satisfying closure (style-aware)                  │   │
│  │  • Format as markdown                                    │   │
│  └──────────────────────────────────────────────────────────┘   │
│  Output: transformed_story.md (2-3 pages, complete narrative)   │ 
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│              PHASE 8: METADATA GENERATION                       │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ StoryAssembler.create_metadata_report()                  │   │
│  │  • Document transformation mappings                      │   │
│  │  • List character transformations                        │   │
│  │  • Summarize plot changes                                │   │
│  │  • Explain universe design                               │   │
│  └──────────────────────────────────────────────────────────┘   │
│  Output: transformation_metadata.md (process documentation)     │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│              PHASE 9: VALIDATION (Optional)                     │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ StoryValidator                                           │   │
│  │  • Check character DNA preservation (rule-based)         │   │
│  │  • Validate theme presence (keyword + LLM-based)         │   │
│  │  • Score consistency (0-10 scale)                        │   │
│  │  • Generate validation report                            │   │
│  └──────────────────────────────────────────────────────────┘   │
│  Output: validation_report.txt (quality metrics)                │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                         OUTPUT LAYER                            │
│  • transformed_story.md (Main deliverable, 2-3 pages)           │
│  • transformation_metadata.md (Process documentation)           │
│  • character_dna.json (DNA extraction results)                  │
│  • critical_moments.json (Critical emotional moments)           │
│  • universe_design.json (World rules and mappings)              │
│  • transformed_characters.json (Character mappings)             │
│  • transformed_plot.json (Plot structure)                       │
│  • validation_report.txt (Quality metrics, if enabled)          │
└─────────────────────────────────────────────────────────────────┘
```

## Prerequisites

- Python 3.8 or higher
- **OpenAI API key with paid credits** ([Get one here](https://platform.openai.com/api-keys))
  - **Important:** The free tier has very strict rate limits (3 requests/minute) that will cause "429 Rate Limit Exceeded" errors
  - This system makes many API calls (character DNA extraction, universe design, plot transformation, scene generation, etc.)
  - A paid OpenAI account is required to avoid rate limit errors during transformation
- Git (for cloning the repository)

## Installation

### Step 1: Clone the Repository

```bash
git clone https://github.com/Rohit-2703/story-transformation-engine.git
cd story-transformation-engine
```

### Step 2: Create Virtual Environment

```bash
# On Windows
python -m venv venv
venv\Scripts\activate

# On macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4:  Create a env file and Configure your openAI API Key

```bash
# Edit .env and add your OpenAI API key (You will need an API key with Paid Credits or else you will get quota exceeded errors)
OPENAI_API_KEY=sk-proj-...# Your OPENAI_API_KEY here
#(After this kill the terminal and start a new terminal)
```


## Usage

### Streamlit Web Interface

Launch the interactive web UI:

```bash
streamlit run app.py
```

The interface will open in your browser where you can:
- Select from example stories (Ramayana, Romeo & Juliet, Nosferatu) or paste your own
- Choose target universes or create custom ones
- Select narrative styles or build custom style profiles
- Generate and view transformations interactively
- See all transformation outputs including character DNA, critical moments, and metadata

**Note:** The Streamlit UI is the primary interface for using the system. All transformations are performed through the web interface.

Example of what the input should look like for a custom story and custom narration and universe is provided in this link:
([Click here!](https://drive.google.com/drive/folders/16Z4uZca1xT2onTcYxpnIrLnVgyXA893S?usp=sharing))

## Output Files

The system generates several outputs in the `outputs/` directory (created at runtime):

1. **transformed_story.md** - The main deliverable (2-3 pages)
2. **transformation_metadata.md** - Detailed transformation report
3. **character_dna.json** - Extracted character DNA (including emotional patterns)
4. **critical_moments.json** - Critical emotional moments from original story
5. **universe_design.json** - Target universe rules
6. **transformed_characters.json** - Character mappings
7. **transformed_plot.json** - Plot structure
8. **validation_report.txt** - Quality validation results (if enabled)

## Project Structure

```
story-transformer/
├── engine.py                       # Story transformation engine
├── app.py                          # Streamlit web interface
├── config.py                       # Configuration settings
├── requirements.txt                # Python dependencies
├── .env.example                    # Environment variable template
├── src/
│   ├── extractors/
│   │   ├── narrative_dna.py       # Character DNA extraction
│   │   ├── critical_moments.py     # Critical moment extraction
│   │   └── character_list_extractor.py  # Extract from free text
│   ├── transformers/
│   │   ├── universe_designer.py   # Universe creation
│   │   ├── character_transformer.py    # Character transformation
│   │   └── plot_transformer.py         # Plot transformation
│   ├── generators/
│   │   └── story_assembler.py     # Story generation & assembly
│   └── utils/
│       ├── prompts.py              # LLM prompt templates
│       ├── validators.py           # Validation logic
│       ├── error_messages.py       # Error handling
│       ├── retry.py                # API retry logic
│       └── styles.py               # Narrative style profiles
├── data/
│   ├── ramayana_base.json         # Example: Ramayana
│   ├── romeo_juliet_base.json     # Example: Romeo & Juliet
│   └── nosferatu_base.json        # Example: Nosferatu
└── outputs/                        # Generated outputs
    ├── transformed_story.md        # Main deliverable
    ├── transformation_metadata.md   # Process documentation
    ├── character_dna.json          # DNA extraction results
    ├── critical_moments.json       # Critical emotional moments
    ├── universe_design.json        # World rules
    ├── transformed_characters.json # Character mappings
    ├── transformed_plot.json      # Plot structure
    └── validation_report.txt       # Quality metrics
```

## Troubleshooting

### Common Issues

**Issue: Module not found errors**
```bash
# Make sure you're in the virtual environment
# Reinstall dependencies
pip install -r requirements.txt
```

**Issue: API key not recognized**
```bash
# Verify .env file exists and contains:
OPENAI_API_KEY=sk-your-actual-key-here

# Or set environment variable directly
export OPENAI_API_KEY=sk-your-actual-key-here
```

**Issue: Streamlit not found**
```bash
# Install streamlit if missing
pip install streamlit
```

**Issue: Rate limit errors (429 errors)**
- **Free tier limitation:** OpenAI's free tier only allows 3 requests/minute, which is insufficient for this system
- **Solution:** Upgrade to a paid OpenAI account. The system requires many API calls and needs higher rate limits.

## Example Transformation

**Source**: Ramayana (Ancient Indian Epic)
**Target**: Cyberpunk Corporate Espionage (2089)

Key Mappings:
- Rama → CEO-in-exile from family mega-corp
- Sita → AI researcher kidnapped by tech titan
- Ravana → Rival corporate tyrant
- Hanuman → Elite hacker/spy
- Lanka → Fortified data center island
- Bridge to Lanka → Network infiltration
- Epic battle → Cyber warfare

- Modular, testable architecture

## License

This is an assignment submission. Source stories (Ramayana, Romeo & Juliet, etc.) are in public domain.
