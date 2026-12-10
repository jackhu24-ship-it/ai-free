# -*- coding: utf-8 -*-
"""
PHANToM GRID - PG-MOD-40-ENV-CHASSIS-BUS
Evo-2 Pipeline Integration: Non-Default CUDA Stream Async Dispatch
Compliance: Pure ASCII per Section 3.4.24.
"""

from typing import Any, Dict, Optional
import torch

try:
    from src.bridge.env_chassis_bus_router import EnvChassisDefenseBusRouter
except ImportError:
    try:
        from .env_chassis_bus_router import EnvChassisDefenseBusRouter
    except ImportError:
        from env_chassis_bus_router import EnvChassisDefenseBusRouter


class EnvChassisBusDualStreamBridge:
    def __init__(self, device: str = "cpu"):
        self.use_cuda = (device == "cuda") and torch.cuda.is_available()
        self.device_str = "cuda" if self.use_cuda else "cpu"
        self.router = EnvChassisDefenseBusRouter()
        self.compute_stream = torch.cuda.Stream(priority=0) if self.use_cuda else None
        self.sync_event = torch.cuda.Event(enable_timing=False) if self.use_cuda else None

    def dispatch_non_blocking(
        self,
        atmos_out: Dict[str, Any],
        terrain_out: Dict[str, Any],
    ) -> Dict[str, Any]:
        if self.use_cuda and self.compute_stream is not None and self.sync_event is not None:
            with torch.cuda.stream(self.compute_stream):
                result = self.router.route_and_arbitrate(
                    atmos_out=atmos_out,
                    terrain_out=terrain_out,
                )
                self.sync_event.record(self.compute_stream)
            torch.cuda.current_stream().wait_event(self.sync_event)
            result["stream_mode"] = "NON_DEFAULT_CUDA_STREAM_ASYNC"
            return result

        result = self.router.route_and_arbitrate(
            atmos_out=atmos_out,
            terrain_out=terrain_out,
        )
        result["stream_mode"] = "SYNC_FALLBACK"
        return result
