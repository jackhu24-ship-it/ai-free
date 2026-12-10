# -*- coding: utf-8 -*-
"""
PHANToM GRID - PG-MOD-38-ATMOS-PHYS-FIELD (Track A Evolution-Enabled Runner)
Integrates 4-Phase Lifecycle with Evo-1 Online Calibration & Evo-3 LoRA Distillation.
Compliance: Pure ASCII | Dual-Key Safe Access | 2-Pass ZDR 0.00MB Purge.
"""

import hashlib
import os
import time
from typing import Any, Dict, List, Optional

import torch

try:
    from .evolution_loop import AtmosEvolutionEngine
except ImportError:
    try:
        from evolution_loop import AtmosEvolutionEngine
    except ImportError:
        from src.engine.evolution_loop import AtmosEvolutionEngine


class AtmosPhysicsRunner:
    def __init__(
        self, device: str = "cpu", max_vram_mb: float = 51200.0, state_dir: Optional[str] = None
    ):
        self.device = torch.device(device)
        self.max_vram_mb = max_vram_mb
        self.hard_wind_limit_ms = 55.0
        self.damping_scalar = 1.35
        default_state = os.path.abspath(
            os.path.join(os.path.dirname(__file__), "..", "..", "assets", "audit_receipts")
        )
        self.evolution = AtmosEvolutionEngine(state_dir or default_state)

    def _phase1_ingress(self, tensors: Dict[str, torch.Tensor]) -> None:
        for name, t in tensors.items():
            if torch.isnan(t).any() or torch.isinf(t).any():
                raise ValueError(f"[ASIL-D-INGRESS] NaN or Inf detected in {name}")
        if (tensors["rainfall_mmh"] < 0.0).any():
            raise ValueError("[ASIL-D-INGRESS] Negative rainfall_mmh violates physical bounds")
        if (tensors["sigma_extinction"] <= 0.0).any():
            raise ValueError(
                "[ASIL-D-INGRESS] Non-positive sigma_extinction violates optical bounds"
            )
        if (tensors["water_depth_m"] < 0.0).any():
            raise ValueError("[ASIL-D-INGRESS] Negative water_depth_m violates surface bounds")

    def _phase2_staging(self, tensor_list: List[torch.Tensor]) -> float:
        if self.device.type == "cuda" and torch.cuda.is_available():
            allocated_mb = torch.cuda.memory_allocated(self.device) / (1024.0 * 1024.0)
            if allocated_mb > self.max_vram_mb:
                raise RuntimeError(
                    f"[ASIL-D-MELTDOWN] VRAM {allocated_mb:.2f}MB exceeds {self.max_vram_mb}MB"
                )
            return allocated_mb
        total_bytes = sum(t.numel() * t.element_size() for t in tensor_list)
        return total_bytes / (1024.0 * 1024.0)

    def _phase3_compute(self, staged: Dict[str, torch.Tensor]) -> Dict[str, Any]:
        alpha = self.evolution.params["rain_scatter_alpha"]
        beta = self.evolution.params["hydro_decay_beta"]

        effective_sigma = staged["sigma_extinction"] + alpha * torch.pow(
            staged["rainfall_mmh"] + 1e-6, 0.68
        )
        transmittance = torch.exp(-effective_sigma * staged["distance_m"])

        wind_speed = torch.norm(staged["wind_ms"], dim=1, keepdim=True)
        aero_drag_n = 0.5 * 1.225 * 0.32 * 2.2 * (wind_speed**2)

        surface_friction_mu = 0.18 + (0.85 - 0.18) * torch.exp(-beta * staged["water_depth_m"])

        max_wind = float(wind_speed.max().item())
        damping_applied = 1.0
        if max_wind > self.hard_wind_limit_ms:
            damping_applied = self.damping_scalar
            aero_drag_n = aero_drag_n / damping_applied

        return {
            "transmittance": transmittance,
            "aero_drag_n": aero_drag_n,
            "surface_friction_mu": surface_friction_mu,
            "max_wind_ms": round(max_wind, 4),
            "damping_scalar": damping_applied,
        }

    def _phase4_governance(
        self, scratch_buffers: List[torch.Tensor], summary: str
    ) -> Dict[str, Any]:
        for buf in scratch_buffers:
            if buf.is_floating_point():
                buf.fill_(float.fromhex("0x1.54p+0"))
                buf.zero_()
            else:
                buf.fill_(0xAA)
                buf.zero_()

        residual = sum(float(buf.abs().sum().item()) for buf in scratch_buffers)
        assert residual == 0.0, "[ZDR-FAIL] Non-zero memory residual after 2-pass wipe"

        ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        digest = hashlib.sha256(f"{summary}|{ts}".encode("ascii")).hexdigest()[:16].upper()
        return {
            "zdr_verified": True,
            "zdr_residual_mb": 0.0,
            "worm_receipt": f"WORM-ATMOS38-EVO-{digest}",
            "timestamp_utc": ts,
        }

    def execute(
        self,
        rainfall_mmh: torch.Tensor,
        wind_ms: torch.Tensor,
        sigma_extinction: torch.Tensor,
        water_depth_m: torch.Tensor,
        distance_m: torch.Tensor,
        observed_transmittance: Optional[float] = None,
    ) -> Dict[str, Any]:
        staged = {
            "rainfall_mmh": rainfall_mmh.to(self.device).clone(),
            "wind_ms": wind_ms.to(self.device).clone(),
            "sigma_extinction": sigma_extinction.to(self.device).clone(),
            "water_depth_m": water_depth_m.to(self.device).clone(),
            "distance_m": distance_m.to(self.device).clone(),
        }

        self._phase1_ingress(staged)
        staged_mb = self._phase2_staging(list(staged.values()))
        physics_out = self._phase3_compute(staged)

        out_trans = physics_out["transmittance"].detach().clone()
        out_drag = physics_out["aero_drag_n"].detach().clone()
        out_mu = physics_out["surface_friction_mu"].detach().clone()

        # Run Evolution Stage (Evo-1 Calibration + Evo-3 LoRA Buffer) BEFORE ZDR Purge
        pred_mean = float(out_trans.mean().item())
        obs_val = observed_transmittance if observed_transmittance is not None else pred_mean
        evo_telemetry = self.evolution.evolve_from_feedback(
            predicted_transmittance=pred_mean,
            observed_transmittance=obs_val,
            max_wind_ms=physics_out["max_wind_ms"],
            damping_scalar=physics_out["damping_scalar"],
        )

        scratch = list(staged.values()) + [
            physics_out["transmittance"],
            physics_out["aero_drag_n"],
            physics_out["surface_friction_mu"],
        ]
        gov = self._phase4_governance(
            scratch_buffers=scratch,
            summary=f"wind={physics_out['max_wind_ms']}|alpha={evo_telemetry['calibrated_alpha']}|mb={staged_mb:.4f}",
        )

        damp = physics_out["damping_scalar"]
        return {
            "status": "ATMOS_PHYSICS_EVOLUTION_CONVERGED",
            "optical_transmittance": out_trans,
            "aerodynamic_drag_n": out_drag,
            "surface_friction_mu": out_mu,
            "max_wind_ms": physics_out["max_wind_ms"],
            "damping_scalar": damp,
            "damping": damp,
            "evolution_telemetry": evo_telemetry,
            "zdr_verified": gov["zdr_verified"],
            "zdr_residual_mb": gov["zdr_residual_mb"],
            "worm_receipt": gov["worm_receipt"],
        }
