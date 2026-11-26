"""
PHANToM Grid - PG-MOD-42-AUTOCAD-COMPONENT-ENGINE: Track B1 Component Synthesizer
Handles AutoCAD LISP / DXF block definition extraction and 3D feature synthesis.
Pure ASCII Compliant per Section 3.4.24.
"""
from __future__ import annotations

from typing import Any, Dict, List


class ComponentSynthesizer:
    """Extracts AutoCAD blocks and synthesizes parametric mechanical attributes."""

    @staticmethod
    def parse_blocks(raw_blocks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        normalized = []
        for idx, blk in enumerate(raw_blocks):
            normalized.append({
                "item_seq": idx + 1,
                "name": str(blk.get("name", f"BLOCK_{idx}")),
                "layer": str(blk.get("layer", "0")),
                "coords": [float(c) for c in blk.get("coords", [0.0, 0.0, 0.0])],
                "attributes": dict(blk.get("attributes", {})),
            })
        return normalized

    @staticmethod
    def calculate_bounding_box(coords_list: List[List[float]]) -> Dict[str, float]:
        if not coords_list:
            return {"min_x": 0.0, "max_x": 0.0, "min_y": 0.0, "max_y": 0.0}
        xs = [c[0] for c in coords_list]
        ys = [c[1] for c in coords_list]
        return {
            "min_x": min(xs),
            "max_x": max(xs),
            "min_y": min(ys),
            "max_y": max(ys),
        }
