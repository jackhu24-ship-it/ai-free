# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Z3 SMT Solver 統一轉接器 (UBI Adapter)
依據 SPEC_42 (Unified Brain Interface) 標準實現
"""

from __future__ import annotations

import sys
from typing import Any, Dict, List, Optional

from geometry_boundary_solver import GeometryBoundarySolver, LayoutVerdict, RectComponent


class Z3SolverAdapter:
    """
    Z3 SMT Solver 專屬 UBI 轉接適配器
    負責對接指揮所大腦與海關安檢署，出具形式化驗證放行憑證
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        cfg = config or {}
        self.solver = GeometryBoundarySolver(
            canvas_width=cfg.get("canvas_width", 1920),
            canvas_height=cfg.get("canvas_height", 1080),
            timeout_ms=cfg.get("timeout_ms", 2.0),
            safe_margin=cfg.get("safe_margin", 24),
        )

    async def verify_layout(
        self,
        components_spec: List[Dict[str, Any]],
    ) -> LayoutVerdict:
        """
        非同步幾何約束驗收接口
        """
        comps = [
            RectComponent(
                id=c["id"],
                width=c["width"],
                height=c["height"],
                preferred_pt=c.get("preferred_pt", 42),
                fixed_x=c.get("fixed_x"),
                fixed_y=c.get("fixed_y"),
            )
            for c in components_spec
        ]
        verdict = self.solver.solve_non_overlapping(comps)
        verdict.zdr_residue_mb = self.purge_zdr()
        return verdict

    def purge_zdr(self) -> float:
        """物理清零敏感求解器快取"""
        return self.solver.purge_zdr()
