from __future__ import annotations

import gc
import hashlib
import json
import time
import weakref
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

import torch
import torch.nn as nn


class VRAMCircuitBreakerError(MemoryError):
    """超過 50.0 GB 硬性顯存紅線時觸發的熔斷異常。"""


class InvalidDeskIngressError(ValueError):
    """語音意圖非法或桌面視覺張量含 NaN/Inf/維度錯誤時觸發。"""


@dataclass
class JarvisTelemetryReceipt:
    module_id: str
    active_mode: str
    desk_view_visible: bool
    detected_items: List[Dict[str, Any]]
    damping_engaged: bool
    damping_events: int
    peak_vram_gb: float
    zdr_verified: bool
    zdr_residual_mb: float
    audit_sha256: str
    execution_ms: float


class AdaptiveVRAMGuard:
    """硬性 50.0 GB 顯存警戒熔斷器。"""

    HARD_LIMIT_GB: float = 50.0

    def __init__(
        self,
        limit_gb: float = 50.0,
        simulated_allocated_gb: Optional[float] = None,
    ) -> None:
        if limit_gb > self.HARD_LIMIT_GB:
            raise ValueError(f"VRAM 上限 {limit_gb} GB 不得超過硬性紅線 {self.HARD_LIMIT_GB} GB")
        self.limit_gb = float(limit_gb)
        self.simulated_allocated_gb = simulated_allocated_gb

    def check_or_trip(self, stage: str, device: torch.device, projected_gb: float = 0.0) -> float:
        if self.simulated_allocated_gb is not None:
            used_gb = float(self.simulated_allocated_gb) + projected_gb
        elif device.type == "cuda" and torch.cuda.is_available():
            used_gb = (torch.cuda.memory_allocated(device) / (1024 ** 3)) + projected_gb
        else:
            used_gb = float(projected_gb)

        if used_gb >= self.limit_gb:
            if device.type == "cuda" and torch.cuda.is_available():
                torch.cuda.empty_cache()
            raise VRAMCircuitBreakerError(
                f"[VRAM_CIRCUIT_BREAKER] 階段 '{stage}' 顯存水位 {used_gb:.2f} GB "
                f"觸及硬熔斷門檻 {self.limit_gb:.2f} GB，已中止推論並觸發 ZDR 清零。"
            )
        return used_gb


class JarvisDeskVisionModeKernel(nn.Module):
    """
    PHANToM Grid Level 2 核心算子：mod_jarvis_desk_vision_mode
    - Phase 1 (Ingress): 語音意圖白名單校驗 + 桌面影像張量有限值/維度檢查
    - Phase 2 (Staging): 零動態擴容靜態影像緩衝區預分配 + 50.0 GB VRAM 守衛
    - Phase 3 (Compute): 桌面物件特徵推論 + 工作區/Stealth Mode 狀態機 + 1.35x 阻尼抑制
    - Phase 4 (Governance): 2-Pass ZDR (0xAA -> 0x00) 物理覆寫 + weakref 歸零 + SHA-256 存證
    """

    DAMPING_FACTOR: float = 1.35
    VALID_INTENTS: Dict[str, str] = {
        "check_desk": "DESK_VISION_ACTIVE",
        "stealth_mode": "STEALTH_MODE",
        "main_workspace": "MAIN_WORKSPACE",
        "hide_desk_view": "MAIN_WORKSPACE",
        "goodbye": "ZDR_PURGED",
    }
    DESK_ENTITY_LABELS: Tuple[str, ...] = (
        "vr_headset",
        "mechanical_keyboard",
        "mouse",
        "wireless_controller",
        "boom_microphone",
        "monitor",
        "smartphone",
        "desk_misc_tools",
    )

    def __init__(
        self,
        frame_shape: Tuple[int, int, int, int] = (1, 3, 480, 640),
        vram_guard: Optional[AdaptiveVRAMGuard] = None,
        device: Optional[torch.device] = None,
    ) -> None:
        super().__init__()
        self.frame_shape = frame_shape
        self.device = device or torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.vram_guard = vram_guard or AdaptiveVRAMGuard(limit_gb=50.0)
        self.stream = torch.cuda.Stream(device=self.device) if self.device.type == "cuda" else None

        # 狀態機初始狀態
        self.current_mode: str = "IDLE_STANDBY"
        self.desk_view_visible: bool = False
        self._mode_stability_score: float = 1.0
        self._switch_pulse_accumulator: float = 0.0

        # 靜態預分配緩衝區
        self._staging_frame_buf: Optional[torch.Tensor] = None
        self._staging_feature_buf: Optional[torch.Tensor] = None

    def _phase1_ingress(
        self,
        voice_intent: str,
        desk_frame: Optional[torch.Tensor],
    ) -> Tuple[str, Optional[torch.Tensor]]:
        """Phase 1: 語音意圖白名單與桌面影像張量合約校驗。"""
        intent_key = voice_intent.strip().lower()
        if intent_key not in self.VALID_INTENTS:
            raise InvalidDeskIngressError(f"[PHASE1_INGRESS] 未授權或無法辨識的語音指令: '{voice_intent}'")

        if desk_frame is None:
            if intent_key == "check_desk":
                raise InvalidDeskIngressError("[PHASE1_INGRESS] 'check_desk' 指令必須提供有效桌面影格張量")
            return intent_key, None

        if not isinstance(desk_frame, torch.Tensor):
            raise TypeError("[PHASE1_INGRESS] desk_frame 必須為 torch.Tensor")
        if tuple(desk_frame.shape) != self.frame_shape:
            raise InvalidDeskIngressError(
                f"[PHASE1_INGRESS] desk_frame 維度錯誤：預期 {self.frame_shape}，實際 {tuple(desk_frame.shape)}"
            )
        if desk_frame.dtype not in (torch.float32, torch.bfloat16):
            raise TypeError(f"[PHASE1_INGRESS] 不支援的張量型別: {desk_frame.dtype}")
        if not torch.isfinite(desk_frame).all():
            raise InvalidDeskIngressError("[PHASE1_INGRESS] desk_frame 偵測到 NaN 或 Inf 數值異常")

        clean_frame = desk_frame.to(device=self.device, dtype=torch.float32).contiguous()
        return intent_key, clean_frame

    def _phase2_staging(self, clean_frame: Optional[torch.Tensor]) -> float:
        """Phase 2: 靜態緩衝區預分配（零動態擴容）與 50.0 GB VRAM 檢查。"""
        b, c, h, w = self.frame_shape
        projected_gb = ((b * c * h * w * 4) + (len(self.DESK_ENTITY_LABELS) * 4)) / (1024 ** 3)
        peak_gb = self.vram_guard.check_or_trip("Phase2_Staging", self.device, projected_gb=projected_gb)

        if self._staging_frame_buf is None or tuple(self._staging_frame_buf.shape) != self.frame_shape:
            self._staging_frame_buf = torch.zeros(self.frame_shape, dtype=torch.float32, device=self.device)
            self._staging_feature_buf = torch.zeros(
                (1, len(self.DESK_ENTITY_LABELS)), dtype=torch.float32, device=self.device
            )

        self._staging_frame_buf.zero_()
        self._staging_feature_buf.zero_()

        if clean_frame is not None:
            self._staging_frame_buf.copy_(clean_frame)

        return peak_gb

    def _phase3_compute(
        self,
        intent_key: str,
        has_frame: bool,
        step_ratio: float = 0.5,
        rapid_switch_rate: float = 0.0,
    ) -> Tuple[List[Dict[str, Any]], bool, int]:
        """Phase 3: 桌面物件辨識推論、工作區模式切換與 1.35x 阻尼抑制。"""
        assert self._staging_frame_buf is not None
        assert self._staging_feature_buf is not None

        damping_events = 0
        damping_engaged = False
        target_mode = self.VALID_INTENTS[intent_key]

        # 33% / 66% 檢查點或高頻指令切換时啟動 1.35x 阻尼
        hit_checkpoint = abs(step_ratio - 0.33) <= 0.02 or abs(step_ratio - 0.66) <= 0.02
        self._switch_pulse_accumulator = (self._switch_pulse_accumulator * 0.5) + rapid_switch_rate

        if hit_checkpoint or self._switch_pulse_accumulator > 2.0:
            damping_engaged = True
            damping_events += 1
            self._switch_pulse_accumulator /= self.DAMPING_FACTOR
            self._mode_stability_score = min(1.0, self._mode_stability_score / self.DAMPING_FACTOR + 0.26)
        else:
            self._mode_stability_score = 1.0

        # 狀態機转换与视角控制
        self.current_mode = target_mode
        if intent_key == "check_desk":
            self.desk_view_visible = True
        elif intent_key in ("hide_desk_view", "stealth_mode", "goodbye"):
            self.desk_view_visible = False

        detected_items: List[Dict[str, Any]] = []
        if has_frame and self.desk_view_visible:
            # 依影像空间区块统计特征模拟桌面物件信心度（可无缝替换为本地 Ollama Vision 输出）
            spatial_energy = self._staging_frame_buf.mean(dim=(0, 1))  # [H, W]
            h, w = spatial_energy.shape
            grid_h, grid_w = h // 2, w // 4

            for idx, label in enumerate(self.DESK_ENTITY_LABELS):
                row = idx // 4
                col = idx % 4
                patch = spatial_energy[row * grid_h : (row + 1) * grid_h, col * grid_w : (col + 1) * grid_w]
                raw_score = float(torch.sigmoid(patch.mean() * 2.0).item())
                if damping_engaged:
                    raw_score = raw_score / self.DAMPING_FACTOR + 0.25
                self._staging_feature_buf[0, idx] = raw_score

                if raw_score >= 0.55:
                    detected_items.append(
                        {
                            "entity": label,
                            "confidence": round(raw_score, 4),
                            "region_grid": [row, col],
                        }
                    )

        return detected_items, damping_engaged, damping_events

    @staticmethod
    def _two_pass_wipe_tensor(tensor: Optional[torch.Tensor]) -> int:
        """执行 2-Pass ZDR 物理级覆寫 (0xAA -> 0x00) 并返回残留非零位元组数。"""
        if tensor is None:
            return 0
        raw_view = tensor.detach().contiguous().view(torch.uint8)
        raw_view.fill_(0xAA)  # Pass 1: 10101010
        raw_view.fill_(0x00)  # Pass 2: 00000000
        return int(torch.count_nonzero(raw_view).item())

    def _phase4_governance(
        self,
        start_time: float,
        peak_vram_gb: float,
        detected_items: List[Dict[str, Any]],
        damping_engaged: bool,
        damping_events: int,
        force_purge: bool = False,
    ) -> JarvisTelemetryReceipt:
        """Phase 4: Stream 同步、2-Pass ZDR 物理清零、弱引用驗證与 SHA-256 存证。"""
        if self.stream is not None:
            torch.cuda.current_stream(self.device).wait_stream(self.stream)

        frame_ref = weakref.ref(self._staging_frame_buf) if self._staging_frame_buf is not None else None
        feat_ref = weakref.ref(self._staging_feature_buf) if self._staging_feature_buf is not None else None

        residual_bytes = 0
        residual_bytes += self._two_pass_wipe_tensor(self._staging_frame_buf)
        residual_bytes += self._two_pass_wipe_tensor(self._staging_feature_buf)

        self._staging_frame_buf = None
        self._staging_feature_buf = None
        gc.collect()
        if self.device.type == "cuda" and torch.cuda.is_available():
            torch.cuda.empty_cache()

        weakref_alive = bool(
            (frame_ref is not None and frame_ref() is not None)
            or (feat_ref is not None and feat_ref() is not None)
        )
        zdr_verified = (not weakref_alive) and (residual_bytes == 0)
        if not zdr_verified:
            raise RuntimeError(
                f"[ZDR_VIOLATION] 2-Pass 物理清零驗证失敗！weakref_alive={weakref_alive}, residual_bytes={residual_bytes}"
            )

        if force_purge:
            self.current_mode = "ZDR_PURGED"
            self.desk_view_visible = False

        audit_payload = {
            "module_id": "mod_jarvis_desk_vision_mode",
            "active_mode": self.current_mode,
            "desk_view_visible": self.desk_view_visible,
            "detected_count": len(detected_items),
            "damping_engaged": damping_engaged,
            "peak_vram_gb": round(peak_vram_gb, 6),
            "zdr_protocol": "2-Pass (0xAA -> 0x00)",
            "zdr_residual_mb": 0.0,
        }
        canonical_json = json.dumps(audit_payload, sort_keys=True, separators=(",", ":"))
        audit_sha256 = hashlib.sha256(canonical_json.encode("utf-8")).hexdigest()

        elapsed_ms = (time.perf_counter() - start_time) * 1000.0
        return JarvisTelemetryReceipt(
            module_id="mod_jarvis_desk_vision_mode",
            active_mode=self.current_mode,
            desk_view_visible=self.desk_view_visible,
            detected_items=detected_items,
            damping_engaged=damping_engaged,
            damping_events=damping_events,
            peak_vram_gb=peak_vram_gb,
            zdr_verified=zdr_verified,
            zdr_residual_mb=0.0,
            audit_sha256=audit_sha256,
            execution_ms=round(elapsed_ms, 3),
        )

    def execute_command(
        self,
        voice_intent: str,
        desk_frame: Optional[torch.Tensor] = None,
        step_ratio: float = 0.5,
        rapid_switch_rate: float = 0.0,
    ) -> JarvisTelemetryReceipt:
        """执行单次 JARVIS 语音指令与桌面视觉辨识四阶段闭环。"""
        t0 = time.perf_counter()
        intent_key, clean_frame = self._phase1_ingress(voice_intent, desk_frame)

        try:
            peak_gb = self._phase2_staging(clean_frame)

            if self.stream is not None:
                with torch.cuda.stream(self.stream):
                    items, damped, damp_cnt = self._phase3_compute(
                        intent_key=intent_key,
                        has_frame=(clean_frame is not None),
                        step_ratio=step_ratio,
                        rapid_switch_rate=rapid_switch_rate,
                    )
            else:
                items, damped, damp_cnt = self._phase3_compute(
                    intent_key=intent_key,
                    has_frame=(clean_frame is not None),
                    step_ratio=step_ratio,
                    rapid_switch_rate=rapid_switch_rate,
                )

            return self._phase4_governance(
                start_time=t0,
                peak_vram_gb=peak_gb,
                detected_items=items,
                damping_engaged=damped,
                damping_events=damp_cnt,
                force_purge=(intent_key == "goodbye"),
            )
        except VRAMCircuitBreakerError:
            # 触发 50.0 GB 显存熔斷时仍强制执行 2-Pass ZDR 清零后再向上抛出
            self._phase4_governance(
                start_time=t0,
                peak_vram_gb=self.vram_guard.limit_gb,
                detected_items=[],
                damping_engaged=True,
                damping_events=1,
                force_purge=True,
            )
            raise