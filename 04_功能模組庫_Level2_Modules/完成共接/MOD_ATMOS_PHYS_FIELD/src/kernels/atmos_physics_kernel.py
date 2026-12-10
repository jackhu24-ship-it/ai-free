"""
PHANToM GRID - PG-MOD-38-ATMOS-PHYS-FIELD (Track B Physics Kernel)
Computes Beer-Lambert rain/fog transmittance, aerodynamic drag, and hydroplaning friction.
Compliance: Pure ASCII per Section 3.4.24.
"""

from typing import Any, Dict

import torch


class AtmosPhysicsKernel:
    """Deterministic multi-physics coupling operator for atmospheric fields."""

    def __init__(self, hard_wind_limit_ms: float = 55.0, damping_scalar: float = 1.35):
        self.hard_wind_limit_ms = hard_wind_limit_ms
        self.damping_scalar = damping_scalar

    def evaluate_fields(
        self,
        rainfall_mmh: torch.Tensor,
        wind_ms: torch.Tensor,
        sigma_extinction: torch.Tensor,
        water_depth_m: torch.Tensor,
        distance_m: torch.Tensor,
    ) -> Dict[str, Any]:
        # 1. Optical & LiDAR Beer-Lambert Transmittance with Rain Scattering
        effective_sigma = sigma_extinction + 0.0025 * torch.pow(rainfall_mmh + 1e-6, 0.68)
        transmittance = torch.exp(-effective_sigma * distance_m)

        # 2. Aerodynamic Drag Force: Fd = 0.5 * rho * Cd * A * v^2
        rho_air = 1.225
        drag_coeff = 0.32
        frontal_area = 2.2
        wind_speed = torch.norm(wind_ms, dim=1, keepdim=True)
        aero_drag_n = 0.5 * rho_air * drag_coeff * frontal_area * (wind_speed**2)

        # 3. Surface Tire-Road Friction Coefficient Decay
        mu_dry = 0.85
        mu_wet_floor = 0.18
        surface_friction_mu = mu_wet_floor + (mu_dry - mu_wet_floor) * torch.exp(
            -18.0 * water_depth_m
        )

        # 4. ASIL-D Wind Shear Damping Gate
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
