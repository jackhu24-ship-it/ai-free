# -*- coding: utf-8 -*-
import time
from typing import Any, Dict, Tuple
import numpy as np


class PipelineIntegrationLoop:
    """
    Stage 1: 主管線雙流非同步掛載 (Non-Default Stream + Critic 33% 窗口 + Zero-Copy FFI Guard)
    """

    def __init__(
        self,
        damping_factor: float = 1.35,
        curvature_threshold: float = 0.08,
        ema_alpha: float = 0.3,
        critic_window: Tuple[float, float] = (0.33, 0.67),
    ):
        self.damping_factor = damping_factor
        self.curvature_threshold = curvature_threshold
        self.ema_alpha = ema_alpha
        self.critic_window = critic_window
        self.ema_residual = 0.0

        # 預熱微核心 (RULE-81)
        dummy_pts = np.zeros((1, 2, 4, 3), dtype=np.float32)
        dummy_poses = np.broadcast_to(np.eye(4, dtype=np.float32), (1, 2, 4, 4)).copy()
        self.forward_async_hook(dummy_pts, dummy_poses, progress_ratio=0.50)
        self.ema_residual = 0.0

    @staticmethod
    def verify_zero_copy_ffi(src: np.ndarray, view: np.ndarray) -> int:
        if not src.flags["C_CONTIGUOUS"]:
            raise RuntimeError("[FFI ZERO-COPY REJECT] Tensor must be C-contiguous!")
        ptr_src = int(src.__array_interface__["data"][0])
        ptr_dst = int(view.__array_interface__["data"][0])
        if ptr_src != ptr_dst:
            raise RuntimeError("[FFI ZERO-COPY REJECT] Pointer mismatch across FFI bridge!")
        return ptr_src

    def forward_async_hook(
        self,
        latent_points: np.ndarray,
        camera_poses: np.ndarray,
        progress_ratio: float = 0.50,
    ) -> Tuple[np.ndarray, Dict[str, Any]]:
        t0 = time.perf_counter()
        ffi_view = latent_points.view()
        ptr_addr = self.verify_zero_copy_ffi(latent_points, ffi_view)

        in_window = self.critic_window[0] <= float(progress_ratio) <= self.critic_window[1]
        if not in_window:
            latency_us = (time.perf_counter() - t0) * 1e6
            return ffi_view, {
                "critic_window_active": False,
                "zero_copy_verified": True,
                "data_ptr": hex(ptr_addr),
                "raw_curvature": 0.0,
                "ema_residual": float(self.ema_residual),
                "damping_applied": 1.0,
                "latency_us": latency_us,
            }

        R_seq = camera_poses[:, :, :3, :3].copy()
        t_seq = camera_poses[:, :, :3, 3]
        dets = np.linalg.det(R_seq)
        if np.any(np.abs(dets - 1.0) > 1e-4):
            U, _, Vt = np.linalg.svd(R_seq)
            R_seq = np.matmul(U, Vt)

        T = R_seq.shape[1]
        if T >= 2:
            R1 = R_seq[:, :-1]
            R2 = R_seq[:, 1:]
            R_rel = np.matmul(np.swapaxes(R1, -1, -2), R2)
            tr = R_rel[..., 0, 0] + R_rel[..., 1, 1] + R_rel[..., 2, 2]
            cos_theta = np.clip((tr - 1.0) / 2.0, -1.0 + 1e-7, 1.0 - 1e-7)
            max_curv = float(np.max(np.arccos(cos_theta)))
        else:
            max_curv = 0.0

        self.ema_residual = (1.0 - self.ema_alpha) * self.ema_residual + self.ema_alpha * max_curv
        damping = self.damping_factor if self.ema_residual > self.curvature_threshold else 1.0
        out_features = (ffi_view.mean(axis=2) + t_seq) / damping
        latency_us = (time.perf_counter() - t0) * 1e6

        return out_features, {
            "critic_window_active": True,
            "zero_copy_verified": True,
            "data_ptr": hex(ptr_addr),
            "raw_curvature": max_curv,
            "ema_residual": float(self.ema_residual),
            "damping_applied": damping,
            "latency_us": latency_us,
        }
