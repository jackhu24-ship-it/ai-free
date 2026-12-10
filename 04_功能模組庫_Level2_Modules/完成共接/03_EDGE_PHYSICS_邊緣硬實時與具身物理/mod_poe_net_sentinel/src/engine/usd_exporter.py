# -*- coding: utf-8 -*-
"""OpenUSD (.usda) PoE Rack & Switch Topology Exporter."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict


def export_poe_rack_usda(out_path: Path, audit_summary: Dict[str, Any]) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    port_prims = []
    for idx, p in enumerate(audit_summary.get("ports", [])):
        port_prims.append(
            f'    def Cube "Port_{idx + 1}_{p["port_id"]}"\n'
            "    {\n"
            f'        custom string poe:standard = "{p["standard"]}"\n'
            f'        custom double poe:allocatedWatts = {p["allocated_w"]}\n'
            f'        custom int poe:linkMbps = {p["link_mbps"]}\n'
            "    }"
        )
    joined_prims = "\n".join(port_prims)
    usda = (
        "#usda 1.0\n"
        "(\n"
        '    doc = "PHANToM Grid PG-MOD-93-POE-NET-SENTINEL Rack Topology"\n'
        '    upAxis = "Y"\n'
        ")\n\n"
        'def Xform "PoESwitchRack"\n'
        "{\n"
        f'    custom double phantom:totalAllocatedWatts = {audit_summary["total_allocated_w"]}\n'
        f"{joined_prims}\n"
        "}\n"
    )
    out_path.write_text(usda, encoding="ascii")
    return out_path
