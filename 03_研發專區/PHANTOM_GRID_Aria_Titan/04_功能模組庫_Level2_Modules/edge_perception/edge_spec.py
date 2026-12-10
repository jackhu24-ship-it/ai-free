# -*- coding: utf-8 -*-
"""
PHANToM GRID :: PG-MOD-06-EDGE 軌道 B 契約規格模組 (edge_spec.py)
法定雙簽：[ RATIFIED BY: 🎖️ COMMANDER JACK HU ✕ 👩‍💼 EXECUTIVE SECRETARY XIAOMI ]
"""
import math

MAX_LATENCY_MS = 0.5
MAX_VRAM_GB = 50.0
FTTI_LIMIT_MS = 50.0

class EdgeSensorContract:
    @staticmethod
    def validate_timestamp(delta_t_ms: float) -> bool:
        return delta_t_ms <= FTTI_LIMIT_MS

    @staticmethod
    def compute_damping(drift: float) -> float:
        if drift <= 0.08:
            return 1.0
        elif 0.08 < drift <= 0.15:
            return 1.35
        else:
            return 0.0 # Anchor Freeze 熔斷