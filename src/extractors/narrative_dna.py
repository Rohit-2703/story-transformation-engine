"""Extracts character DNA for transformation"""
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, List, Any
from openai import OpenAI
from src.utils.prompts import DNA_EXTRACTION_PROMPT
from src.utils.retry import retry_api_call
import config


class CharacterDNAExtractor:
    """Extracts character DNA - essential traits preserved during transformation"""
    
    def __init__(self, client: OpenAI):
        self.client = client
        
    def extract_dna(self, character: Dict[str, Any]) -> Dict[str, Any]:
        """Extract character DNA from source material"""
        if config.VERBOSE:
            print(f"Extracting DNA for: {character['name']}")

        # Only send relevant fields
        minimal_character = {
            'name': character.get('name'),
            'role': character.get('role'),
            'archetype': character.get('archetype'),
            'core_traits': character.get('core_traits', []),
            'motivations': character.get('motivations', []),
            'relationships': character.get('relationships', {}),
            'arc': character.get('arc', ''),
        }

        prompt = DNA_EXTRACTION_PROMPT.format(
            character_name=character['name'],
            character_data=json.dumps(minimal_character)
        )
        
        try:
            response = retry_api_call(
                lambda: self.client.chat.completions.create(
                    model=config.MODEL,
                    messages=[
                        {"role": "system", "content": "You are a character analysis expert specializing in narrative DNA extraction."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.3,
                    response_format={"type": "json_object"}
                ),
                operation_name=f"DNA extraction for {character['name']}"
            )
            
            dna = json.loads(response.choices[0].message.content)
            
            # Add source metadata
            dna['original_name'] = character['name']
            dna['original_role'] = character['role']
            dna['source_archetype'] = character['archetype']
            
            if config.VERBOSE:
                print(f"  ✓ DNA extracted: {len(dna.get('personality_core', []))} core traits")
            
            return dna
            
        except Exception as e:
            from src.utils.error_messages import get_user_friendly_error
            char_name = character.get('name', 'Unknown')
            if config.VERBOSE:
                friendly_msg = get_user_friendly_error(
                    e,
                    f"extracting DNA for character '{char_name}'",
                    character=char_name
                )
                print(f"⚠ Warning: {friendly_msg}")
                print(f"   Falling back to rule-based extraction for {char_name}")
            else:
                print(f"⚠ Warning: DNA extraction failed for {char_name}, using fallback")
            # Use fallback
            return self._fallback_extraction(character)
    
    def _fallback_extraction(self, character: Dict[str, Any]) -> Dict[str, Any]:
        """Fallback extraction if LLM fails"""
        return {
            'personality_core': character.get('core_traits', []),
            'motivation_drivers': character.get('motivations', []),
            'relationship_patterns': character.get('relationships', {}),
            'transformation_constraints': [
                f"Must maintain {character.get('archetype')} archetype",
                f"Core role as {character.get('role')} must be preserved"
            ],
            'archetype_signature': character.get('archetype', 'Unknown'),
            'emotional_signature': 'varies',
            'vulnerability_patterns': 'varies',
            'internal_conflict_style': 'varies',
            'original_name': character['name'],
            'original_role': character['role'],
            'source_archetype': character.get('archetype', 'Unknown')
        }
    
    def extract_all_character_dna(self, characters: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
        """Extract DNA for all characters"""
        dna_map: Dict[str, Dict[str, Any]] = {}

        # Extract in parallel
        with ThreadPoolExecutor(max_workers=config.MAX_PARALLEL_REQUESTS) as executor:
            future_to_name = {
                executor.submit(self.extract_dna, character): character['name']
                for character in characters
            }

            for future in as_completed(future_to_name):
                char_name = future_to_name[future]
                try:
                    dna_map[char_name] = future.result()
                except Exception as e:
                    # Guard against unexpected errors
                    from src.utils.error_messages import get_user_friendly_error
                    if config.VERBOSE:
                        friendly_msg = get_user_friendly_error(
                            e,
                            f"extracting DNA for character '{char_name}'",
                            character=char_name
                        )
                        print(f"⚠ {friendly_msg}")
                    else:
                        print(f"⚠ Unexpected error extracting DNA for {char_name}: {e}")
                    # Use fallback extraction
                    dna_map[char_name] = self._fallback_extraction(
                        next((c for c in characters if c['name'] == char_name), {})
                    )
        
        if config.VERBOSE:
            print(f"\n✓ Extracted DNA for {len(dna_map)} characters")
        
        return dna_map
