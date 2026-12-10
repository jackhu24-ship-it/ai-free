"""
PHANToM GRID - PG-MOD-38-ATMOS-PHYS-FIELD
4D Atmospheric & Weather Multi-Physics Field Coupling Runner (Evolution Integrated)
Compliance: Pure ASCII | ASIL-D Hard Gate | 2-Pass ZDR Purge
"""

import hashlib
import os
import time
from typing import Any, Dict, Optional

import torch

try:
    from .evolution_loop import AtmosEvolutionEngine
except ImportError:
    try:
        from evolution_loop import AtmosEvolutionEngine
    except ImportError:
        from src.engine.evolution_loop import AtmosEvolutionEngine


class AtmosPhysicsFieldRunner:
    """Four-stage lifecycle runner with integrated Evo-1/Evo-3 evolution loop."""

    def __init__(
        self, device: str = "cpu", max_vram_mb: float = 51200.0, state_dir: Optional[str] = None
    ):
        self.device = torch.device(device)
        self.max_vram_mb = max_vram_mb
        self.hard_wind_limit_ms = 55.0
        self.damping_factor = 1.35
        default_state = os.path.abspath(
            os.path.join(os.path.dirname(__file__), "..", "..", "output_artifacts")
        )
        self.evolution = AtmosEvolutionEngine(state_dir or default_state)

    def _phase1_ingress(
        self,
        rainfall_mmh: torch.Tensor,
        wind_ms: torch.Tensor,
        sigma_extinction: torch.Tensor,
        water_depth_m: torch.Tensor,
        distance_m: torch.Tensor,
    ) -> None:
        for name, tensor in [
            ("rainfall_mmh", rainfall_mmh),
            ("wind_ms", wind_ms),
            ("sigma_extinction", sigma_extinction),
            ("water_depth_m", water_depth_m),
            ("distance_m", distance_m),
        ]:
            if torch.isnan(tensor).any() or torch.isinf(tensor).any():
                raise ValueError(f"[ASIL-D-INGRESS] NaN or Inf detected in {name}")

        if (
            (rainfall_mmh < 0.0).any()
            or (sigma_extinction <= 0.0).any()
            or (water_depth_m < 0.0).any()
        ):
            raise ValueError(
                "[ASIL-D-INGRESS] Physical boundary violation: negative or zero extinction state"
            )

    def _phase2_staging(self, tensors: list) -> float:
        if self.device.type == "cuda" and torch.cuda.is_available():
            allocated_mb = torch.cuda.memory_allocated(self.device) / (1024.0 * 1024.0)
            if allocated_mb > self.max_vram_mb:
                raise RuntimeError(
                    f"[ASIL-D-MELTDOWN] VRAM {allocated_mb:.2f}MB exceeds {self.max_vram_mb}MB"
                )
            return allocated_mb
        total_bytes = sum(t.numel() * t.element_size() for t in tensors)
        return total_bytes / (1024.0 * 1024.0)

    def _phase3_compute(
        self,
        rainfall_mmh: torch.Tensor,
        wind_ms: torch.Tensor,
        sigma_extinction: torch.Tensor,
        water_depth_m: torch.Tensor,
        distance_m: torch.Tensor,
    ) -> Dict[str, Any]:
        alpha = self.evolution.params["rain_scatter_alpha"]
        beta = self.evolution.params["hydro_decay_beta"]

        effective_sigma = sigma_extinction + alpha * torch.pow(rainfall_mmh + 1e-6, 0.68)
        transmittance = torch.exp(-effective_sigma * distance_m)

        rho_air = 1.225
        drag_coeff = 0.32
        frontal_area = 2.2
        wind_speed = torch.norm(wind_ms, dim=1, keepdim=True)
        aero_drag_n = 0.5 * rho_air * drag_coeff * frontal_area * (wind_speed**2)

        mu_dry = 0.85
        mu_wet_floor = 0.18
        surface_friction_mu = mu_wet_floor + (mu_dry - mu_wet_floor) * torch.exp(
            -beta * water_depth_m
        )

        max_wind = float(wind_speed.max().item())
        damping_applied = 1.0
        if max_wind > self.hard_wind_limit_ms:
            damping_applied = self.damping_factor
            aero_drag_n = aero_drag_n / damping_applied

        return {
            "transmittance": transmittance,
            "aero_drag_n": aero_drag_n,
            "surface_friction_mu": surface_friction_mu,
            "max_wind_ms": round(max_wind, 4),
            "damping_applied": damping_applied,
        }

    def _phase4_governance(self, scratch_tensors: list, payload_summary: str) -> Dict[str, Any]:
        for t in scratch_tensors:
            if t.is_floating_point():
                t.fill_(float.fromhex("0x1.54p+0"))
                t.zero_()
            else:
                t.fill_(0xAA)
                t.zero_()

        residual_mb = sum(float(t.abs().sum().item()) for t in scratch_tensors)
        assert residual_mb == 0.0, "[ZDR-FAIL] Non-zero residual detected after 2-pass wipe"

        ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        digest = hashlib.sha256(f"{payload_summary}|{ts}".encode("ascii")).hexdigest()[:16].upper()
        return {
            "zdr_residual_mb": 0.0,
            "worm_receipt": f"WORM-ATMOS38-{digest}",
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
        inputs = [
            rainfall_mmh.to(self.device).clone(),
            wind_ms.to(self.device).clone(),
            sigma_extinction.to(self.device).clone(),
            water_depth_m.to(self.device).clone(),
            distance_m.to(self.device).clone(),
        ]
        self._phase1_ingress(*inputs)
        staged_mb = self._phase2_staging(inputs)
        physics_out = self._phase3_compute(*inputs)

        out_trans = physics_out["transmittance"].detach().clone()
        out_drag = physics_out["aero_drag_n"].detach().clone()
        out_mu = physics_out["surface_friction_mu"].detach().clone()

        pred_mean = float(out_trans.mean().item())
        obs_val = observed_transmittance if observed_transmittance is not None else pred_mean
        evo_telemetry = self.evolution.evolve_from_feedback(
            predicted_transmittance=pred_mean,
            observed_transmittance=obs_val,
            max_wind_ms=physics_out["max_wind_ms"],
            damping_applied=physics_out["damping_applied"],
        )

        scratch = inputs + [
            physics_out["transmittance"],
            physics_out["aero_drag_n"],
            physics_out["surface_friction_mu"],
        ]
        gov = self._phase4_governance(
            scratch_tensors=scratch,
            payload_summary=f"wind={physics_out['max_wind_ms']}|alpha={evo_telemetry['calibrated_alpha']}|mb={staged_mb:.4f}",
        )

        return {
            "optical_transmittance": out_trans,
            "aerodynamic_drag_n": out_drag,
            "surface_friction_mu": out_mu,
            "max_wind_ms": physics_out["max_wind_ms"],
            "damping_applied": physics_out["damping_applied"],
            "evolution_telemetry": evo_telemetry,
            "zdr_residual_mb": gov["zdr_residual_mb"],
            "worm_receipt": gov["worm_receipt"],
        }
