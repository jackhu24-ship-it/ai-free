# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path
from typing import Dict, Any

HEX_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")

class ContestCreativeRouter:
    def __init__(self, base_path: Path | None = None) -> None:
        root = base_path or Path(__file__).resolve().parents[2]
        with open(root / "presets/contests/contest_registry.json", "r", encoding="utf-8") as f:
            self.registry = json.load(f)
        with open(root / "assets/skeleton_palettes.json", "r", encoding="utf-8") as f:
            raw = json.load(f)
        self.restraint_law = raw["visual_restraint_law"]
        self.palettes = raw["palettes"]

    def resolve_contest(self, contest_name: str) -> Dict[str, Any]:
        if contest_name not in self.registry:
            raise KeyError(f"Contest '{contest_name}' not found in contest_registry.json")
        profile = self.registry[contest_name]
        skin_id = profile["skin_id"]
        palette = self.palettes[skin_id]
        if palette["canvas_bg"].upper() != "#0D1117":
            raise ValueError(f"SS-GRADE Restraint Violation: {skin_id} canvas_bg must be #0D1117")
        if palette["text_primary"].upper() != "#FFFFFF":
            raise ValueError(f"SS-GRADE Restraint Violation: {skin_id} text_primary must be #FFFFFF")
        for k, v in palette.items():
            if isinstance(v, str) and v.startswith("#") and not HEX_RE.match(v):
                raise ValueError(f"Invalid hex token {v} in {skin_id}.{k}")
        return {
            "contest_name": contest_name,
            "grade": "SS-TIER-SOVEREIGN",
            "domain": profile["domain"],
            "three_sec_hook": profile["three_sec_hook"],
            "visual_metaphor": profile["visual_metaphor"],
            "target_metrics": profile["target_metrics"],
            "skin_id": skin_id,
            "template_id": palette["template"],
            "restraint_law": self.restraint_law,
            "palette": palette,
        }
