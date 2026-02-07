"""Transforms plot structure while preserving themes"""
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, List, Any
from openai import OpenAI
from src.utils.prompts import PLOT_TRANSFORMATION_PROMPT
from src.utils.retry import retry_api_call
import config


class PlotTransformer:
    """Transforms plot structure into target universe"""
    
    def __init__(self, client: OpenAI):
        self.client = client
    
    def transform_act(
        self,
        act: Dict[str, Any],
        transformed_characters: Dict[str, Dict[str, Any]],
        target_universe: Dict[str, Any],
        themes: List[Dict[str, Any]],
        style_profile: Dict[str, Any],
        critical_moments: List[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Transform a single act into the target universe"""
        if config.VERBOSE:
            print(f"Transforming Act {act.get('act_number', '?')}: {act.get('name', 'Unknown')}")

        # Use minimal data
        minimal_act = {
            'act_number': act.get('act_number'),
            'name': act.get('name'),
            'summary': act.get('summary'),
            'key_events': act.get('key_events', []),
        }
        minimal_characters = {
            name: {
                'original_name': char.get('original_name'),
                'new_name': char.get('new_name'),
                'new_role': char.get('new_role'),
                'preserved_traits': char.get('preserved_traits', {}),
            }
            for name, char in transformed_characters.items()
        }
        minimal_universe = {
            'description': target_universe.get('description'),
            'world_rules': target_universe.get('world_rules', {}),
            'key_locations': target_universe.get('key_locations', {}),
            'transformation_logic': target_universe.get('transformation_logic', {}),
        }
        minimal_themes = themes if isinstance(themes[0], dict) else [{'theme': t} for t in themes]
        critical_moments_list = critical_moments or []

        prompt = PLOT_TRANSFORMATION_PROMPT.format(
            act_data=json.dumps(minimal_act),
            characters=json.dumps(minimal_characters),
            universe=json.dumps(minimal_universe),
            themes=json.dumps(minimal_themes),
            style_profile=json.dumps(style_profile),
            critical_moments=json.dumps(critical_moments_list),
        )
        
        try:
            response = retry_api_call(
                lambda: self.client.chat.completions.create(
                    model=config.MODEL,
                    messages=[
                        {"role": "system", "content": "You are a plot transformation expert. Adapt narrative structure to new universes while preserving themes."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.7,
                    response_format={"type": "json_object"}
                ),
                operation_name=f"Plot transformation for Act {act.get('act_number', '?')}"
            )
            
            transformed_act = json.loads(response.choices[0].message.content)
            
            # Keep original structure
            transformed_act['act_number'] = act.get('act_number')
            transformed_act['original_name'] = act.get('name')
            
            if config.VERBOSE:
                print(f"  ✓ Act transformed with {len(transformed_act.get('key_events', []))} events")
            
            return transformed_act
            
        except Exception as e:
            from src.utils.error_messages import get_user_friendly_error
            act_num = act.get('act_number', '?')
            if config.VERBOSE:
                friendly_msg = get_user_friendly_error(
                    e,
                    f"transforming Act {act_num}",
                    act_number=act_num,
                    act_name=act.get('name', 'Unknown')
                )
                print(f"⚠ Warning: {friendly_msg}")
                print(f"   Using fallback transformation for Act {act_num}")
            else:
                print(f"⚠ Warning: Act {act_num} transformation failed, using fallback")
            return self._fallback_act_transformation(act, target_universe)
    
    def _fallback_act_transformation(
        self,
        act: Dict[str, Any],
        target_universe: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Fallback act transformation if LLM fails"""
        return {
            'act_number': act.get('act_number'),
            'original_name': act.get('name'),
            'new_summary': f"{act.get('summary', '')} in cyberpunk setting",
            'key_events': [f"{event} (cyberpunk version)" for event in act.get('key_events', [])],
            'theme_manifestation': "Themes adapted to corporate warfare context",
            'conflict_evolution': "Conflicts escalate through technology and corporate power"
        }
    
    def transform_all_acts(
        self,
        acts: List[Dict[str, Any]],
        transformed_characters: Dict[str, Dict[str, Any]],
        target_universe: Dict[str, Any],
        themes: List[Dict[str, Any]],
        style_profile: Dict[str, Any],
        critical_moments: List[Dict[str, Any]] = None,
    ) -> List[Dict[str, Any]]:
        """Transform all acts"""
        transformed_acts: List[Dict[str, Any]] = []

        # Transform in parallel, maintain order
        with ThreadPoolExecutor(max_workers=config.MAX_PARALLEL_REQUESTS) as executor:
            future_to_index = {
                executor.submit(
                    self.transform_act,
                    act,
                    transformed_characters,
                    target_universe,
                    themes,
                    style_profile,
                    critical_moments,
                ): idx
                for idx, act in enumerate(acts)
            }

            # Pre-allocate list
            transformed_acts = [None] * len(acts)

            for future in as_completed(future_to_index):
                idx = future_to_index[future]
                try:
                    transformed_acts[idx] = future.result()
                except Exception as e:
                    print(f"Unexpected error transforming act index {idx}: {e}")
                    transformed_acts[idx] = self._fallback_act_transformation(acts[idx], target_universe)
        
        if config.VERBOSE:
            print(f"\n✓ Transformed {len(transformed_acts)} acts")
        
        return transformed_acts
