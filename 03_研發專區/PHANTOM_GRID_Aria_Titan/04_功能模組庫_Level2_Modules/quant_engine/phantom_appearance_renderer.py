# -*- coding: utf-8 -*-
"""
PHANTOM GRID :: ARIA TITAN
Module: phantom_appearance_renderer.py
Role: 幾何一致性神經外觀渲染器 (雙引擎: PyTorch + Pure-Python Fallback)
"""
import os, gc, json, time, hashlib, math
from typing import Dict, Any, Tuple

try:
    import torch
    HAS_TORCH = True
except ImportError:
    HAS_TORCH = False

class PhantomAppearanceRenderer:
    def __init__(self, damping_factor: float = 1.35, epipolar_threshold: float = 0.08):
        self.damping_factor = damping_factor
        self.epipolar_threshold = epipolar_threshold
        self.vram_hard_ceiling_gb = 50.0

    def _phase1_ingress(self, latents, extrinsics):
        if HAS_TORCH and isinstance(latents, torch.Tensor):
            if latents.ndim != 4:
                raise ValueError(f"[Ingress Violation] latents 維度需為 4 維，取得: {latents.shape}")
            if extrinsics.ndim != 3 or extrinsics.shape[1:] != (4, 4):
                raise ValueError(f"[Ingress Violation] 相機矩陣需為 (B, 4, 4)，取得: {extrinsics.shape}")
        else:
            if not isinstance(latents, list):
                raise ValueError("[Ingress Violation] 輕量模式下輸入需為 list 結構")

    def _phase2_staging(self):
        if HAS_TORCH and torch.cuda.is_available():
            vram_gb = torch.cuda.memory_allocated() / (1024 ** 3)
            if vram_gb >= self.vram_hard_ceiling_gb:
                raise MemoryError(f"[VRAMGuard 熔斷] 顯存已達 {vram_gb:.2f} GB！")

    def _phase3_compute(self, latents, extrinsics) -> Tuple[Any, float, bool]:
        if HAS_TORCH and isinstance(latents, torch.Tensor):
            rot = extrinsics[:, :3, :3].float()
            det = torch.det(rot).abs()
            epipolar_residual = (det - 1.0).abs().mean().item()
            output = latents.clone()
            is_damped = False
            if epipolar_residual > self.epipolar_threshold:
                decay = torch.exp(torch.tensor(-self.damping_factor * (epipolar_residual - self.epipolar_threshold)))
                output = output * torch.clamp(decay, 0.01, 1.0)
                is_damped = True
            return output, epipolar_residual, is_damped
        else:
            # 純 Python 輕量數學核心
            # 假定 det 偏差由 extrinsics 結構計算
            det_val = extrinsics.get("det", 1.0) if isinstance(extrinsics, dict) else 1.0
            epipolar_residual = abs(det_val - 1.0)
            is_damped = False
            multiplier = 1.0
            if epipolar_residual > self.epipolar_threshold:
                decay = math.exp(-self.damping_factor * (epipolar_residual - self.epipolar_threshold))
                multiplier = max(0.01, min(1.0, decay))
                is_damped = True
            output = [v * multiplier for v in latents]
            return output, epipolar_residual, is_damped

    def _phase4_governance(self, scratch_buffers: list, metrics: Dict[str, Any]) -> str:
        for buf in scratch_buffers:
            if HAS_TORCH and isinstance(buf, torch.Tensor):
                buf.zero_()
            elif isinstance(buf, bytearray):
                for i in range(len(buf)): buf[i] = 0
        serialized = json.dumps(metrics, sort_keys=True)
        return hashlib.sha256(serialized.encode("utf-8")).hexdigest()

    def forward(self, latents, extrinsics) -> Tuple[Any, str]:
        self._phase1_ingress(latents, extrinsics)
        self._phase2_staging()
        rendered_features, residual, damped = self._phase3_compute(latents, extrinsics)
        audit_hash = self._phase4_governance([], {
            "timestamp": time.time(),
            "epipolar_residual": residual,
            "damping_applied": damped
        })
        return rendered_features, audit_hash
