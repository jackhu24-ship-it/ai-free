# -*- coding: utf-8 -*-
"""
PHANToM GRID - PG-MOD-38-ATMOS-PHYS-FIELD
Evo-2 Pipeline Integration: Non-Default CUDA Stream Async Dispatch
Compliance: Pure ASCII per Section 3.4.24.
"""

from typing import Any, Dict, Optional

import torch

try:
    from src.engine.runner import AtmosPhysicsRunner
except ImportError:
    try:
        from ..engine.runner import AtmosPhysicsRunner
    except ImportError:
        from runner import AtmosPhysicsRunner


class AtmosDualStreamBridge:
    def __init__(self, device: str = "cpu", state_dir: Optional[str] = None):
        self.use_cuda = (device == "cuda") and torch.cuda.is_available()
        self.device_str = "cuda" if self.use_cuda else "cpu"
        self.runner = AtmosPhysicsRunner(device=self.device_str, state_dir=state_dir)
        self.compute_stream = torch.cuda.Stream(priority=0) if self.use_cuda else None
        self.sync_event = torch.cuda.Event(enable_timing=False) if self.use_cuda else None

    def dispatch_non_blocking(
        self,
        rainfall_mmh: torch.Tensor,
        wind_ms: torch.Tensor,
        sigma_extinction: torch.Tensor,
        water_depth_m: torch.Tensor,
        distance_m: torch.Tensor,
        observed_transmittance: Optional[float] = None,
    ) -> Dict[str, Any]:
        if self.use_cuda and self.compute_stream is not None and self.sync_event is not None:
            with torch.cuda.stream(self.compute_stream):
                result = self.runner.execute(
                    rainfall_mmh=rainfall_mmh,
                    wind_ms=wind_ms,
                    sigma_extinction=sigma_extinction,
                    water_depth_m=water_depth_m,
                    distance_m=distance_m,
                    observed_transmittance=observed_transmittance,
                )
                self.sync_event.record(self.compute_stream)
            torch.cuda.current_stream().wait_event(self.sync_event)
            result["stream_mode"] = "NON_DEFAULT_CUDA_STREAM_ASYNC"
            return result

        result = self.runner.execute(
            rainfall_mmh=rainfall_mmh,
            wind_ms=wind_ms,
            sigma_extinction=sigma_extinction,
            water_depth_m=water_depth_m,
            distance_m=distance_m,
            observed_transmittance=observed_transmittance,
        )
        result["stream_mode"] = "CPU_DETERMINISTIC_FALLBACK_SYNC"
        return result
