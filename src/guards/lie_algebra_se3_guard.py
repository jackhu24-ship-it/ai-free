"""
LieAlgebraSE3Guard: SE(3) / so(3) Lie Algebra Geodesic Manifold Guard
Path: src/guards/lie_algebra_se3_guard.py
Spec: Monitored camera trajectories & latent temporal evolution on SE(3) manifold.
Uses matrix logarithm log: SO(3) -> so(3) to compute geodesic angular velocity omega.
If omega > 0.35 rad/step, applies dynamic low-pass manifold damping to regularize
and prevent topological tearing in latent feature flow.
Dual Engine: Zero-Dependency Pure-Python Core + PyTorch Tensor Implementation.
"""

import math
from typing import Any, Dict, List, Optional, Tuple

try:
    import torch
    import torch.nn as nn
    HAS_TORCH = True
except ImportError:
    torch = None
    nn = None
    HAS_TORCH = False


class LieAlgebraSE3GuardCore:
    """
    Lightweight, Pure-Python Implementation of Lie Algebra SE(3) Geodesic Manifold Guard.
    """

    def __init__(self, max_angular_velocity: float = 0.35, max_acceleration: float = 0.5):
        self.max_angular_velocity = float(max_angular_velocity)
        self.max_acceleration = float(max_acceleration)

    @staticmethod
    def quat_to_rotmat(q: List[float]) -> List[List[float]]:
        """Quaternion (w, x, y, z) to 3x3 SO(3) Rotation Matrix."""
        w, x, y, z = q[0], q[1], q[2], q[3]
        r00 = 1.0 - 2.0 * (y**2 + z**2)
        r01 = 2.0 * (x * y - z * w)
        r02 = 2.0 * (x * z + y * w)
        r10 = 2.0 * (x * y + z * w)
        r11 = 1.0 - 2.0 * (x**2 + z**2)
        r12 = 2.0 * (y * z - x * w)
        r20 = 2.0 * (x * z - y * w)
        r21 = 2.0 * (y * z + x * w)
        r22 = 1.0 - 2.0 * (x**2 + y**2)
        return [[r00, r01, r02], [r10, r11, r12], [r20, r21, r22]]

    @staticmethod
    def so3_log_map(R: List[List[float]], eps: float = 1e-7) -> List[float]:
        """Matrix Logarithm log: SO(3) -> so(3), returning rotation vector omega."""
        tr = R[0][0] + R[1][1] + R[2][2]
        costheta = max(-1.0 + eps, min(1.0 - eps, (tr - 1.0) / 2.0))
        theta = math.acos(costheta)

        if abs(theta) < 1e-4:
            scale = 0.5 + (theta**2) / 12.0
        else:
            scale = theta / (2.0 * math.sin(theta) + eps)

        omega_x = (R[2][1] - R[1][2]) * scale
        omega_y = (R[0][2] - R[2][0]) * scale
        omega_z = (R[1][0] - R[0][1]) * scale
        return [omega_x, omega_y, omega_z]

    def enforce_geodesic_continuity(
        self,
        positions: List[List[float]],
        quats: List[List[float]]
    ) -> List[float]:
        """
        Computes geodesic damping factors for T frames.
        Returns damping factor per frame [T].
        """
        T = len(positions)
        damping_factors = [1.0] * T

        if T < 2:
            return damping_factors

        rotmats = [self.quat_to_rotmat(q) for q in quats]

        for t in range(T - 1):
            R1 = rotmats[t]
            R2 = rotmats[t + 1]
            # R_rel = R1^T @ R2
            R_rel = [
                [sum(R1[k][i] * R2[k][j] for k in range(3)) for j in range(3)]
                for i in range(3)
            ]
            omega = self.so3_log_map(R_rel)
            angular_speed = math.sqrt(sum(w**2 for w in omega))

            if angular_speed > self.max_angular_velocity:
                excess = angular_speed / self.max_angular_velocity
                damping_factors[t + 1] = min(damping_factors[t + 1], round(1.0 / excess, 4))

        return damping_factors


if HAS_TORCH:
    class LieAlgebraSE3Guard(nn.Module):
        """
        PyTorch Tensor Implementation of LieAlgebraSE3Guard.
        """
        def __init__(self, max_angular_velocity: float = 0.35, max_acceleration: float = 0.5):
            super().__init__()
            self.max_angular_velocity = max_angular_velocity
            self.max_acceleration = max_acceleration
            self.core = LieAlgebraSE3GuardCore(max_angular_velocity, max_acceleration)

        @staticmethod
        def quat_to_rotmat(q: torch.Tensor) -> torch.Tensor:
            w, x, y, z = q.unbind(-1)
            r00 = 1 - 2 * (y**2 + z**2)
            r01 = 2 * (x * y - z * w)
            r02 = 2 * (x * z + y * w)
            r10 = 2 * (x * y + z * w)
            r11 = 1 - 2 * (x**2 + z**2)
            r12 = 2 * (y * z - x * w)
            r20 = 2 * (x * z - y * w)
            r21 = 2 * (y * z + x * w)
            r22 = 1 - 2 * (x**2 + y**2)
            return torch.stack([r00, r01, r02, r10, r11, r12, r20, r21, r22], dim=-1).view(*q.shape[:-1], 3, 3)

        @staticmethod
        def so3_log_map(R: torch.Tensor, eps: float = 1e-7) -> torch.Tensor:
            tr = R[..., 0, 0] + R[..., 1, 1] + R[..., 2, 2]
            costheta = ((tr - 1.0) / 2.0).clamp(-1.0 + eps, 1.0 - eps)
            theta = torch.acos(costheta)

            sin_theta = torch.sin(theta)
            scale = torch.where(
                theta.abs() < 1e-4,
                0.5 + (theta**2) / 12.0,
                theta / (2.0 * sin_theta + eps)
            )

            omega_x = (R[..., 2, 1] - R[..., 1, 2]) * scale
            omega_y = (R[..., 0, 2] - R[..., 2, 0]) * scale
            omega_z = (R[..., 1, 0] - R[..., 0, 1]) * scale
            return torch.stack([omega_x, omega_y, omega_z], dim=-1)

        def enforce_geodesic_continuity(self, positions: torch.Tensor, quats: torch.Tensor) -> torch.Tensor:
            T = positions.shape[0]
            device = positions.device

            rotmats = self.quat_to_rotmat(quats)
            R_curr = rotmats[:-1]
            R_next = rotmats[1:]
            R_rel = torch.matmul(R_curr.transpose(-1, -2), R_next)

            omega = self.so3_log_map(R_rel)
            angular_speed = torch.norm(omega, dim=-1)

            damping_factors = torch.ones(T, device=device, dtype=torch.float32)
            for t in range(T - 1):
                if angular_speed[t] > self.max_angular_velocity:
                    excess = angular_speed[t] / self.max_angular_velocity
                    damping_factors[t + 1] = min(damping_factors[t + 1], 1.0 / excess)

            return damping_factors.view(T, 1, 1, 1)

        def regularize_latent_flow(self, latent: torch.Tensor, damping_factors: torch.Tensor) -> torch.Tensor:
            weights = damping_factors.permute(1, 2, 0, 3).unsqueeze(0).to(latent.device)
            return latent * weights
else:
    class LieAlgebraSE3Guard:
        def __init__(self, *args, **kwargs):
            self.core = LieAlgebraSE3GuardCore(*args, **kwargs)

        def enforce_geodesic_continuity(self, positions: List[List[float]], quats: List[List[float]]) -> List[float]:
            return self.core.enforce_geodesic_continuity(positions, quats)
