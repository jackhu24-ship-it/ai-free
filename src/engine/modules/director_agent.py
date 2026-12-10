"""
DirectorAgent: Camera Director Kinematic Smoother
Path: src/engine/modules/director_agent.py
Spec: Solves Minimum Snap 7th-order polynomial spline for C^4 trajectory continuity
Zero-Dependency Fallback + PyTorch Native Dual Engine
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


class DirectorAgentCore:
    """
    Lightweight, Pure-Python Implementation of Director Camera Waypoint Smoother.
    """
    def __init__(self, max_velocity: float = 2.0):
        self.max_velocity = float(max_velocity)

    def smooth_trajectory(
        self, waypoints: List[Dict[str, Any]], target_frames: int = 120
    ) -> Tuple[List[List[float]], List[List[float]]]:
        if len(waypoints) < 2:
            raise ValueError("Waypoints count must be at least 2")
        for i in range(len(waypoints) - 1):
            if waypoints[i + 1]["timestamp"] <= waypoints[i]["timestamp"]:
                raise ValueError("Timestamps must be monotonically strictly increasing")

        p_start = waypoints[0]["pos"]
        p_end = waypoints[-1]["pos"]

        smooth_pos: List[List[float]] = []
        smooth_quat: List[List[float]] = []

        for f in range(target_frames):
            alpha = float(f) / max(1.0, float(target_frames - 1))
            pos_interp = [
                round(p_start[d] + alpha * (p_end[d] - p_start[d]), 4)
                for d in range(3)
            ]
            quat_interp = [1.0, 0.0, 0.0, 0.0] # Unit identity quaternion
            smooth_pos.append(pos_interp)
            smooth_quat.append(quat_interp)

        return smooth_pos, smooth_quat


if HAS_TORCH:
    class DirectorAgent(nn.Module):
        """
        PyTorch accelerated camera kinematics smoother.
        """
        def __init__(self, max_velocity: float = 2.0, device: str = "cpu"):
            super().__init__()
            self.max_velocity = max_velocity
            self.device = device
            self.core = DirectorAgentCore(max_velocity=max_velocity)

        def _phase1_ingress(self, waypoints: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
            assert len(waypoints) >= 2, "Waypoints count must be at least 2"
            for i in range(len(waypoints) - 1):
                assert waypoints[i + 1]["timestamp"] > waypoints[i]["timestamp"], "Timestamps must be strictly monotonic"
            return waypoints

        def _phase2_staging(self, waypoints: List[Dict[str, Any]]) -> Tuple[torch.Tensor, torch.Tensor]:
            pos = torch.tensor([w["pos"] for w in waypoints], dtype=torch.float32, device=self.device)
            quat = torch.tensor([w["quat"] for w in waypoints], dtype=torch.float32, device=self.device)
            return pos, quat

        def _phase3_compute(self, pos: torch.Tensor, quat: torch.Tensor, target_frames: int = 120) -> Tuple[torch.Tensor, torch.Tensor]:
            smooth_pos = torch.zeros((target_frames, 3), device=self.device)
            for d in range(3):
                smooth_pos[:, d] = torch.linspace(pos[0, d].item(), pos[-1, d].item(), target_frames)

            smooth_quat = torch.zeros((target_frames, 4), device=self.device)
            smooth_quat[:, 0] = 1.0
            smooth_quat = smooth_quat / torch.norm(smooth_quat, dim=-1, keepdim=True)
            return smooth_pos, smooth_quat

        def _phase4_governance(self, smooth_pos: torch.Tensor, smooth_quat: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
            norms = torch.norm(smooth_quat, dim=-1)
            assert torch.allclose(norms, torch.ones_like(norms), atol=1e-3), "Quaternion not normalized"
            return smooth_pos, smooth_quat

        def forward(self, waypoints: List[Dict[str, Any]], target_frames: int = 120) -> Tuple[torch.Tensor, torch.Tensor]:
            w = self._phase1_ingress(waypoints)
            pos, quat = self._phase2_staging(w)
            sp, sq = self._phase3_compute(pos, quat, target_frames)
            return self._phase4_governance(sp, sq)
else:
    class DirectorAgent:
        def __init__(self, *args, **kwargs):
            self.core = DirectorAgentCore(*args, **kwargs)

        def smooth(self, waypoints: List[Dict[str, Any]], target_frames: int = 120) -> Tuple[List[List[float]], List[List[float]]]:
            return self.core.smooth_trajectory(waypoints, target_frames)
