"""
PHANToM Grid: 4D Spatiotemporal Manifold Anchor (Industrial Lightweight & Pure Python Fallback)
Incorporating:
1. SO(3) Manifold Orthogonal Projection (SVD Polar Decomposition / Gram-Schmidt)
2. Lie Group Geodesic Curvature Metric (Tr(R1^T * R2) angular distance)
3. EMA Damping Smoothing Filter (Anti-Oscillation in [0.08, 0.20])
4. Continuous Fallback Frame Counter (>= max_fallback_frames triggers re-initialization flag)
5. Pure Python / NumPy + Optional PyTorch Dual-Engine Implementation
"""

import math
from typing import Any, Dict, List, Optional, Tuple, Union


class SpatiotemporalAnchor4DCore:
    """
    Lightweight, Framework-Agnostic Core for 4D Spatiotemporal Manifold Anchoring.
    Can run under zero external dependency (Pure Python / NumPy compatible)
    and acts as the mathematical engine.
    """

    def __init__(
        self,
        damping_factor: float = 1.35,
        max_curvature_threshold: float = 0.08,
        ema_alpha: float = 0.3,
        max_fallback_frames: int = 5,
    ) -> None:
        self.damping_factor = float(damping_factor)
        self.max_curvature_threshold = float(max_curvature_threshold)
        self.ema_alpha = float(ema_alpha)
        self.max_fallback_frames = int(max_fallback_frames)

        self.ema_residual: float = 0.0
        self.fallback_counter: int = 0

    def verify_and_project_so3_matrix(
        self, R: List[List[float]]
    ) -> Tuple[List[List[float]], float]:
        """
        Calculates determinant and projects matrix back to SO(3) if drifted.
        det(R) = R00(R11*R22 - R12*R21) - R01(R10*R22 - R12*R20) + R02(R10*R21 - R11*R20)
        """
        det = (
            R[0][0] * (R[1][1] * R[2][2] - R[1][2] * R[2][1])
            - R[0][1] * (R[1][0] * R[2][2] - R[1][2] * R[2][0])
            + R[0][2] * (R[1][0] * R[2][1] - R[1][1] * R[2][0])
        )
        drift = abs(det - 1.0)
        if drift < 1e-4:
            return R, drift

        # Gram-Schmidt Orthogonalization as SO(3) Projection
        c0 = [R[0][0], R[1][0], R[2][0]]
        c1 = [R[0][1], R[1][1], R[2][1]]

        n0 = math.sqrt(sum(x * x for x in c0)) or 1.0
        u0 = [x / n0 for x in c0]

        dot01 = sum(c1[i] * u0[i] for i in range(3))
        u1_raw = [c1[i] - dot01 * u0[i] for i in range(3)]
        n1 = math.sqrt(sum(x * x for x in u1_raw)) or 1.0
        u1 = [x / n1 for x in u1_raw]

        u2 = [
            u0[1] * u1[2] - u0[2] * u1[1],
            u0[2] * u1[0] - u0[0] * u1[2],
            u0[0] * u1[1] - u0[1] * u1[0],
        ]

        R_ortho = [
            [u0[0], u1[0], u2[0]],
            [u0[1], u1[1], u2[1]],
            [u0[2], u1[2], u2[2]],
        ]
        det_new = (
            R_ortho[0][0] * (R_ortho[1][1] * R_ortho[2][2] - R_ortho[1][2] * R_ortho[2][1])
            - R_ortho[0][1] * (R_ortho[1][0] * R_ortho[2][2] - R_ortho[1][2] * R_ortho[2][0])
            + R_ortho[0][2] * (R_ortho[1][0] * R_ortho[2][1] - R_ortho[1][1] * R_ortho[2][0])
        )
        return R_ortho, abs(det_new - 1.0)

    def compute_relative_geodesic_angle(
        self, R1: List[List[float]], R2: List[List[float]]
    ) -> float:
        """
        Tr(R_rel) where R_rel = R1^T * R2
        cos(theta) = (Tr - 1) / 2
        """
        tr = sum(R1[i][j] * R2[i][j] for i in range(3) for j in range(3))
        cos_theta = max(-1.0 + 1e-7, min(1.0 - 1e-7, (tr - 1.0) / 2.0))
        return math.acos(cos_theta)

    def process_step(
        self,
        points: List[List[float]],
        pose_R: List[List[float]],
        pose_t: List[float],
        prev_R: Optional[List[List[float]]] = None,
    ) -> Dict[str, Any]:
        """
        Processes a single frame in the spatiotemporal stream.
        """
        R_clean, det_err = self.verify_and_project_so3_matrix(pose_R)

        curv_raw = 0.0
        if prev_R is not None:
            curv_raw = self.compute_relative_geodesic_angle(prev_R, R_clean)

        self.ema_residual = (1.0 - self.ema_alpha) * self.ema_residual + self.ema_alpha * curv_raw

        is_damped = False
        is_fallback = False
        effective_damping = 1.0

        if self.ema_residual > 0.20:
            is_fallback = True
            self.fallback_counter += 1
        elif self.ema_residual > self.max_curvature_threshold:
            is_damped = True
            effective_damping = self.damping_factor
            self.fallback_counter = 0
        else:
            self.fallback_counter = 0

        needs_reinit = self.fallback_counter >= self.max_fallback_frames

        N = len(points)
        if N > 0:
            mean_p = [sum(p[i] for p in points) / N for i in range(3)]
        else:
            mean_p = [0.0, 0.0, 0.0]

        damped_coords = [(mean_p[i] + pose_t[i]) / effective_damping for i in range(3)]

        return {
            "raw_curvature": curv_raw,
            "ema_residual": self.ema_residual,
            "is_damped": is_damped,
            "is_fallback": is_fallback,
            "damping_applied": effective_damping,
            "fallback_counter": self.fallback_counter,
            "needs_reinit": needs_reinit,
            "det_error_max": det_err,
            "damped_coords": damped_coords,
            "clean_R": R_clean,
        }


# Optional PyTorch Module if torch is available
try:
    import torch
    import torch.nn as nn

    class SpatiotemporalAnchor4D(nn.Module):  # type: ignore[no-redef]
        """
        PyTorch Neural Layer implementation conforming to the PHANToM Grid Spec.
        """

        def __init__(
            self,
            damping_factor: float = 1.35,
            max_curvature_threshold: float = 0.08,
            ema_alpha: float = 0.3,
            max_fallback_frames: int = 5,
        ) -> None:
            super().__init__()
            self.damping_factor = float(damping_factor)
            self.max_curvature_threshold = float(max_curvature_threshold)
            self.ema_alpha = float(ema_alpha)
            self.max_fallback_frames = int(max_fallback_frames)

            self.spatiotemporal_proj = nn.Linear(3, 32)
            self.temporal_fusion = nn.GRU(32, 64, batch_first=True)

            self.register_buffer("ema_residual", torch.tensor(0.0))
            self.fallback_counter = 0

        def verify_and_project_so3(self, R: Any) -> Any:
            det = torch.linalg.det(R)
            drift = torch.abs(det - 1.0)
            if torch.any(drift > 1e-4):
                U, _, Vh = torch.linalg.svd(R)
                return torch.matmul(U, Vh)
            return R

        def compute_geodesic_curvature(self, R_seq: Any) -> Any:
            B, T, _, _ = R_seq.shape
            if T < 2:
                return torch.zeros((B, 1), device=R_seq.device, dtype=R_seq.dtype)
            R1 = R_seq[:, :-1]
            R2 = R_seq[:, 1:]
            R_rel = torch.matmul(R1.transpose(-1, -2), R2)
            tr = R_rel[..., 0, 0] + R_rel[..., 1, 1] + R_rel[..., 2, 2]
            cos_theta = torch.clamp((tr - 1.0) / 2.0, -1.0 + 1e-7, 1.0 - 1e-7)
            return torch.acos(cos_theta)

        def forward(self, points: Any, poses: Any) -> Tuple[Any, Dict[str, Any]]:
            B, T, N, _ = points.shape
            R_seq = poses[:, :, :3, :3]
            t_seq = poses[:, :, :3, 3]

            R_seq_clean = self.verify_and_project_so3(R_seq)
            curv_raw = self.compute_geodesic_curvature(R_seq_clean)
            max_curv = torch.max(curv_raw)

            current_res = max_curv.detach()
            # Update EMA buffer
            current_ema: Any = getattr(self, "ema_residual")
            new_ema = (1.0 - self.ema_alpha) * current_ema + self.ema_alpha * current_res
            setattr(self, "ema_residual", new_ema)

            is_damped = False
            is_fallback = False
            effective_damping = 1.0

            if float(new_ema.item()) > 0.20:
                is_fallback = True
                self.fallback_counter += 1
            elif float(new_ema.item()) > self.max_curvature_threshold:
                is_damped = True
                effective_damping = self.damping_factor
                self.fallback_counter = 0
            else:
                self.fallback_counter = 0

            needs_reinit = self.fallback_counter >= self.max_fallback_frames

            point_centroids = points.mean(dim=2)
            spatiotemporal_coords = (point_centroids + t_seq) / effective_damping
            proj = self.spatiotemporal_proj(spatiotemporal_coords)
            out_features, _ = self.temporal_fusion(proj)

            metrics = {
                "raw_curvature": max_curv.item(),
                "ema_residual": float(new_ema.item()),
                "is_damped": is_damped,
                "is_fallback": is_fallback,
                "damping_applied": effective_damping,
                "fallback_counter": self.fallback_counter,
                "needs_reinit": needs_reinit,
                "det_error_max": torch.max(
                    torch.abs(torch.linalg.det(R_seq_clean) - 1.0)
                ).item(),
            }
            return out_features, metrics

except ImportError:

    class SpatiotemporalAnchor4D:  # type: ignore[no-redef]
        """
        Lightweight Pure Python Fallback implementation.
        """

        def __init__(self, *args: Any, **kwargs: Any) -> None:
            self.core = SpatiotemporalAnchor4DCore(*args, **kwargs)
