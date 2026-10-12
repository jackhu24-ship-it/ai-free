"""
GaussianPartitionBiasEngine: Cross-Attention Spatial Bias Engine
Path: src/engine/kernels/gaussian_partition_kernel.py
Spec: In Cross-Attention, imposes Gaussian decay spatial bias matrix B_grid to prevent color bleed
Zero-Dependency Fallback + PyTorch Native Dual Engine
"""

import math
from typing import Any, List, Optional, Tuple

try:
    import torch
    import torch.nn as nn
    HAS_TORCH = True
except ImportError:
    torch = None
    nn = None
    HAS_TORCH = False


class GaussianPartitionBiasEngineCore:
    """
    Lightweight, Pure-Python implementation of Gaussian Partition Bias.
    Computes - (dist_sq / (2 * sigma^2)) for 3D coordinates.
    """
    def __init__(self, sigma: float = 1.0, penalty: float = 1e4):
        self.sigma = float(sigma)
        self.penalty = float(penalty)

    def compute_bias(
        self,
        coords: List[List[float]],   # [N, 3]
        centers: List[List[float]]   # [K, 3]
    ) -> List[List[float]]:         # [N, K]
        two_sigma_sq = 2.0 * (self.sigma ** 2)
        bias_matrix: List[List[float]] = []

        for p in coords:
            row: List[float] = []
            for c in centers:
                dist_sq = sum((p[i] - c[i]) ** 2 for i in range(3))
                bias = -(dist_sq / two_sigma_sq)
                row.append(bias)
            bias_matrix.append(row)

        return bias_matrix


if HAS_TORCH:
    class GaussianPartitionBiasEngine(nn.Module):
        """
        PyTorch accelerated Gaussian decay bias kernel for Cross-Attention.
        """
        def __init__(self, sigma: float = 1.0, penalty: float = 1e4, device: str = "cpu"):
            super().__init__()
            self.sigma = sigma
            self.penalty = penalty
            self.device = device

        def _phase1_ingress(self, coords: torch.Tensor, centers: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
            assert coords.ndim == 3 and coords.shape[-1] == 3, "coords must be [B, N, 3]"
            assert centers.ndim == 3 and centers.shape[-1] == 3, "centers must be [B, K, 3]"
            return coords.contiguous(), centers.contiguous()

        def _phase2_staging(self, B: int, N: int, K: int) -> torch.Tensor:
            return torch.zeros((B, N, K), dtype=torch.float32, device=self.device)

        def _phase3_compute(self, coords: torch.Tensor, centers: torch.Tensor, out_buffer: torch.Tensor) -> torch.Tensor:
            dist_sq = torch.cdist(coords, centers, p=2) ** 2
            bias = -(dist_sq / (2.0 * (self.sigma ** 2)))
            out_buffer.copy_(bias)
            return out_buffer

        def _phase4_governance(self, bias: torch.Tensor) -> torch.Tensor:
            assert not torch.isnan(bias).any(), "Gaussian bias overflow/NaN detected"
            return bias

        def forward(self, coords: torch.Tensor, centers: torch.Tensor) -> torch.Tensor:
            coords, centers = self._phase1_ingress(coords, centers)
            out_buf = self._phase2_staging(coords.shape[0], coords.shape[1], centers.shape[1])
            bias = self._phase3_compute(coords, centers, out_buf)
            return self._phase4_governance(bias)
else:
    class GaussianPartitionBiasEngine:
        def __init__(self, *args, **kwargs):
            self.core = GaussianPartitionBiasEngineCore(*args, **kwargs)

        def compute(self, coords: List[List[float]], centers: List[List[float]]) -> List[List[float]]:
            return self.core.compute_bias(coords, centers)
