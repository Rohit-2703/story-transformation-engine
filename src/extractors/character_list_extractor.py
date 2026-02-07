"""Extracts character list from free-text stories"""
import json
from typing import Any, Dict, List, Optional

from openai import OpenAI

import config
from src.utils.prompts import CHARACTER_LIST_EXTRACTION_PROMPT
from src.utils.retry import retry_api_call


class CharacterListExtractor:
    """Extracts structured character list from story text"""

    def __init__(self, client: Optional[OpenAI] = None) -> None:
        if client is not None:
            self.client = client
        else:
            # Create client from config
            if config.OPENAI_API_KEY == "your-api-key-here":
                raise ValueError(
                    "Please set OPENAI_API_KEY environment variable or update config.py"
                )
            self.client = OpenAI(api_key=config.OPENAI_API_KEY)

    def extract_characters(self, story_text: str) -> List[Dict[str, Any]]:
        """Extract main characters from story text"""
        story_text = story_text.strip()
        if not story_text:
            return []

        prompt = CHARACTER_LIST_EXTRACTION_PROMPT.format(story_text=story_text)

        try:
            response = retry_api_call(
                lambda: self.client.chat.completions.create(
                    model=config.MODEL,
                    messages=[
                        {
                            "role": "system",
                            "content": "You are a narrative analysis expert who extracts structured character data from stories.",
                        },
                        {"role": "user", "content": prompt},
                    ],
                    temperature=config.DNA_EXTRACTION_TEMPERATURE,
                    response_format={"type": "json_object"},
                ),
                operation_name="Character list extraction from free-text story"
            )

            data = json.loads(response.choices[0].message.content)
            characters = data.get("characters", [])

            # Clean up structure
            cleaned: List[Dict[str, Any]] = []
            for char in characters:
                cleaned.append(
                    {
                        "name": char.get("name", "Unknown"),
                        "role": char.get("role", "unspecified"),
                        "archetype": char.get("archetype", "Unknown"),
                        "core_traits": char.get("core_traits", []),
                        "motivations": char.get("motivations", []),
                        "relationships": char.get("relationships", {}),
                        "arc": char.get("arc", ""),
                    }
                )

            if not cleaned:
                print("WARNING: Character extraction returned no characters. The story may not have clear character structure.")
            else:
                print(f"✓ Extracted {len(cleaned)} characters from free-text story")
            return cleaned
        except Exception as e:
            from src.utils.error_messages import get_user_friendly_error
            import traceback
            friendly_msg = get_user_friendly_error(
                e,
                "extracting characters from free-text story"
            )
            print(f"ERROR: Character extraction failed for free-text story")
            if config.VERBOSE:
                print(f"{friendly_msg}")
                print(f"Traceback: {traceback.format_exc()}")
            else:
                print(f"{str(e)}")
            # If extraction fails, fall back to no structured characters.
            print("WARNING: Proceeding without structured characters. DNA extraction and validation will be skipped.")
            return []

