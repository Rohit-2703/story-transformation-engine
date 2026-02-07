"""Story Transformation Engine"""
import json
from pathlib import Path
from openai import OpenAI

import config
from src.extractors.narrative_dna import CharacterDNAExtractor
from src.extractors.critical_moments import CriticalMomentExtractor
from src.transformers.universe_designer import UniverseDesigner
from src.transformers.character_transformer import CharacterTransformer
from src.transformers.plot_transformer import PlotTransformer
from src.generators.story_assembler import StoryAssembler
from src.utils.validators import StoryValidator, StorySchemaValidator
from src.utils.styles import get_style_profile, validate_style_key


class StoryTransformationEngine:
    """Main transformation engine"""
    
    def __init__(self, api_key: str = None):
        """Initialize engine"""
        self.api_key = api_key or config.OPENAI_API_KEY
        if self.api_key == "your-api-key-here":
            raise ValueError(
                "Please set OPENAI_API_KEY environment variable or update config.py"
            )
        
        self.client = OpenAI(api_key=self.api_key)
        
        # Initialize components
        self.dna_extractor = CharacterDNAExtractor(self.client)
        self.critical_moment_extractor = CriticalMomentExtractor(self.client)
        self.universe_designer = UniverseDesigner(self.client)
        self.character_transformer = CharacterTransformer(self.client)
        self.plot_transformer = PlotTransformer(self.client)
        self.story_assembler = StoryAssembler(self.client)
        self.validator = StoryValidator(self.client)
        
        print("="*60)
        print("STORY TRANSFORMATION ENGINE")
        print("="*60)
        print()
    
    def load_source_story(self, story_path: str) -> dict:
        """Load source story"""
        with open(story_path, 'r') as f:
            return json.load(f)
    
    def transform_story(
        self,
        source_story_path: str,
        target_universe_description: str,
        output_dir: str = "outputs",
        target_style: str = "cyberpunk_corporate_thriller",
        style_overrides: dict | None = None,
        custom_style_profile: dict | None = None,
    ) -> dict:
        """Complete transformation pipeline"""
        # Create output directory
        Path(output_dir).mkdir(parents=True, exist_ok=True)

        # Validate style profile
        if custom_style_profile:
            from src.utils.styles import validate_custom_style_profile
            is_valid, error_message = validate_custom_style_profile(custom_style_profile)
            if not is_valid:
                raise ValueError(
                    f"Invalid custom style profile:\n{error_message}\n\n"
                    "Please ensure all required fields are provided and non-empty."
                )
            style_profile = custom_style_profile
        else:
            # Use predefined style
            is_valid, error_message = validate_style_key(target_style)
            if not is_valid:
                raise ValueError(
                    f"Invalid style profile:\n{error_message}\n\n"
                    "Please use one of the available style profiles. "
                    "See src/utils/styles.py for available options."
                )
            
            style_profile = get_style_profile(target_style)
            if style_overrides:
                style_profile.update(style_overrides)
        
        print("PHASE 1: Loading Source Story")
        print("-" * 60)
        source_story = self.load_source_story(source_story_path)
        
        # Validate story schema
        is_valid, error_message = StorySchemaValidator.validate_story_schema(source_story)
        if not is_valid:
            raise ValueError(
                f"Invalid story JSON schema:\n{error_message}\n\n"
                "Please ensure your story JSON has all required fields. "
                "See example stories in data/ directory for reference."
            )
        
        print(f"✓ Loaded: {source_story['title']}")
        print(f"  Characters: {len(source_story['characters'])}")
        print(f"  Acts: {len(source_story['structure']['acts'])}")
        print(f"  Themes: {len(source_story['themes'])}")
        print("✓ Story schema validated")
        print()
        
        # PHASE 2: Extract Character DNA
        print("PHASE 2: Extracting Character DNA")
        print("-" * 60)
        character_dna_map = self.dna_extractor.extract_all_character_dna(
            source_story['characters']
        )
        
        # Save DNA extraction
        with open(f"{output_dir}/character_dna.json", 'w') as f:
            json.dump(character_dna_map, f, indent=2)
        print(f"✓ DNA saved to {output_dir}/character_dna.json")
        print()
        
        # PHASE 2.5: Extract Critical Moments
        print("PHASE 2.5: Extracting Critical Emotional Moments")
        print("-" * 60)
        critical_moments = self.critical_moment_extractor.extract_critical_moments(source_story)
        
        # Save critical moments
        with open(f"{output_dir}/critical_moments.json", 'w') as f:
            json.dump(critical_moments, f, indent=2)
        print(f"✓ Critical moments saved to {output_dir}/critical_moments.json")
        print()
        
        # PHASE 3: Design Target Universe
        print("PHASE 3: Designing Target Universe")
        print("-" * 60)
        target_universe = self.universe_designer.design_universe(
            target_universe_description,
            source_story['themes'],
            source_story['conflicts']
        )
        
        # Save universe design
        with open(f"{output_dir}/universe_design.json", 'w') as f:
            json.dump(target_universe, f, indent=2)
        print(f"✓ Universe design saved to {output_dir}/universe_design.json")
        print()
        
        # PHASE 4: Transform Characters
        print("PHASE 4: Transforming Characters")
        print("-" * 60)
        transformed_characters = self.character_transformer.transform_all_characters(
            character_dna_map,
            source_story['summary'],
            target_universe
        )
        
        # Save transformed characters
        with open(f"{output_dir}/transformed_characters.json", 'w') as f:
            json.dump(transformed_characters, f, indent=2)
        print(f"✓ Characters saved to {output_dir}/transformed_characters.json")
        print()
        
        # PHASE 5: Transform Plot
        print("PHASE 5: Transforming Plot Structure")
        print("-" * 60)
        transformed_acts = self.plot_transformer.transform_all_acts(
            source_story['structure']['acts'],
            transformed_characters,
            target_universe,
            source_story['themes'],
            style_profile=style_profile,
            critical_moments=critical_moments,
        )
        
        # Save transformed plot
        with open(f"{output_dir}/transformed_plot.json", 'w') as f:
            json.dump(transformed_acts, f, indent=2)
        print(f"✓ Plot saved to {output_dir}/transformed_plot.json")
        print()
        
        # PHASE 6: Generate Scenes
        print("PHASE 6: Generating Scenes")
        print("-" * 60)
        scenes_by_act = self.story_assembler.generate_scenes_for_acts(
            transformed_acts,
            transformed_characters,
            target_universe,
            source_story['themes'],
            style_profile=style_profile,
        )
        print()
        
        # PHASE 7: Assemble Final Story
        print("PHASE 7: Assembling Complete Narrative")
        print("-" * 60)
        
        # Generate transformed title using LLM
        transformed_title = self.story_assembler.generate_title(
            original_title=source_story['title'],
            original_summary=source_story.get('summary', ''),
            transformed_acts=transformed_acts,
            transformed_characters=transformed_characters,
            universe=target_universe,
            style_profile=style_profile,
        )
        if config.VERBOSE:
            print(f"✓ Generated title: {transformed_title}")
        
        final_story = self.story_assembler.assemble_complete_story(
            transformed_title,
            transformed_acts,
            scenes_by_act,
            transformed_characters,
            target_universe,
            style_profile=style_profile,
        )
        
        # Save final story
        story_path = f"{output_dir}/transformed_story.md"
        with open(story_path, 'w', encoding='utf-8') as f:
            f.write(final_story)
        print(f"✓ Story saved to {story_path}")
        print()
        
        # PHASE 8: Create Metadata Report
        print("PHASE 8: Creating Metadata Report")
        print("-" * 60)
        metadata_report = self.story_assembler.create_metadata_report(
            source_story['title'],
            transformed_characters,
            transformed_acts,
            target_universe
        )
        
        report_path = f"{output_dir}/transformation_metadata.md"
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(metadata_report)
        print(f"✓ Metadata saved to {report_path}")
        print()
        
        # PHASE 9: Validation (if enabled)
        if config.ENABLE_VALIDATION:
            print("PHASE 9: Validation")
            print("-" * 60)
            
            # Validate character consistency
            char_validations = []
            for orig_name, dna in character_dna_map.items():
                if orig_name in transformed_characters:
                    validation = self.validator.validate_character_consistency(
                        dna,
                        transformed_characters[orig_name]
                    )
                    char_validations.append(validation)
            
            # Validate theme preservation
            theme_validation = self.validator.validate_theme_preservation(
                source_story['themes'],
                final_story
            )
            
            # Generate report
            validation_report = self.validator.generate_validation_report(
                char_validations,
                theme_validation
            )
            
            print(validation_report)
            
            with open(f"{output_dir}/validation_report.txt", 'w', encoding='utf-8') as f:
                f.write(validation_report)
            print()
        
        print("="*60)
        print("TRANSFORMATION COMPLETE!")
        print("="*60)
        print(f"\nOutputs saved to: {output_dir}/")
        print(f"  - transformed_story.md (main deliverable)")
        print(f"  - transformation_metadata.md (transformation details)")
        print(f"  - character_dna.json (DNA extraction)")
        print(f"  - critical_moments.json (critical emotional moments)")
        print(f"  - universe_design.json (universe rules)")
        print(f"  - transformed_characters.json (character mappings)")
        print(f"  - transformed_plot.json (plot structure)")
        if config.ENABLE_VALIDATION:
            print(f"  - validation_report.txt (quality checks)")
        print()
        
        return {
            'story': final_story,
            'metadata': metadata_report,
            'character_dna': character_dna_map,
            'critical_moments': critical_moments,
            'universe': target_universe,
            'characters': transformed_characters,
            'acts': transformed_acts,
            'style_profile': style_profile,
        }
