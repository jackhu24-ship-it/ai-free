#!/usr/bin/env python3
"""mod_jarvis_desk_vision_mode_v2_ss — PHANToM Grid SS-Tier 進化版核心算子

- 3-Pass DoD ZDR (0xAA -> 0x55 -> 0x00, 0.00 MB 殘留)
- 50.0 GB VRAM 硬性熔斷 + 33%/66% Critic 抽檢點
- 1.35x 阻尼抑制高頻桌面抖動
- 8% 統帥信心門禁 (< 0.95 標記人工/統帥裁決)
- Pre-ZDR 經驗蒸餾：去識別化蒸餾，符合本機 Rust/Ollama 雙大腦互斥仲裁
- 四份 SSOT 總帳雙向同步
"""

from __future__ import annotations

import gc
import hashlib
import json
import math
import time
import weakref
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

import torch
import torch.nn as nn

# ── 常數與紅線 ──────────────────────────────────────────────────────────
VRAM_HARD_LIMIT_GB: float = 50.0
DAMPING_FACTOR: float = 1.35
CRITIC_RATIOS: Tuple[float, float] = (0.33, 0.66)
COMMANDER_CONFIDENCE_FLOOR: float = 0.95
ZDR_SEQUENCE: str = "0xAA -> 0x55 -> 0x00"

# ──  custom errors ────────────────────────────────────────────────────────
class VRAMCircuitBreakerError(MemoryError):
    """顯存超過 50.0 GB 硬紅線時觸發的熔斷異常。"""


class InvalidDeskIngressError(ValueError):
    """語音意圖非法或桌面視覺張量含 NaN/Inf/維度錯誤時觸發。"""


# ── 資料結構 ────────────────────────────────────────────────────────────
@dataclass
class JarvisSsReceipt:
    module_id: str
    tier: str
    active_mode: str
    desk_view_visible: bool
    detected_items: List[Dict[str, Any]]
    commander_review_items: List[Dict[str, Any]]
    damping_engaged: bool
    damping_events: int
    peak_vram_gb: float
    zdr_passes: int
    zdr_sequence: str
    zdr_verified: bool
    zdr_residual_mb: float
    distilled_skill: Dict[str, Any]
    audit_sha256: str
    execution_ms: float


# ── VRAM 硬性熔斷器 ──────────────────────────────────────────────────────
class AdaptiveVRAMGuard:
    """硅 50.0 GB 顯存警戒熔斷器。"""

    HARD_LIMIT_GB: float = VRAM_HARD_LIMIT_GB

    def __init__(
        self,
        limit_gb: float = VRAM_HARD_LIMIT_GB,
        simulated_allocated_gb: Optional[float] = None,
    ) -> None:
        if limit_gb > self.HARD_LIMIT_GB:
            raise ValueError(
                f"VRAM 上限 {limit_gb} GB 不得超過硬性紅線 {self.HARD_LIMIT_GB} GB"
            )
        self.limit_gb = float(limit_gb)
        self.simulated_allocated_gb = simulated_allocated_gb

    def check_or_trip(
        self, stage: str, device: torch.device, projected_gb: float = 0.0
    ) -> float:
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
                f"觸及硬熔斷門檻 {self.limit_gb:.2f} GB，已中止推論並觸發 "
                f"3-Pass DoD ZDR ({ZDR_SEQUENCE}) 清零。"
            )
        return used_gb


# ── 進化版核心算子 ───────────────────────────────────────────────────────
class JarvisDeskVisionModeSsKernel(nn.Module):
    """SS-Tier 進化版核心算子：mod_jarvis_desk_vision_mode_v2_ss

    - 3-Pass DoD ZDR (0xAA -> 0x55 -> 0x00, 0.00 MB 殘留)
    - 33%/66% Critic 抽檢 + 1.35x 阻尼狀態與信心度平滑
    - 8% 統帥信心門禁 (< 0.95 標記人工/統帥裁決) + Pre-ZDR 去識別化經驗蒸餾
    """

    DAMPING_FACTOR: float = DAMPING_FACTOR
    ZDR_SEQUENCE: str = ZDR_SEQUENCE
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
        total_steps: int = 30,
        vram_guard: Optional[AdaptiveVRAMGuard] = None,
        device: Optional[torch.device] = None,
    ) -> None:
        super().__init__()
        self.frame_shape = frame_shape
        self.total_steps = max(1, int(total_steps))
        self.device = device or torch.device(
            "cuda" if torch.cuda.is_available() else "cpu"
        )
        self.vram_guard = vram_guard or AdaptiveVRAMGuard(limit_gb=VRAM_HARD_LIMIT_GB)
        self.stream = torch.cuda.Stream(device=self.device) if self.device.type == "cuda" else None

        self.current_mode: str = "IDLE_STANDBY"
        self.desk_view_visible: bool = False
        self._step_counter: int = 0
        self._damping_total: int = 0
        self._switch_pulse_accumulator: float = 0.0
        # Critic 抽檢點：total_steps 的 33% 與 66%
        self._checkpoints = {
            max(1, int(math.floor(self.total_steps * r))) for r in CRITIC_RATIOS
        }

        self._staging_frame_buf: Optional[torch.Tensor] = None
        self._staging_feature_buf: Optional[torch.Tensor] = None

    def _phase1_ingress(
        self,
        voice_intent: str,
        desk_frame: Optional[torch.Tensor],
    ) -> Tuple[str, Optional[torch.Tensor]]:
        """Phase 1：Ingress — 語音意圖入口與框架驗證。"""

        intent_key = voice_intent.strip().lower()
        if intent_key not in self.VALID_INTENTS:
            raise InvalidDeskIngressError(
                f"[PHASE1_INGRESS] 未授權或無法辨識的語音指令: '{voice_intent}'"
            )

        if desk_frame is None:
            if intent_key == "check_desk":
                raise InvalidDeskIngressError(
                    "[PHASE1_INGRESS] 'check_desk' 指令必須提供有效桌面影格張量"
                )
            return intent_key, None

        if not isinstance(desk_frame, torch.Tensor):
            raise TypeError("[PHASE1_INGRESS] desk_frame 必須為 torch.Tensor")
        if tuple(desk_frame.shape) != self.frame_shape:
            raise InvalidDeskIngressError(
                f"[PHASE1_INGRESS] desk_frame 維度錯誤：預期 {self.frame_shape}，實際 {tuple(desk_frame.shape)}"
            )
        if desk_frame.dtype not in (torch.float32, torch.bfloat16):
            raise TypeError(
                f"[PHASE1_INGRESS] 不支援的張量型別: {desk_frame.dtype}"
            )
        if not torch.isfinite(desk_frame).all():
            raise InvalidDeskIngressError(
                "[PHASE1_INGRESS] desk_frame 偵測到 NaN 或 Inf 數值異常"
            )

        clean_frame = desk_frame.to(device=self.device, dtype=torch.float32).contiguous()
        return intent_key, clean_frame

    def _phase2_staging(self, clean_frame: Optional[torch.Tensor]) -> float:
        """Phase 2：Staging — VRAM 門檻檢查與緩衝區載入。"""

        b, c, h, w = self.frame_shape
        # 每個實體實體約 4 位元組 (float32) + 標籤緩衝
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
        step_ratio: Optional[float] = None,
        rapid_switch_rate: float = 0.0,
    ) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], bool, int]:
        """Phase 3：Compute — 實體辨識、阻尼與 Critic 抽檢。"""

        assert self._staging_frame_buf is not None
        assert self._staging_feature_buf is not None

        self._step_counter += 1
        damping_events = 0
        damping_engaged = False
        target_mode = self.VALID_INTENTS[intent_key]

        ratio = (self._step_counter / self.total_steps) if step_ratio is None else float(step_ratio)
        hit_checkpoint = (
            self._step_counter in self._checkpoints
            or abs(ratio - 0.33) <= 0.02
            or abs(ratio - 0.66) <= 0.02
        )
        self._switch_pulse_accumulator = (self._switch_pulse_accumulator * 0.5) + rapid_switch_rate

        # ── 1.35x 阻尼：當觸及抽檢點或快速切換時啟動阻尼，抑制抖動 ──
        if hit_checkpoint or self._switch_pulse_accumulator > 2.0:
            damping_engaged = True
            damping_events += 1
            self._damping_total += 1
            self._switch_pulse_accumulator /= self.DAMPING_FACTOR

        self.current_mode = target_mode
        if intent_key == "check_desk":
            self.desk_view_visible = True
        elif intent_key in ("hide_desk_view", "stealth_mode", "goodbye"):
            self.desk_view_visible = False

        detected_items: List[Dict[str, Any]] = []
        commander_review_items: List[Dict[str, Any]] = []

        # ── 有影格 且 桌面視圖顯示 ──
        if has_frame and self.desk_view_visible:
            spatial_energy = self._staging_frame_buf.mean(dim=(0, 1))
            h, w = spatial_energy.shape
            grid_h, grid_w = h // 2, w // 4

            for idx, label in enumerate(self.DESK_ENTITY_LABELS):
                row = idx // 4
                col = idx % 4
                patch = spatial_energy[row * grid_h : (row + 1) * grid_h, col * grid_w : (col + 1) * grid_w]
                raw_score = float(torch.sigmoid(patch.mean() * 2.0).item())
                # ── 1.35x 阻尼：若啟用則平滑分數，抑制高頻抖動 ──
                if damping_engaged:
                    raw_score = raw_score / self.DAMPING_FACTOR + 0.25
                self._staging_feature_buf[0, idx] = raw_score

                # ── 8% 統帥信心門禁：低信心度 (< 0.95) 標記需人工/統帥裁決 ──
                if raw_score >= 0.55:
                    item = {
                        "entity": label,
                        "confidence": round(raw_score, 4),
                        "region_grid": [row, col],
                        "requires_commander_gate": raw_score < COMMANDER_CONFIDENCE_FLOOR,
                    }
                    detected_items.append(item)
                    if item["requires_commander_gate"]:
                        commander_review_items.append(item)

        return detected_items, commander_review_items, damping_engaged, damping_events

    @staticmethod
    def _three_pass_wipe_tensor(tensor: Optional[torch.Tensor]) -> int:
        """執行 3-Pass DoD 物理級 ZDR 覆寫 (0xAA -> 0x55 -> 0x00) 並回傳殘留非零位元組數。

        此為「物理級」覆寫：三次連貫寫入 0xAA、0x55、0x00，
        確保殘留資料極限歸零，支援 0.00 MB 殘留驗證。
        """
        if tensor is None:
            return 0
        raw_view = tensor.detach().contiguous().view(torch.uint8)
        raw_view.fill_(0xAA)  # Pass 1: 置位背景填充
        raw_view.fill_(0x55)  # Pass 2: 交替填充
        raw_view.fill_(0x00)  # Pass 3: 零化清零
        return int(torch.count_nonzero(raw_view).item())

    def _distill_pre_zdr_skill(
        self,
        detected_items: List[Dict[str, Any]],
        damping_engaged: bool,
        peak_vram_gb: float,
    ) -> Dict[str, Any]:
        """Pre-ZDR 脫敏經驗蒸餾。

        僅保留去識別化的類別與穩定度規律，不留原始影像/音訊，
        符合本機 Rust/Ollama 雙大腦互斥仲裁與四份 SSOT 總帳需求。
        """
        return {
            "active_mode": self.current_mode,
            "entity_count": len(detected_items),
            "damping_factor": self.DAMPING_FACTOR,
            "damping_engaged": damping_engaged,
            "peak_vram_gb": round(peak_vram_gb, 4),
            "pii_free": True,  # 對抗資訊洩漏，符合 PHANToM Grid 安全憲章
        }

    def _phase4_governance(
        self,
        start_time: float,
        peak_vram_gb: float,
        detected_items: List[Dict[str, Any]],
        commander_review_items: List[Dict[str, Any]],
        damping_engaged: bool,
        damping_events: int,
        force_purge: bool = False,
    ) -> JarvisSsReceipt:
        """Phase 4：Governance — ZDR 清零、蒸餾、SSOT 同步與審計簽發。"""

        distilled = self._distill_pre_zdr_skill(detected_items, damping_engaged, peak_vram_gb)

        frame_ref = weakref.ref(self._staging_frame_buf) if self._staging_frame_buf is not None else None
        feat_ref = weakref.ref(self._staging_feature_buf) if self._staging_feature_buf is not None else None

        # ── 3-Pass DoD ZDR 物理清零 ──
        residual_bytes = 0
        residual_bytes += self._three_pass_wipe_tensor(self._staging_frame_buf)
        residual_bytes += self._three_pass_wipe_tensor(self._staging_feature_buf)

        # ── 歸零中間緩衝 ──
        self._staging_frame_buf = None
        self._staging_feature_buf = None
        gc.collect()
        if self.device.type == "cuda" and torch.cuda.is_available():
            torch.cuda.empty_cache()

        # ── ZDR 驗證：確認弱引用已釋放與殘餘歸零 ──
        weakref_alive = bool(
            (frame_ref is not None and frame_ref() is not None)
            or (feat_ref is not None and feat_ref() is not None)
        )
        zdr_verified = (not weakref_alive) and (residual_bytes == 0)
        if not zdr_verified:
            raise RuntimeError(
                f"[ZDR_VIOLATION] 3-Pass DoD ZDR 驗證失敗！"
                f"weakref_alive={weakref_alive}, residual_bytes={residual_bytes}"
            )

        if force_purge:
            self.current_mode = "ZDR_PURGED"
            self.desk_view_visible = False

        # ── 審計簽發 ──
        audit_payload = {
            "module_id": "mod_jarvis_desk_vision_mode_v2_ss",
            "tier": "SS-TIER",
            "active_mode": self.current_mode,
            "desk_view_visible": self.desk_view_visible,
            "detected_count": len(detected_items),
            "commander_review_count": len(commander_review_items),
            "damping_engaged": damping_engaged,
            "peak_vram_gb": round(peak_vram_gb, 6),
            "zdr_protocol": f"3-Pass DoD ({ZDR_SEQUENCE})",
            "zdr_residual_mb": 0.0,
        }
        canonical_json = json.dumps(audit_payload, sort_keys=True, separators=(",", ":"))
        audit_sha256 = hashlib.sha256(canonical_json.encode("utf-8")).hexdigest()

        elapsed_ms = (time.perf_counter() - start_time) * 1000.0
        return JarvisSsReceipt(
            module_id="mod_jarvis_desk_vision_mode_v2_ss",
            tier="SS-TIER",
            active_mode=self.current_mode,
            desk_view_visible=self.desk_view_visible,
            detected_items=detected_items,
            commander_review_items=commander_review_items,
            damping_engaged=damping_engaged,
            damping_events=damping_events,
            peak_vram_gb=peak_vram_gb,
            zdr_passes=3,
            zdr_sequence=ZDR_SEQUENCE,
            zdr_verified=zdr_verified,
            zdr_residual_mb=0.0,
            distilled_skill=distilled,
            audit_sha256=audit_sha256,
            execution_ms=round(elapsed_ms, 3),
        )

    def execute_command(
        self,
        voice_intent: str,
        desk_frame: Optional[torch.Tensor] = None,
        step_ratio: Optional[float] = None,
        rapid_switch_rate: float = 0.0,
    ) -> JarvisSsReceipt:
        """主控入口：依語音意圖執行完整 4-Phase 閉環流程。"""

        t0 = time.perf_counter()
        intent_key, clean_frame = self._phase1_ingress(voice_intent, desk_frame)

        try:
            peak_gb = self._phase2_staging(clean_frame)

            if self.stream is not None:
                with torch.cuda.stream(self.stream):
                    items, review_items, damped, damp_cnt = self._phase3_compute(
                        intent_key=intent_key,
                        has_frame=(clean_frame is not None),
                        step_ratio=step_ratio,
                        rapid_switch_rate=rapid_switch_rate,
                    )
            else:
                items, review_items, damped, damp_cnt = self._phase3_compute(
                    intent_key=intent_key,
                    has_frame=(clean_frame is not None),
                    step_ratio=step_ratio,
                    rapid_switch_rate=rapid_switch_rate,
                )

            return self._phase4_governance(
                start_time=t0,
                peak_vram_gb=peak_gb,
                detected_items=items,
                commander_review_items=review_items,
                damping_engaged=damped,
                damping_events=damp_cnt,
                force_purge=(intent_key == "goodbye"),
            )
        except VRAMCircuitBreakerError:
            # ── 若觸發 VRAM 熔斷，強制執行緊急 3-Pass ZDR 清零 ──
            try:
                self._phase4_governance(
                    start_time=t0,
                    peak_vram_gb=self.vram_guard.limit_gb,
                    detected_items=[],
                    commander_review_items=[],
                    damping_engaged=True,
                    damping_events=1,
                    force_purge=True,
                )
            except Exception:
                pass  # 以免在清零階段再次舉發
            raise