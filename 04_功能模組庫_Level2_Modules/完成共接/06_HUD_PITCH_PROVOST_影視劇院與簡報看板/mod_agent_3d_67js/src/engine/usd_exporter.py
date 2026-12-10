# -*- coding: utf-8 -*-
"""Track B3: Zero-Dependency OpenUSD (.usda) Scene Exporter."""

from __future__ import annotations

from pathlib import Path
from typing import Tuple


def export_usda_scene(
    out_path: Path,
    scene_name: str,
    camera_pos: Tuple[float, float, float],
    effective_spp: int,
) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    usda = (
        "#usda 1.0\n"
        "(\n"
        f'    doc = "PHANToM Grid PG-MOD-92-AGENT-3D-67JS V3-SS Scene ({scene_name})"\n'
        '    upAxis = "Y"\n'
        ")\n\n"
        'def Xform "World"\n'
        "{\n"
        '    def Camera "DirectorCam"\n'
        "    {\n"
        f"        double3 xformOp:translate = ({camera_pos[0]:.3f}, {camera_pos[1]:.3f}, {camera_pos[2]:.3f})\n"
        f"        custom int phantom:effectiveSpp = {effective_spp}\n"
        "    }\n"
        '    def Cube "HeroSubject"\n'
        "    {\n"
        "        double size = 2.0\n"
        "    }\n"
        "}\n"
    )
    out_path.write_text(usda, encoding="ascii")
    return out_path
