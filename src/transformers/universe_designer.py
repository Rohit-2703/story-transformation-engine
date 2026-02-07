"""Creates target universes for transformation"""
import json
from typing import Dict, List, Any
from openai import OpenAI
from src.utils.prompts import UNIVERSE_DESIGN_PROMPT
from src.utils.retry import retry_api_call
import config


class UniverseDesigner:
    """Designs target universe with rules and logic"""
    
    def __init__(self, client: OpenAI):
        self.client = client
    
    def design_universe(
        self,
        universe_description: str,
        source_themes: List[Dict[str, Any]],
        source_conflicts: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Design universe for transformation"""
        if config.VERBOSE:
            print(f"Designing universe: {universe_description[:50]}...")

        # Use minimal theme/conflict data
        minimal_themes = [t.get('theme') for t in source_themes]
        minimal_conflicts = [
            {
                'type': c.get('type'),
                'description': c.get('description'),
            }
            for c in source_conflicts
        ]

        prompt = UNIVERSE_DESIGN_PROMPT.format(
            universe_description=universe_description,
            themes=json.dumps(minimal_themes),
            conflicts=json.dumps(minimal_conflicts)
        )
        
        try:
            response = retry_api_call(
                lambda: self.client.chat.completions.create(
                    model=config.MODEL,
                    messages=[
                        {"role": "system", "content": "You are a world-building expert creating coherent sci-fi universes."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.7,
                    response_format={"type": "json_object"}
                ),
                operation_name="Universe design"
            )
            
            universe = json.loads(response.choices[0].message.content)
            universe['description'] = universe_description
            
            if config.VERBOSE:
                print(f"  ✓ Universe designed with {len(universe.get('world_rules', {}))} core rules")
            
            return universe
            
        except Exception as e:
            from src.utils.error_messages import get_user_friendly_error
            if config.VERBOSE:
                friendly_msg = get_user_friendly_error(
                    e,
                    "designing target universe",
                    universe_description=universe_description[:50] + "..."
                )
                print(f"⚠ Warning: {friendly_msg}")
                print(f"   Using fallback universe design")
            else:
                print(f"⚠ Warning: Universe design failed, using fallback")
            return self._fallback_universe(universe_description)
    
    def _fallback_universe(self, description: str) -> Dict[str, Any]:
        """Fallback universe if LLM fails"""
        return {
            'description': description,
            'world_rules': {
                'technology': 'Advanced cyberpunk era',
                'society': 'Corporate-dominated hierarchy',
                'power': 'Information and technology control'
            },
            'conflict_mechanisms': ['Corporate warfare', 'Technology battles', 'Data control'],
            'power_structures': {
                'mega_corporations': 'Primary power holders',
                'hackers': 'Underground resistance',
                'AI_systems': 'Emerging power'
            },
            'key_locations': {
                'data_fortress': 'Secure corporate stronghold',
                'neural_networks': 'Digital battlegrounds'
            },
            'transformation_logic': {
                'kingdoms': 'mega-corporations',
                'armies': 'security forces and hackers',
                'magic': 'advanced technology',
                'divine_power': 'AI systems'
            }
        }
