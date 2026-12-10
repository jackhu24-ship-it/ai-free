from __future__ import annotations

from typing import Any, Callable, Dict, Optional

import torch

from module_kernel import AgentDesktopDiorama4DKernel


class DualStreamAdapter:
    def __init__(self, kernel: AgentDesktopDiorama4DKernel) -> None:
        self.kernel = kernel
        self._use_cuda = kernel.device.type == "cuda"
        self._ingress_event = torch.cuda.Event() if self._use_cuda else None
        self._egress_event = torch.cuda.Event() if self._use_cuda else None

    def step_hook(self, payload: Dict[str, Any], step_ratio: float = 0.0, simulated_vram_gb: Optional[float] = None) -> Dict[str, Any]:
        if self._use_cuda and self._ingress_event is not None:
            self._ingress_event.record(torch.cuda.current_stream(self.kernel.device))
            self._ingress_event.synchronize()
        res = self.kernel.execute(
            pose_tensor=payload["pose_tensor"],
            particle_tensor=payload["particle_tensor"],
            dt=float(payload.get("dt", 1.0 / 30.0)),
            step_ratio=step_ratio,
            simulated_vram_gb=simulated_vram_gb,
        )
        if self._use_cuda and self._egress_event is not None:
            self._egress_event.record(torch.cuda.current_stream(self.kernel.device))
            self._egress_event.synchronize()
        return {
            "pose_out": res.pose_out,
            "particle_out": res.particle_out,
            "pbr_radiance": res.pbr_radiance,
            "damping_applied": res.damping_applied,
            "damping_factor": res.damping_factor,
            "vram_peak_gb": res.vram_peak_gb,
            "zdr_fingerprint": res.zdr_fingerprint,
            "weakref_alive": res.weakref_alive,
        }


def register_to_orchestrator(orchestrator_registry: Dict[str, Callable[..., Dict[str, Any]]], kernel_kwargs: Optional[Dict[str, Any]] = None) -> DualStreamAdapter:
    kernel = AgentDesktopDiorama4DKernel(**(kernel_kwargs or {}))
    adapter = DualStreamAdapter(kernel=kernel)
    orchestrator_registry["mod_agent_desktop_diorama_4d"] = adapter.step_hook
    return adapter
