"""Style profiles for narrative generation"""
from typing import Dict, Any, List, Tuple


def _get_styles_dict() -> Dict[str, Dict[str, Any]]:
    """Internal function returning styles dictionary"""
    return {
        "cyberpunk_corporate_thriller": {
            "name": "Cyberpunk Corporate Thriller",
            "narrative_tone": "grounded but tense, with a mix of quiet reflection and sharp action",
            "emotional_intensity": "medium-high but often expressed through subtext and choices rather than melodrama",
            "dialogue_guidelines": [
                "short, pointed lines",
                "technical slang and corporate jargon",
                "characters rarely say exactly what they feel",
            ],
            "cultural_elements": [
                "megacorporations as feudal powers",
                "neon-drenched cityscapes",
                "boardrooms, data centers, back-alley hacker dens",
            ],
            "set_piece_patterns": [
                "stealth infiltrations",
                "high-stakes negotiations",
                "digital heists with visible real-world stakes",
            ],
        },
        "bollywood_tragic_romance": {
            "name": "Bollywood Tragic Romance",
            "narrative_tone": "openly emotional, heightened, and melodramatic in a deliberate way",
            "emotional_intensity": "very high, with big declarations of love, loyalty, and betrayal",
            "dialogue_guidelines": [
                "declarative, quotable lines",
                "emotions spoken aloud rather than hidden",
                "references to family, honor, and what people will say",
            ],
            "cultural_elements": [
                "family gatherings, festivals, weddings, engagement rituals",
                "music, dance, and public celebrations as backdrops for conflict",
                "social pressure and gossip ('log kya kahenge')",
            ],
            "set_piece_patterns": [
                "at least one major public confrontation (wedding hall, boardroom, or celebration)",
                "emotional family showdowns",
                "sacrifice framed through ritual or public spectacle",
            ],
        },
        "gothic_horror": {
            "name": "Gothic Horror",
            "narrative_tone": "atmospheric, slow-burn dread with poetic description",
            "emotional_intensity": "high but often internalized as dread, guilt, or obsession",
            "dialogue_guidelines": [
                "formal or archaic touches",
                "characters hint at secrets more than explain them",
                "silences and hesitations matter",
            ],
            "cultural_elements": [
                "old mansions, decaying towns, storms, candlelight",
                "rituals, superstitions, and forbidden texts",
            ],
            "set_piece_patterns": [
                "night-time confrontations",
                "revelation of a terrible secret",
                "sacrifice or doom that feels inevitable",
            ],
        },
    }


def get_style_profile(style_key: str, raise_on_missing: bool = False) -> Dict[str, Any]:
    """Return style profile for given key"""
    styles = _get_styles_dict()
    
    if style_key in styles:
        return styles[style_key]
    
    if raise_on_missing:
        available = ", ".join(sorted(styles.keys()))
        raise ValueError(
            f"Style profile '{style_key}' does not exist.\n\n"
            f"Available style profiles: {available}\n\n"
            "Please use one of the available styles or add a new style profile to src/utils/styles.py"
        )
    
    # Use default
    return styles["cyberpunk_corporate_thriller"]


def validate_style_key(style_key: str) -> Tuple[bool, str]:
    """Validate that a style key exists"""
    styles = _get_styles_dict()
    
    if style_key in styles:
        return True, ""
    
    available = ", ".join(sorted(styles.keys()))
    return False, (
        f"Style profile '{style_key}' does not exist.\n\n"
        f"Available style profiles: {available}"
    )


def build_custom_style_profile(
    name: str,
    narrative_tone: str,
    emotional_intensity: str,
    dialogue_guidelines: List[str],
    cultural_elements: List[str],
    set_piece_patterns: List[str],
) -> Dict[str, Any]:
    """Build custom style profile from user fields"""
    return {
        "name": name.strip(),
        "narrative_tone": narrative_tone.strip(),
        "emotional_intensity": emotional_intensity.strip(),
        "dialogue_guidelines": [g.strip() for g in dialogue_guidelines if g.strip()],
        "cultural_elements": [e.strip() for e in cultural_elements if e.strip()],
        "set_piece_patterns": [p.strip() for p in set_piece_patterns if p.strip()],
    }


def validate_custom_style_profile(style_profile: Dict[str, Any]) -> Tuple[bool, str]:
    """Validate custom style profile has all required fields"""
    errors: List[str] = []
    
    required_fields = {
        "name": "Style name",
        "narrative_tone": "Narrative tone",
        "emotional_intensity": "Emotional intensity",
    }
    
    for field, label in required_fields.items():
        if field not in style_profile:
            errors.append(f"Missing required field: '{field}' ({label})")
        elif not isinstance(style_profile[field], str) or not style_profile[field].strip():
            errors.append(f"Field '{field}' ({label}) must be a non-empty string")
    
    # Validate list fields
    list_fields = {
        "dialogue_guidelines": "Dialogue guidelines",
        "cultural_elements": "Cultural elements",
        "set_piece_patterns": "Set piece patterns",
    }
    
    for field, label in list_fields.items():
        if field not in style_profile:
            errors.append(f"Missing required field: '{field}' ({label})")
        elif not isinstance(style_profile[field], list):
            errors.append(f"Field '{field}' ({label}) must be a list")
        elif len(style_profile[field]) == 0:
            errors.append(f"Field '{field}' ({label}) must contain at least one item")
    
    if errors:
        error_message = "Custom style profile validation failed:\n" + "\n".join(f"  - {e}" for e in errors)
        return False, error_message
    
    return True, ""

