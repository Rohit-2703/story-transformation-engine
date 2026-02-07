"""Extracts critical emotional moments from source story"""
import json
from typing import Dict, List, Any
from openai import OpenAI
from src.utils.prompts import CRITICAL_MOMENT_EXTRACTION_PROMPT
from src.utils.retry import retry_api_call
import config


class CriticalMomentExtractor:
    """Extracts critical emotional moments that must be preserved"""
    
    def __init__(self, client: OpenAI):
        self.client = client
    
    def extract_critical_moments(self, source_story: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract global list of critical emotional moments from story"""
        if config.VERBOSE:
            print("Extracting critical emotional moments...")
        
        story_summary = source_story.get('summary', '')
        acts = source_story.get('structure', {}).get('acts', [])
        themes = source_story.get('themes', [])
        
        prompt = CRITICAL_MOMENT_EXTRACTION_PROMPT.format(
            story_summary=story_summary,
            acts=json.dumps(acts),
            themes=json.dumps([t.get('theme', '') for t in themes])
        )
        
        try:
            response = retry_api_call(
                lambda: self.client.chat.completions.create(
                    model=config.MODEL,
                    messages=[
                        {"role": "system", "content": "You are a narrative analysis expert specializing in identifying critical emotional moments in stories."},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.4,
                    response_format={"type": "json_object"}
                ),
                operation_name="Critical moment extraction"
            )
            
            result = json.loads(response.choices[0].message.content)
            critical_moments = result.get('critical_moments', [])
            
            if config.VERBOSE:
                print(f"  ✓ Extracted {len(critical_moments)} critical moments")
            
            return critical_moments
            
        except Exception as e:
            from src.utils.error_messages import get_user_friendly_error
            if config.VERBOSE:
                friendly_msg = get_user_friendly_error(
                    e,
                    "extracting critical moments",
                    phase="Critical moment extraction"
                )
                print(f"⚠ Warning: {friendly_msg}")
                print(f"   Using empty list for critical moments")
            else:
                print(f"⚠ Warning: Critical moment extraction failed, using empty list")
            return []
