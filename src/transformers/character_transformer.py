"""Transforms characters while preserving DNA"""
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, Any, Dict as TypingDict
from openai import OpenAI
from src.utils.prompts import CHARACTER_TRANSFORMATION_PROMPT
from src.utils.retry import retry_api_call
import config


class CharacterTransformer:
    """Transforms characters into new universe while preserving DNA"""
    
    def __init__(self, client: OpenAI):
        self.client = client
    
    def transform_character(
        self,
        character_dna: Dict[str, Any],
        original_context: str,
        target_universe: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Transform character based on DNA into target universe"""
        original_name = character_dna.get('original_name', 'Unknown')
        
        if config.VERBOSE:
            print(f"Transforming character: {original_name}")

        # Use minimal universe data
        minimal_universe = {
            'description': target_universe.get('description'),
            'world_rules': target_universe.get('world_rules', {}),
            'power_structures': target_universe.get('power_structures', {}),
            'transformation_logic': target_universe.get('transformation_logic', {}),
        }

        prompt = CHARACTER_TRANSFORMATION_PROMPT.format(
            character_dna=json.dumps(character_dna),
            original_context=original_context,
            target_universe=json.dumps(minimal_universe)
        )
        
        try:
            response = retry_api_call(
                lambda: self.client.chat.completions.create(
                    model=config.MODEL,
                    messages=[
                        {"role": "system", "content": "You are a character transformation expert. Transform characters while preserving their essential DNA."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.7,
                    response_format={"type": "json_object"}
                ),
                operation_name=f"Character transformation for {original_name}"
            )
            
            transformed = json.loads(response.choices[0].message.content)
            
            # Keep DNA reference
            transformed['original_name'] = original_name
            transformed['dna_signature'] = character_dna.get('archetype_signature')
            
            if config.VERBOSE:
                print(f"  ✓ Transformed to: {transformed.get('new_name', 'Unknown')}")
            
            return transformed
            
        except Exception as e:
            from src.utils.error_messages import get_user_friendly_error
            if config.VERBOSE:
                friendly_msg = get_user_friendly_error(
                    e,
                    f"transforming character '{original_name}'",
                    character=original_name
                )
                print(f"⚠ Warning: {friendly_msg}")
                print(f"   Using fallback transformation for {original_name}")
            else:
                print(f"⚠ Warning: Character transformation failed for {original_name}, using fallback")
            return self._fallback_transformation(character_dna, target_universe)
    
    def _fallback_transformation(
        self,
        character_dna: Dict[str, Any],
        target_universe: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Fallback transformation if LLM fails"""
        original_name = character_dna.get('original_name', 'Unknown')
        archetype = character_dna.get('archetype_signature', 'Character')
        
        new_name = f"{original_name} Chen"
        
        return {
            'new_name': new_name,
            'new_role': f"Corporate {archetype}",
            'preserved_traits': {
                trait: f"{trait} in corporate context"
                for trait in character_dna.get('personality_core', [])[:5]
            },
            'relationship_mappings': character_dna.get('relationship_patterns', {}),
            'arc_adaptation': f"Maintains {archetype} arc in cyberpunk setting",
            'original_name': original_name,
            'dna_signature': archetype
        }
    
    def transform_all_characters(
        self,
        character_dna_map: Dict[str, Dict[str, Any]],
        original_context: str,
        target_universe: Dict[str, Any]
    ) -> Dict[str, Dict[str, Any]]:
        """Transform all characters"""
        transformed_map: TypingDict[str, Dict[str, Any]] = {}

        # Transform in parallel
        with ThreadPoolExecutor(max_workers=config.MAX_PARALLEL_REQUESTS) as executor:
            future_to_name = {
                executor.submit(
                    self.transform_character,
                    dna,
                    original_context,
                    target_universe,
                ): original_name
                for original_name, dna in character_dna_map.items()
            }

            for future in as_completed(future_to_name):
                original_name = future_to_name[future]
                try:
                    transformed_map[original_name] = future.result()
                except Exception as e:
                    print(f"Unexpected error transforming {original_name}: {e}")
        
        if config.VERBOSE:
            print(f"\n✓ Transformed {len(transformed_map)} characters")
        
        return transformed_map
