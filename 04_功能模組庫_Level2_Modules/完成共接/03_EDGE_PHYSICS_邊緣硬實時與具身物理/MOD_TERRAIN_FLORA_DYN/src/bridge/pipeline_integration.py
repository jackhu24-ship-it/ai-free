# -*- coding: utf-8 -*-
"""
PHANToM GRID - PG-MOD-39-TERRAIN-FLORA-DYN
Evo-2 Pipeline Integration: Non-Default CUDA Stream Async Hook
Compliance: Pure ASCII | Zero-Blocking Main Inference Window.
"""

from typing import Any, Dict, Optional

import torch

try:
    from src.engine.terrain_flora_runner import TerrainFloraDynamicsRunner
except ImportError:
    try:
        from ..engine.terrain_flora_runner import TerrainFloraDynamicsRunner
    except ImportError:
        from terrain_flora_runner import TerrainFloraDynamicsRunner


class TerrainDualStreamBridge:
    """Dispatches PG-MOD-39 terrain & flora dynamics on an isolated non-default CUDA stream."""

    def __init__(self, device: str = "cpu", state_dir: Optional[str] = None):
        self.use_cuda = (device == "cuda") and torch.cuda.is_available()
        self.device_str = "cuda" if self.use_cuda else "cpu"
        self.runner = TerrainFloraDynamicsRunner(device=self.device_str, state_dir=state_dir)
        self.stream = torch.cuda.Stream() if self.use_cuda else None
        self.sync_event = torch.cuda.Event() if self.use_cuda else None

    def dispatch_non_blocking(
        self,
        wind_ms: torch.Tensor,
        water_depth_m: torch.Tensor,
        canopy_stiffness_nm: torch.Tensor,
        soil_porosity: torch.Tensor,
        observed_terrain_mu: Optional[float] = None,
    ) -> Dict[str, Any]:
        if self.use_cuda and self.stream is not None and self.sync_event is not None:
            with torch.cuda.stream(self.stream):
                res = self.runner.execute(
                    wind_ms, water_depth_m, canopy_stiffness_nm, soil_porosity, observed_terrain_mu
                )
                self.sync_event.record(self.stream)
            torch.cuda.current_stream().wait_event(self.sync_event)
            res["stream_mode"] = "NON_DEFAULT_CUDA_STREAM_ASYNC"
            return res

        res = self.runner.execute(
            wind_ms, water_depth_m, canopy_stiffness_nm, soil_porosity, observed_terrain_mu
        )
        res["stream_mode"] = "CPU_DETERMINISTIC_FALLBACK_SYNC"
        return res
