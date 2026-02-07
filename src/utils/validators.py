"""Validation utilities"""
import json
from typing import Dict, List, Any, Optional, Tuple
from openai import OpenAI
from src.utils.retry import retry_api_call
import config


class StorySchemaValidator:
    """Validates story JSON schema"""
    
    @staticmethod
    def validate_story_schema(story: Dict[str, Any]) -> Tuple[bool, Optional[str]]:
        """Validate story JSON structure"""
        errors: List[str] = []
        
        # Check top-level required fields
        if not isinstance(story, dict):
            return False, "Story must be a JSON object (dictionary)"
        
        # Required: title
        if 'title' not in story:
            errors.append("Missing required field: 'title'")
        elif not isinstance(story['title'], str) or not story['title'].strip():
            errors.append("Field 'title' must be a non-empty string")
        
        # Required: structure
        if 'structure' not in story:
            errors.append("Missing required field: 'structure'")
        elif not isinstance(story['structure'], dict):
            errors.append("Field 'structure' must be an object")
        else:
            # Validate structure.acts
            if 'acts' not in story['structure']:
                errors.append("Missing required field: 'structure.acts'")
            elif not isinstance(story['structure']['acts'], list):
                errors.append("Field 'structure.acts' must be an array")
            elif len(story['structure']['acts']) == 0:
                errors.append("Field 'structure.acts' must contain at least one act")
            else:
                # Validate each act
                for i, act in enumerate(story['structure']['acts']):
                    if not isinstance(act, dict):
                        errors.append(f"Act {i+1} must be an object")
                        continue
                    
                    # Required act fields
                    if 'act_number' not in act:
                        errors.append(f"Act {i+1} missing required field: 'act_number'")
                    elif not isinstance(act['act_number'], int):
                        errors.append(f"Act {i+1} field 'act_number' must be an integer")
                    
                    if 'name' not in act:
                        errors.append(f"Act {i+1} missing required field: 'name'")
                    elif not isinstance(act['name'], str) or not act['name'].strip():
                        errors.append(f"Act {i+1} field 'name' must be a non-empty string")
                    
                    if 'summary' not in act:
                        errors.append(f"Act {i+1} missing required field: 'summary'")
                    elif not isinstance(act['summary'], str) or not act['summary'].strip():
                        errors.append(f"Act {i+1} field 'summary' must be a non-empty string")
                    
                    if 'key_events' not in act:
                        errors.append(f"Act {i+1} missing required field: 'key_events'")
                    elif not isinstance(act['key_events'], list):
                        errors.append(f"Act {i+1} field 'key_events' must be an array")
                    elif len(act['key_events']) == 0:
                        errors.append(f"Act {i+1} field 'key_events' must contain at least one event")
        
        # Required: characters (can be empty array)
        if 'characters' not in story:
            errors.append("Missing required field: 'characters'")
        elif not isinstance(story['characters'], list):
            errors.append("Field 'characters' must be an array")
        else:
            # Validate character structure if characters exist
            for i, char in enumerate(story['characters']):
                if not isinstance(char, dict):
                    errors.append(f"Character {i+1} must be an object")
                    continue
                
                if 'name' not in char:
                    errors.append(f"Character {i+1} missing required field: 'name'")
                elif not isinstance(char['name'], str) or not char['name'].strip():
                    errors.append(f"Character {i+1} field 'name' must be a non-empty string")
                
                # Optional but recommended character fields
                if 'role' in char and not isinstance(char['role'], str):
                    errors.append(f"Character {i+1} field 'role' must be a string")
                if 'archetype' in char and not isinstance(char['archetype'], str):
                    errors.append(f"Character {i+1} field 'archetype' must be a string")
                if 'core_traits' in char and not isinstance(char['core_traits'], list):
                    errors.append(f"Character {i+1} field 'core_traits' must be an array")
                if 'motivations' in char and not isinstance(char['motivations'], list):
                    errors.append(f"Character {i+1} field 'motivations' must be an array")
                if 'relationships' in char and not isinstance(char['relationships'], dict):
                    errors.append(f"Character {i+1} field 'relationships' must be an object")
        
        # Required: themes
        if 'themes' not in story:
            errors.append("Missing required field: 'themes'")
        elif not isinstance(story['themes'], list):
            errors.append("Field 'themes' must be an array")
        elif len(story['themes']) == 0:
            errors.append("Field 'themes' must contain at least one theme")
        else:
            # Validate theme structure
            for i, theme in enumerate(story['themes']):
                if not isinstance(theme, dict):
                    errors.append(f"Theme {i+1} must be an object")
                    continue
                
                if 'theme' not in theme:
                    errors.append(f"Theme {i+1} missing required field: 'theme'")
                elif not isinstance(theme['theme'], str) or not theme['theme'].strip():
                    errors.append(f"Theme {i+1} field 'theme' must be a non-empty string")
        
        # Required: conflicts
        if 'conflicts' not in story:
            errors.append("Missing required field: 'conflicts'")
        elif not isinstance(story['conflicts'], list):
            errors.append("Field 'conflicts' must be an array")
        elif len(story['conflicts']) == 0:
            errors.append("Field 'conflicts' must contain at least one conflict")
        else:
            # Validate conflict structure
            for i, conflict in enumerate(story['conflicts']):
                if not isinstance(conflict, dict):
                    errors.append(f"Conflict {i+1} must be an object")
                    continue
                
                if 'type' not in conflict:
                    errors.append(f"Conflict {i+1} missing required field: 'type'")
                elif not isinstance(conflict['type'], str):
                    errors.append(f"Conflict {i+1} field 'type' must be a string")
                
                if 'description' not in conflict:
                    errors.append(f"Conflict {i+1} missing required field: 'description'")
                elif not isinstance(conflict['description'], str) or not conflict['description'].strip():
                    errors.append(f"Conflict {i+1} field 'description' must be a non-empty string")
        
        # Optional: summary (recommended but not required)
        if 'summary' in story and not isinstance(story['summary'], str):
            errors.append("Field 'summary' must be a string if provided")
        
        if errors:
            error_message = "Story JSON validation failed:\n" + "\n".join(f"  - {e}" for e in errors)
            return False, error_message
        
        return True, None


class StoryValidator:
    """Validates transformed story elements"""
    
    def __init__(self, client: OpenAI):
        self.client = client
    
    def validate_character_consistency(
        self, 
        character_dna: Dict[str, Any],
        transformed_character: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Check if transformed character maintains DNA integrity"""
        # Rule-based checks
        issues = []
        score = 10.0
        
        # Check if core traits are referenced
        dna_traits = set(character_dna.get('personality_core', []))

        # Flatten preserved_traits values
        raw_preserved = transformed_character.get('preserved_traits', {})
        flattened: List[str] = []
        for v in raw_preserved.values():
            if isinstance(v, list):
                flattened.extend(str(item) for item in v)
            else:
                flattened.append(str(v))
        transformed_traits = set(flattened)
        
        if dna_traits:
            if len(dna_traits.intersection(transformed_traits)) < len(dna_traits) * 0.6:
                issues.append("Less than 60% of core traits preserved")
                score -= 2
        
        # Check motivations
        if 'motivation_drivers' in character_dna and 'arc_adaptation' in transformed_character:
            score += 0
        
        return {
            'score': max(0, score),
            'issues': issues,
            'passed': score >= 7.0
        }
    
    def validate_theme_preservation(
        self,
        original_themes: List[Dict[str, Any]],
        transformed_content: str
    ) -> Dict[str, Any]:
        """Check if original themes are present in transformed content"""
        issues = []
        score = 10.0
        themes_found = 0
        
        for theme in original_themes:
            theme_name = theme.get('theme', '').lower()
            theme_desc = theme.get('description', '').lower()
            # Check for theme name or description keywords
            if any(keyword in transformed_content.lower() 
                   for keyword in theme_name.split()):
                themes_found += 1
            elif theme_desc and any(keyword in transformed_content.lower()
                                   for keyword in theme_desc.split()[:5]):  # First 5 words of description
                themes_found += 1
        
        preservation_rate = themes_found / len(original_themes) if original_themes else 0
        
        if preservation_rate < 0.5:
            issues.append(f"Only {preservation_rate*100:.0f}% of themes detected (note: checks for presence, manifestation through actions should be verified)")
            score -= 3
        
        return {
            'score': max(0, score),
            'themes_found': themes_found,
            'total_themes': len(original_themes),
            'preservation_rate': preservation_rate,
            'issues': issues
        }
    
    def generate_validation_report(
        self,
        character_validations: List[Dict[str, Any]],
        theme_validation: Dict[str, Any]
    ) -> str:
        """Generate validation report"""
        report = "=== TRANSFORMATION VALIDATION REPORT ===\n\n"
        
        # Character consistency
        report += "CHARACTER CONSISTENCY:\n"
        if character_validations:
            avg_score = sum(v['score'] for v in character_validations) / len(character_validations)
            report += f"  Average Score: {avg_score:.1f}/10\n"
            
            for i, val in enumerate(character_validations, 1):
                report += f"  Character {i}: {val['score']}/10"
                if val['issues']:
                    report += f" - Issues: {', '.join(val['issues'])}"
                report += "\n"
        else:
            report += "  No structured characters available for DNA validation (e.g., custom free-text story input).\n"
        
        # Theme preservation
        report += "\nTHEME PRESERVATION:\n"
        report += f"  Score: {theme_validation['score']:.1f}/10\n"
        report += f"  Themes Found: {theme_validation['themes_found']}/{theme_validation['total_themes']}\n"
        report += f"  Preservation Rate: {theme_validation['preservation_rate']*100:.0f}%\n"
        
        if theme_validation['issues']:
            report += f"  Issues: {', '.join(theme_validation['issues'])}\n"
        
        return report
