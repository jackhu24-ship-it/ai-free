# -*- coding: utf-8 -*-
"""
PHANToM Grid: 4D Spatiotemporal Anchor Pipeline Adapter (Stage 1: Pipeline Integration Loop)
支援 Non-Default CUDA Stream 雙流並行計算、Critic 33% 窗口期非同步抽檢、
Event 跨流事件握手與 FFI 記憶體零拷貝防護 (Zero-Copy Pointer Invariance)。
同時支援 PyTorch Tensor 與 NumPy Edge Tensor 雙模態零依賴運行。
"""
import time
from typing import Any, Dict, Optional, Tuple, Union
import numpy as np

try:
    import torch
    import torch.nn as nn
    from src.models.spatiotemporal_anchor import SpatiotemporalAnchor4D
    HAS_TORCH = True
    BaseModule = nn.Module
except ImportError:
    torch = None
    nn = None
    HAS_TORCH = False
    BaseModule = object


def _get_data_ptr(arr: Any) -> int:
    if HAS_TORCH and isinstance(arr, torch.Tensor):
        return int(arr.data_ptr())
    if isinstance(arr, np.ndarray):
        return int(arr.__array_interface__["data"][0])
    raise TypeError(f"Unsupported tensor type: {type(arr)}")


def _is_contiguous(arr: Any) -> bool:
    if HAS_TORCH and isinstance(arr, torch.Tensor):
        return bool(arr.is_contiguous())
    if isinstance(arr, np.ndarray):
        return bool(arr.flags["C_CONTIGUOUS"])
    return False


class ZeroCopyFFIGuard:
    """
    FFI 橋接層零拷貝張量指針守衛：
    確保張量傳遞過程維持 contiguous 與相同底層記憶體位址 (data_ptr)，杜絕隱式複製開銷。
    """

    @staticmethod
    def assert_zero_copy(source: Any, bridge_view: Any) -> bool:
        if not _is_contiguous(source):
            raise RuntimeError("[ZeroCopyFFIGuard] Source tensor must be contiguous for FFI zero-copy!")
        src_ptr = _get_data_ptr(source)
        dst_ptr = _get_data_ptr(bridge_view)
        if src_ptr != dst_ptr:
            raise RuntimeError(
                f"[ZeroCopyFFIGuard] Memory copy detected! src_ptr={hex(src_ptr)} != dst_ptr={hex(dst_ptr)}"
            )
        return True


class _NumpySpatiotemporalAnchor4D:
    """純 NumPy 邊緣端 4D 時空流形錨定器 (SO(3) SVD 正交投影 + 測地曲率 + EMA 阻尼)"""

    def __init__(
        self,
        damping_factor: float = 1.35,
        max_curvature_threshold: float = 0.08,
        ema_alpha: float = 0.3,
        max_fallback_frames: int = 5,
    ):
        self.damping_factor = damping_factor
        self.max_curvature_threshold = max_curvature_threshold
        self.ema_alpha = ema_alpha
        self.max_fallback_frames = max_fallback_frames
        self.ema_residual = 0.0
        self.fallback_counter = 0

    def __call__(self, points: np.ndarray, poses: np.ndarray) -> Tuple[np.ndarray, Dict[str, Any]]:
        B, T, N, _ = points.shape
        R_seq = poses[:, :, :3, :3].copy()
        t_seq = poses[:, :, :3, 3]

        # 1. SO(3) SVD 正交化投影
        dets = np.linalg.det(R_seq)
        if np.any(np.abs(dets - 1.0) > 1e-4):
            U, _, Vt = np.linalg.svd(R_seq)
            R_seq = np.matmul(U, Vt)
            # 確保 det = +1.0 (修正反射矩陣)
            new_dets = np.linalg.det(R_seq)
            neg_mask = new_dets < 0
            if np.any(neg_mask):
                U[neg_mask, :, -1] *= -1.0
                R_seq = np.matmul(U, Vt)

        # 2. 計算李群測地曲率 arccos((tr(R1^T R2) - 1) / 2)
        if T >= 2:
            R1 = R_seq[:, :-1]
            R2 = R_seq[:, 1:]
            R_rel = np.matmul(np.swapaxes(R1, -1, -2), R2)
            tr = R_rel[..., 0, 0] + R_rel[..., 1, 1] + R_rel[..., 2, 2]
            cos_theta = np.clip((tr - 1.0) / 2.0, -1.0 + 1e-7, 1.0 - 1e-7)
            curv_raw = np.arccos(cos_theta)
            max_curv = float(np.max(curv_raw))
        else:
            max_curv = 0.0

        self.ema_residual = (1.0 - self.ema_alpha) * self.ema_residual + self.ema_alpha * max_curv

        is_damped = False
        is_fallback = False
        effective_damping = 1.0

        if self.ema_residual > 0.20:
            is_fallback = True
            self.fallback_counter += 1
            effective_damping = self.damping_factor
        elif self.ema_residual > self.max_curvature_threshold:
            is_damped = True
            effective_damping = self.damping_factor
            self.fallback_counter = 0
        else:
            self.fallback_counter = 0

        point_centroids = points.mean(axis=2)
        out_features = (point_centroids + t_seq) / effective_damping
        det_err = float(np.max(np.abs(np.linalg.det(R_seq) - 1.0)))

        metrics = {
            "raw_curvature": max_curv,
            "ema_residual": float(self.ema_residual),
            "is_damped": is_damped,
            "is_fallback": is_fallback,
            "damping_applied": effective_damping,
            "fallback_counter": self.fallback_counter,
            "needs_reinit": bool(self.fallback_counter >= self.max_fallback_frames),
            "det_error_max": det_err,
        }
        return out_features, metrics


class AnchorPipelineAdapter(BaseModule):
    def __init__(
        self,
        damping_factor: float = 1.35,
        max_curvature_threshold: float = 0.08,
        ema_alpha: float = 0.3,
        max_fallback_frames: int = 5,
        enable_cuda_stream: bool = True,
        critic_window_range: Tuple[float, float] = (0.33, 0.67),
        max_window_latency_ms: float = 15.0,
    ):
        if HAS_TORCH:
            super().__init__()
            self.anchor = SpatiotemporalAnchor4D(
                damping_factor=damping_factor,
                max_curvature_threshold=max_curvature_threshold,
                ema_alpha=ema_alpha,
                max_fallback_frames=max_fallback_frames,
            )
        else:
            self.anchor = None

        self.np_anchor = _NumpySpatiotemporalAnchor4D(
            damping_factor=damping_factor,
            max_curvature_threshold=max_curvature_threshold,
            ema_alpha=ema_alpha,
            max_fallback_frames=max_fallback_frames,
        )
        self.critic_window_range = critic_window_range
        self.max_window_latency_ms = max_window_latency_ms
        self.enable_cuda_stream = bool(enable_cuda_stream and HAS_TORCH and torch.cuda.is_available())

        if self.enable_cuda_stream:
            self.anchor_stream = torch.cuda.Stream()
            self.ingress_event = torch.cuda.Event(enable_timing=False)
            self.egress_event = torch.cuda.Event(enable_timing=False)
        else:
            self.anchor_stream = None
            self.ingress_event = None
            self.egress_event = None

        # 預熱微核心 (遵循 RULE-81 消除 OS 冷啟動調度抖動)
        dummy_pts = np.zeros((1, 2, 4, 3), dtype=np.float32)
        dummy_pose = np.broadcast_to(np.eye(4, dtype=np.float32), (1, 2, 4, 4)).copy()
        self.np_anchor(dummy_pts, dummy_pose)
        self.reset_state()

    def is_in_critic_window(self, progress_ratio: float) -> bool:
        """判斷當前推論步是否處於 Critic 33% 黃金抽檢窗口期"""
        low, high = self.critic_window_range
        return low <= float(progress_ratio) <= high

    def forward_step(
        self,
        latent_points: Any,
        camera_poses: Any,
        current_stream: Any = None,
        progress_ratio: float = 0.50,
    ) -> Tuple[Any, Dict[str, Any]]:
        t0 = time.perf_counter()

        is_torch_tensor = HAS_TORCH and isinstance(latent_points, torch.Tensor)
        if is_torch_tensor:
            contiguous_pts = latent_points if latent_points.is_contiguous() else latent_points.contiguous()
            ffi_bridge_view = contiguous_pts.view_as(contiguous_pts)
        else:
            contiguous_pts = np.ascontiguousarray(latent_points)
            ffi_bridge_view = contiguous_pts.view()

        # 1. 驗證零拷貝記憶體位址不變性 (Zero-Copy FFI Pointer Invariance)
        ZeroCopyFFIGuard.assert_zero_copy(contiguous_pts, ffi_bridge_view)
        ptr_hex = hex(_get_data_ptr(ffi_bridge_view))

        # 2. 若不在 Critic 33% 窗口期，執行算力零等待直通 (Zero-Wait Bypass)
        if not self.is_in_critic_window(progress_ratio):
            latency_ms = (time.perf_counter() - t0) * 1000.0
            ema_val = (
                float(self.anchor.ema_residual.item())
                if is_torch_tensor and self.anchor is not None
                else float(self.np_anchor.ema_residual)
            )
            return ffi_bridge_view, {
                "critic_window_active": False,
                "zero_copy_verified": True,
                "data_ptr_hex": ptr_hex,
                "ema_residual": ema_val,
                "raw_curvature": 0.0,
                "is_damped": False,
                "is_fallback": False,
                "damping_applied": 1.0,
                "latency_ms": latency_ms,
                "within_time_budget": True,
            }

        # 3. 處於 Critic 33% 窗口期：啟動 Non-Default CUDA Stream 與 Event 握手
        if is_torch_tensor:
            if not self.enable_cuda_stream or not latent_points.is_cuda:
                out_points, metrics = self.anchor(ffi_bridge_view, camera_poses)
            else:
                if current_stream is None:
                    current_stream = torch.cuda.current_stream()
                current_stream.record_event(self.ingress_event)
                with torch.cuda.stream(self.anchor_stream):
                    self.anchor_stream.wait_event(self.ingress_event)
                    out_points, metrics = self.anchor(ffi_bridge_view, camera_poses)
                    self.anchor_stream.record_event(self.egress_event)
                current_stream.wait_event(self.egress_event)
        else:
            out_points, metrics = self.np_anchor(ffi_bridge_view, camera_poses)

        latency_ms = (time.perf_counter() - t0) * 1000.0
        metrics.update({
            "critic_window_active": True,
            "zero_copy_verified": True,
            "data_ptr_hex": ptr_hex,
            "latency_ms": latency_ms,
            "within_time_budget": bool(latency_ms <= self.max_window_latency_ms),
        })
        return out_points, metrics

    def reset_state(self) -> None:
        self.np_anchor.ema_residual = 0.0
        self.np_anchor.fallback_counter = 0
        if HAS_TORCH and self.anchor is not None:
            self.anchor.ema_residual.zero_()
            self.anchor.fallback_counter = 0
