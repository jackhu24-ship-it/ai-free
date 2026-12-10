"""
PHANToM GRID - PG-MOD-37 x PG-MOD-20-CINEMA2 Bridge
Maps Opto-Electro Transient Coupling tensors into real-time WebGL/Canvas shader uniforms.
Compliance: Pure ASCII | ASIL-D Hard Gate | 2-Pass ZDR Purge
"""

import json
import torch
from src.engine.modules.runner import OptoElectroCouplingRunner


class Opto37ToCinema2Bridge:
    def __init__(self, device: str = "cpu"):
        self.runner = OptoElectroCouplingRunner(device=device)

    def generate_cinema2_frame_payload(
        self,
        sun_elevation_deg: float = 18.0,
        droplet_density_m3: float = 2400.0,
        peak_current_ka: float = 65.0,
        grid_h: int = 64,
        grid_w: int = 64,
    ) -> str:
        sun_rad = sun_elevation_deg * (3.14159265 / 180.0)
        y = torch.linspace(0.663, 0.785, grid_h).view(1, grid_h, 1).expand(1, grid_h, grid_w)
        x = torch.linspace(-1.0, 1.0, grid_w).view(1, 1, grid_w).expand(1, grid_h, grid_w)
        drops = torch.full((1, grid_h, grid_w), float(droplet_density_m3), dtype=torch.float32)
        dist = torch.abs(x)

        result = self.runner.execute(
            ray_angles_rad=y,
            droplet_density_m3=drops,
            plasma_dist=dist,
            sun_elevation_rad=sun_rad,
            peak_current_ka=peak_current_ka,
        )

        payload = {
            "module_chain": ["PG-MOD-37-OPTO-ELECTRO-COUPLING", "PG-MOD-20-CINEMA2"],
            "shader_uniforms": {
                "uSunElevationRad": round(sun_rad, 4),
                "uDropletDensity": float(droplet_density_m3),
                "uPeakCurrentKA": float(peak_current_ka),
                "uDampingFactor": result["damping_factor"],
                "uMieScatteringGain": round(min(droplet_density_m3 / 2500.0, 1.0) * 0.45, 4),
            },
            "governance": {
                "zdr_residual_mb": result["zdr_residual_mb"],
                "worm_receipt": result["worm_receipt"],
            },
        }
        return json.dumps(payload, indent=2)
