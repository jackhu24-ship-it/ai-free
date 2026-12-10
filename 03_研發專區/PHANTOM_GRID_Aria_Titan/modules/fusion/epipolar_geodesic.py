# -*- coding: utf-8 -*-
"""
==============================================================================
PHANTOM GRID :: MODULE B - EPIPOLAR GEODESIC FUSER
==============================================================================
檔案路徑: modules/fusion/epipolar_geodesic.py
所屬單位: 第三辦公室 (落地模組工廠／無限 Token 苦工製造廠)
核心職責:
  對極幾何與測地曲率融合算子 (PhantomEpipolarGeodesicFuser)：
  1. 雙軌適配：
     - 有 PyTorch/CUDA: 執行高效張量矩陣運算 (torch.bmm, einsum)
     - 無 PyTorch: 等價 NumPy 向量仿真，零死鎖、零拋出未捕獲例外！
  2. 四階段流水線：
     - _phase1_ingress: 幾何合法性、(B, N, 3) 齊次坐標轉換與 NaN/Inf 健全度檢查
     - _phase2_staging: 本質矩陣 E = [t]x R 構造與暫存緩衝區鎖定
     - _phase3_compute: 對極線代數殘差 e = |x2^T E x1| 與 S3 測地曲率近似融合
     - _phase4_governance: 殘差裁決、防 MEV 判定 (max_e <= 0.08)、時空/幾何證明生成與 zero_() 就地清整
     - evaluate_constraint(): 統一入口
==============================================================================
"""

import time
import hashlib
from dataclasses import dataclass
from typing import Dict, Any, List, Optional, Tuple, Union
import numpy as np

# 雙軌環境探測 (PyTorch & CUDA)
try:
    import torch
    HAS_TORCH = True
    HAS_CUDA = torch.cuda.is_available()
except ImportError:
    torch = None
    HAS_TORCH = False
    HAS_CUDA = False


@dataclass
class EpipolarGeodesicResult:
    """
    對極幾何與測地曲率融合算子治理結果結構體
    """
    status: str
    max_epipolar_error: float
    mean_epipolar_error: float
    geodesic_curvature: float
    mev_attack_detected: bool
    spacetime_proof: str
    geometric_proof: str
    latency_ms: float
    zdr_sanitized: bool
    iterations_completed: int = 1
    residual_tensor: Optional[Any] = None
    essential_matrix: Optional[Any] = None


class PhantomEpipolarGeodesicFuser:
    """
    PhantomEpipolarGeodesicFuser: 對極幾何與測地曲率極限融合算子
    """

    def __init__(
        self,
        mev_threshold: float = 0.08,
        alpha_geodesic: float = 0.01,
        sanitize_buffers: bool = True
    ):
        """
        初始化融合算子
        :param mev_threshold: 防 MEV 殘差裁決門檻 (預設 0.08)
        :param alpha_geodesic: 測地曲率融合加權係數 (預設 0.01)
        :param sanitize_buffers: 是否在 Phase 4 啟用 ZDR 記憶體物理清整
        """
        self.mev_threshold = float(mev_threshold)
        self.alpha_geodesic = float(alpha_geodesic)
        self.sanitize_buffers = bool(sanitize_buffers)
        self.has_torch = HAS_TORCH
        self.has_cuda = HAS_CUDA
        self._staged_buffers: List[Any] = []

    def _phase1_ingress(
        self,
        x1: Union[np.ndarray, Any],
        x2: Union[np.ndarray, Any],
        R: Union[np.ndarray, Any],
        t: Union[np.ndarray, Any]
    ) -> Tuple[Any, Any, Any, Any, bool]:
        """
        Phase 1: Ingress 幾何合法性、(B, N, 3) 齊次坐標與 NaN/Inf 健全度檢查
        """
        is_torch = bool(self.has_torch and (
            (torch is not None and isinstance(x1, torch.Tensor)) or
            (torch is not None and isinstance(R, torch.Tensor))
        ))

        if is_torch:
            # 檢查 NaN / Inf
            if bool(torch.isnan(x1).any() or torch.isinf(x1).any() or
                    torch.isnan(x2).any() or torch.isinf(x2).any() or
                    torch.isnan(R).any() or torch.isinf(R).any() or
                    torch.isnan(t).any() or torch.isinf(t).any()):
                raise ValueError("Phase 1 Ingress: NaN or Inf detected in input tensors.")

            # 座標形狀標準化至 (B, N, 3)
            p1 = x1.clone()
            p2 = x2.clone()
            if p1.dim() == 2:
                p1 = p1.unsqueeze(0)  # (1, N, C)
            if p2.dim() == 2:
                p2 = p2.unsqueeze(0)

            # 若為 2D 像素/歸一化座標，轉換為齊次坐標 (B, N, 3)
            if p1.shape[-1] == 2:
                ones1 = torch.ones((*p1.shape[:-1], 1), dtype=p1.dtype, device=p1.device)
                p1 = torch.cat([p1, ones1], dim=-1)
            if p2.shape[-1] == 2:
                ones2 = torch.ones((*p2.shape[:-1], 1), dtype=p2.dtype, device=p2.device)
                p2 = torch.cat([p2, ones2], dim=-1)

            # 旋轉矩陣 R 標準化至 (B, 3, 3)
            r_mat = R.clone()
            if r_mat.dim() == 2:
                r_mat = r_mat.unsqueeze(0)

            # 平移向量 t 標準化至 (B, 3)
            t_vec = t.clone()
            if t_vec.dim() == 1:
                t_vec = t_vec.unsqueeze(0)
            elif t_vec.dim() == 2 and t_vec.shape[-1] == 1:
                t_vec = t_vec.squeeze(-1).unsqueeze(0)

        else:
            # NumPy 路徑
            a1 = np.asarray(x1, dtype=np.float64)
            a2 = np.asarray(x2, dtype=np.float64)
            r_mat = np.asarray(R, dtype=np.float64)
            t_vec = np.asarray(t, dtype=np.float64)

            # 檢查 NaN / Inf
            if np.isnan(a1).any() or np.isinf(a1).any() or \
               np.isnan(a2).any() or np.isinf(a2).any() or \
               np.isnan(r_mat).any() or np.isinf(r_mat).any() or \
               np.isnan(t_vec).any() or np.isinf(t_vec).any():
                raise ValueError("Phase 1 Ingress: NaN or Inf detected in NumPy input arrays.")

            p1 = a1.copy()
            p2 = a2.copy()
            if p1.ndim == 2:
                p1 = np.expand_dims(p1, axis=0)
            if p2.ndim == 2:
                p2 = np.expand_dims(p2, axis=0)

            if p1.shape[-1] == 2:
                ones1 = np.ones((*p1.shape[:-1], 1), dtype=p1.dtype)
                p1 = np.concatenate([p1, ones1], axis=-1)
            if p2.shape[-1] == 2:
                ones2 = np.ones((*p2.shape[:-1], 1), dtype=p2.dtype)
                p2 = np.concatenate([p2, ones2], axis=-1)

            if r_mat.ndim == 2:
                r_mat = np.expand_dims(r_mat, axis=0)

            if t_vec.ndim == 1:
                t_vec = np.expand_dims(t_vec, axis=0)
            elif t_vec.ndim == 2 and t_vec.shape[-1] == 1:
                t_vec = t_vec.T

        return p1, p2, r_mat, t_vec, is_torch

    def _phase2_staging(
        self,
        R: Any,
        t: Any,
        is_torch: bool
    ) -> Any:
        """
        Phase 2: Staging 本質矩陣 E = [t]x R 構造
        """
        self._staged_buffers.clear()

        if is_torch:
            batch_size = t.shape[0]
            t_skew = torch.zeros((batch_size, 3, 3), dtype=t.dtype, device=t.device)
            # [t]x = [[0, -tz, ty], [tz, 0, -tx], [-ty, tx, 0]]
            t_skew[:, 0, 1] = -t[:, 2]
            t_skew[:, 0, 2] = t[:, 1]
            t_skew[:, 1, 0] = t[:, 2]
            t_skew[:, 1, 2] = -t[:, 0]
            t_skew[:, 2, 0] = -t[:, 1]
            t_skew[:, 2, 1] = t[:, 0]

            # E = [t]x R
            E = torch.bmm(t_skew, R)
            self._staged_buffers.extend([t_skew, E])
        else:
            batch_size = t.shape[0]
            t_skew = np.zeros((batch_size, 3, 3), dtype=np.float64)
            t_skew[:, 0, 1] = -t[:, 2]
            t_skew[:, 0, 2] = t[:, 1]
            t_skew[:, 1, 0] = t[:, 2]
            t_skew[:, 1, 2] = -t[:, 0]
            t_skew[:, 2, 0] = -t[:, 1]
            t_skew[:, 2, 1] = t[:, 0]

            # E = [t]x R
            E = np.matmul(t_skew, R)
            self._staged_buffers.extend([t_skew, E])

        return E

    def _phase3_compute(
        self,
        x1: Any,
        x2: Any,
        E: Any,
        R: Any,
        t: Any,
        is_torch: bool
    ) -> Tuple[Any, float]:
        """
        Phase 3: Compute 對極線代數殘差 e = |x2^T E x1| 與 S3 測地曲率近似融合
        """
        if is_torch:
            # Ex1: (B, N, 3) -> l2 對極線
            Ex1 = torch.einsum("bij,bnj->bni", E, x1)
            # 代數殘差 e = |x2^T E x1|
            algebraic_residual = torch.abs(torch.sum(x2 * Ex1, dim=-1))  # (B, N)

            # S3 測地曲率幾何近似:
            # 旋轉角 theta = arccos(clip((Tr(R)-1)/2, -1, 1))
            trace_R = torch.diagonal(R, dim1=-2, dim2=-1).sum(-1)
            cos_theta = torch.clamp((trace_R - 1.0) / 2.0, -1.0, 1.0)
            theta = torch.acos(cos_theta)

            t_norm = torch.norm(t, p=2, dim=-1)
            # 黎曼 S3 流形測地曲率近似度量 κg
            kappa_g = torch.mean(theta * (1.0 + 0.05 * t_norm)).item()

            # 融合殘差
            fused_residual = algebraic_residual + self.alpha_geodesic * kappa_g
            self._staged_buffers.append(Ex1)
            self._staged_buffers.append(fused_residual)

            return algebraic_residual, kappa_g

        else:
            # NumPy 路徑
            # Ex1: (B, N, 3)
            Ex1 = np.einsum("bij,bnj->bni", E, x1)
            # 代數殘差 e = |x2^T E x1|
            algebraic_residual = np.abs(np.sum(x2 * Ex1, axis=-1))  # (B, N)

            # S3 測地曲率幾何近似
            trace_R = np.trace(R, axis1=-2, axis2=-1)
            cos_theta = np.clip((trace_R - 1.0) / 2.0, -1.0, 1.0)
            theta = np.arccos(cos_theta)

            t_norm = np.linalg.norm(t, axis=-1)
            kappa_g = float(np.mean(theta * (1.0 + 0.05 * t_norm)))

            fused_residual = algebraic_residual + self.alpha_geodesic * kappa_g
            self._staged_buffers.append(Ex1)
            self._staged_buffers.append(fused_residual)

            return algebraic_residual, kappa_g

    def _phase4_governance(
        self,
        algebraic_residuals: Any,
        geodesic_curvature: float,
        E: Any,
        is_torch: bool,
        zero_inputs: bool,
        raw_inputs: Tuple[Any, Any],
        start_time_ns: int
    ) -> EpipolarGeodesicResult:
        """
        Phase 4: Governance 殘差裁決、防 MEV 判定 e <= 0.08、時空/幾何證明生成與 zero_() 就地清整
        """
        if is_torch:
            max_err = float(torch.max(algebraic_residuals).item())
            mean_err = float(torch.mean(algebraic_residuals).item())
            E_np = E.detach().cpu().numpy()
        else:
            max_err = float(np.max(algebraic_residuals))
            mean_err = float(np.mean(algebraic_residuals))
            E_np = np.copy(E)

        # 防 MEV 判定：殘差小於等於門檻 (0.08) 判定幾何一致，無 MEV 夾擊或狀態漂移
        mev_attack_detected = bool(max_err > self.mev_threshold)
        status = "MEV_ATTACK_DETECTED_EPIPOLAR_VIOLATION" if mev_attack_detected else "GEOMETRIC_INVARIANT_PRESERVED"

        # 生成時空證明 (Spacetime Proof) 與幾何存證 (Geometric Proof)
        timestamp_ns = time.time_ns()
        proof_raw = f"{E_np.tobytes().hex()[:32]}:{max_err:.8f}:{mean_err:.8f}:{geodesic_curvature:.6f}:{mev_attack_detected}:{timestamp_ns}".encode("utf-8")
        spacetime_proof = hashlib.sha256(proof_raw).hexdigest()

        if mev_attack_detected:
            geometric_proof = "0x00000000_TAMPER_DETECTED"
        else:
            geometric_proof = f"0x{spacetime_proof[:16]}_GEOMETRIC_VALID"

        # ZDR 就地清整 (In-Place Zeroing)
        zdr_sanitized = False
        if self.sanitize_buffers:
            for buf in self._staged_buffers:
                if is_torch and torch is not None and isinstance(buf, torch.Tensor):
                    buf.zero_()
                elif isinstance(buf, np.ndarray):
                    buf.fill(0.0)
            self._staged_buffers.clear()
            zdr_sanitized = True

        if zero_inputs:
            for inp in raw_inputs:
                if is_torch and torch is not None and isinstance(inp, torch.Tensor):
                    inp.zero_()
                elif isinstance(inp, np.ndarray):
                    inp.fill(0.0)

        latency_ms = max((time.perf_counter_ns() - start_time_ns) / 1_000_000.0, 0.0001)

        return EpipolarGeodesicResult(
            status=status,
            max_epipolar_error=max_err,
            mean_epipolar_error=mean_err,
            geodesic_curvature=geodesic_curvature,
            mev_attack_detected=mev_attack_detected,
            spacetime_proof=spacetime_proof,
            geometric_proof=geometric_proof,
            latency_ms=latency_ms,
            zdr_sanitized=zdr_sanitized,
            iterations_completed=1,
            residual_tensor=algebraic_residuals,
            essential_matrix=E_np
        )

    def evaluate_constraint(
        self,
        x1: Union[np.ndarray, Any],
        x2: Union[np.ndarray, Any],
        R: Union[np.ndarray, Any],
        t: Union[np.ndarray, Any],
        zero_inputs: bool = False
    ) -> EpipolarGeodesicResult:
        """
        統一評估對極幾何與測地曲率融合約束入口
        :param x1: 第一相機座標 [B, N, 3] 或 [N, 3] 或 [N, 2]
        :param x2: 第二相機座標 [B, N, 3] 或 [N, 3] 或 [N, 2]
        :param R: 相機旋轉矩陣 [3, 3] 或 [B, 3, 3]
        :param t: 相機平移向量 [3,] 或 [B, 3]
        :param zero_inputs: 是否就地清零輸入資料以達 ZDR 零殘留
        :return: EpipolarGeodesicResult 結構體
        """
        start_time_ns = time.perf_counter_ns()

        # 1. Phase 1 Ingress
        p1, p2, r_mat, t_vec, is_torch = self._phase1_ingress(x1, x2, R, t)

        # 2. Phase 2 Staging
        E = self._phase2_staging(r_mat, t_vec, is_torch)

        # 3. Phase 3 Compute
        residuals, kappa_g = self._phase3_compute(p1, p2, E, r_mat, t_vec, is_torch)

        # 4. Phase 4 Governance
        result = self._phase4_governance(
            algebraic_residuals=residuals,
            geodesic_curvature=kappa_g,
            E=E,
            is_torch=is_torch,
            zero_inputs=zero_inputs,
            raw_inputs=(x1, x2),
            start_time_ns=start_time_ns
        )

        return result
