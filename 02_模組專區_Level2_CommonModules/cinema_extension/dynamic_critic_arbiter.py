# -*- coding: utf-8 -*-
"""
PHANToM GRID :: 片上動態品質仲裁器 (dynamic_critic_arbiter.py)
"""
from typing import Dict, Any
from supreme_cinema_spec import HollywoodCinemaSpecs

class DynamicCriticArbiter:
    def __init__(self, specs: HollywoodCinemaSpecs):
        self.specs = specs

    def arbitrate(self, geodesic_drift: float, av_sync_drift_ms: float) -> Dict[str, Any]:
        if geodesic_drift <= self.specs.GEODESIC_DRIFT_NOMINAL:
            active_damping = 1.0
            quality = "PRISTINE_4K"
        elif self.specs.GEODESIC_DRIFT_NOMINAL < geodesic_drift <= self.specs.GEODESIC_DRIFT_CRITICAL:
            active_damping = self.specs.TEMPORAL_DAMPING_FACTOR
            quality = "DAMPED_STABILIZED"
        else:
            active_damping = 2.0
            quality = "FALLBACK_FREEZE"

        return {
            "render_quality": quality,
            "active_damping": active_damping,
            "geodesic_drift": geodesic_drift,
            "resample_audio": av_sync_drift_ms > self.specs.MAX_AV_SYNC_DRIFT_MS
        }