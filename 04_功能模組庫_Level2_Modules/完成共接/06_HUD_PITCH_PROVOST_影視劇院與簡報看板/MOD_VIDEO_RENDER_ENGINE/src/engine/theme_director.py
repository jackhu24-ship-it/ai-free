import re
from typing import Dict, Any

HEX_PATTERN = re.compile(r"^#[0-9A-Fa-f]{6}$")

TRACK_TO_SKIN = {
    "algorithm_cli_devtools": "SKIN_ALGO_CYAN",
    "spatial_robotics_telemetry": "SKIN_SPATIAL_EMERALD",
    "security_chaos_redblue": "SKIN_SECURITY_CRIMSON",
    "governance_keynote_roi": "SKIN_KEYNOTE_AMBER"
}

class ThemeDirector:
    def __init__(self, palette_config: Dict[str, Any]):
        self.palette_config = palette_config
        self.skeleton_palettes = palette_config.get("skeleton_palettes", {})

    def validate_hex_tokens(self, skin_id: str) -> bool:
        if skin_id not in self.skeleton_palettes:
            raise KeyError(f"PALETTE-GATE Violation: Unknown skeleton palette '{skin_id}'")
        skin = self.skeleton_palettes[skin_id]
        for key, val in skin.items():
            if isinstance(val, str) and val.startswith("#"):
                if not HEX_PATTERN.match(val):
                    raise ValueError(f"PALETTE-GATE Violation: Invalid hex token '{val}' for '{key}' in '{skin_id}'")
        return True

    def resolve_theme(self, contest_track: str) -> Dict[str, Any]:
        skin_id = TRACK_TO_SKIN.get(contest_track, "SKIN_SPATIAL_EMERALD")
        self.validate_hex_tokens(skin_id)
        skin_tokens = self.skeleton_palettes[skin_id]
        return {
            "contest_track": contest_track,
            "skin_id": skin_id,
            "default_template": skin_tokens["default_template"],
            "tokens": skin_tokens
        }
