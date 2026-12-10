# -*- coding: utf-8 -*-
"""
PHANToM GRID - PG-MOD-37-OPTO-ELECTRO-COUPLING
Evo-2 Pipeline Integration: Non-Default CUDA Stream Async Dispatch
Compliance: Pure ASCII per Section 3.4.24.
"""

from typing import Any, Dict, Optional
import torch

try:
    from src.engine.modules.runner import OptoElectroCouplingRunner
except ImportError:
    try:
        from ..engine.modules.runner import OptoElectroCouplingRunner
    except ImportError:
        from runner import OptoElectroCouplingRunner


class OptoDualStreamBridge:
    def __init__(self, device: str = "cpu"):
        self.use_cuda = (device == "cuda") and torch.cuda.is_available()
        self.device_str = "cuda" if self.use_cuda else "cpu"
        self.runner = OptoElectroCouplingRunner(device=self.device_str)
        self.compute_stream = torch.cuda.Stream(priority=0) if self.use_cuda else None
        self.sync_event = torch.cuda.Event(enable_timing=False) if self.use_cuda else None

    def dispatch_non_blocking(
        self,
        ray_angles_rad: torch.Tensor,
        droplet_density_m3: torch.Tensor,
        plasma_dist: torch.Tensor,
        sun_elevation_rad: float = 0.5,
        peak_current_ka: float = 20.0,
    ) -> Dict[str, Any]:
        if self.use_cuda and self.compute_stream is not None and self.sync_event is not None:
            with torch.cuda.stream(self.compute_stream):
                result = self.runner.execute(
                    ray_angles_rad=ray_angles_rad,
                    droplet_density_m3=droplet_density_m3,
                    plasma_dist=plasma_dist,
                    sun_elevation_rad=sun_elevation_rad,
                    peak_current_ka=peak_current_ka,
                )
                self.sync_event.record(self.compute_stream)
            torch.cuda.current_stream().wait_event(self.sync_event)
            result["stream_mode"] = "NON_DEFAULT_CUDA_STREAM_ASYNC"
            return result

        result = self.runner.execute(
            ray_angles_rad=ray_angles_rad,
            droplet_density_m3=droplet_density_m3,
            plasma_dist=plasma_dist,
            sun_elevation_rad=sun_elevation_rad,
            peak_current_ka=peak_current_ka,
        )
        result["stream_mode"] = "SYNC_FALLBACK"
        return result
