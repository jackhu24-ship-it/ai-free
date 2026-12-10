#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM Grid :: PG-MOD-89-EDGE-NCNN-VISION (mod_edge_ncnn_vision_stream v1.0-SS)
Core Kernel:
- 320x320 / FP16 preprocessing (160x160 degraded mode)
- Confidence Hysteresis (acquire vs hold) + Class-Lock Anti-Flicker
- 5-State Damped Centroid Tracker with 1.35x rigid damping
- Fixed-Capacity Dual-Stream Ring Buffer (overwrite-oldest, zero dynamic growth)
"""
from __future__ import annotations

import threading
from dataclasses import dataclass
from enum import Enum
from typing import Any, List, Optional, Tuple

import numpy as np


class TrackerState(str, Enum):
    IDLE_INIT = "IDLE_INIT"
    HIGH_SPEED_TRACKING = "HIGH_SPEED_TRACKING"
    DAMPED_COASTING = "DAMPED_COASTING"
    TARGET_LOST_HOLD = "TARGET_LOST_HOLD"
    DEGRADED_SAFE_MODE = "DEGRADED_SAFE_MODE"
    ZDR_TEARDOWN = "ZDR_TEARDOWN"


@dataclass
class EdgeStreamConfig:
    """PG-MOD-89 runtime parameters & hard safety invariants."""

    model_name: str = "yolo11n_ncnn_model"
    camera_index: int = 0
    flip_vertical: bool = False
    imgsz: int = 320
    degraded_imgsz: int = 160
    half_precision: bool = True
    ring_capacity: int = 16
    conf_acquire: float = 0.55
    conf_hold: float = 0.35
    class_switch_confirm_frames: int = 2
    ema_alpha: float = 0.35
    damping_factor: float = 1.35
    jump_threshold: float = 0.25
    coasting_hold_frames: int = 5
    min_fps_warn: float = 15.0
    min_fps_trip: float = 8.0
    low_fps_streak_limit: int = 3
    temp_warn_c: float = 75.0
    temp_trip_c: float = 82.0
    vram_hard_fuse_gb: float = 50.0
    total_steps: int = 30
    critic_ratios: Tuple[float, ...] = (0.33, 0.66)
    serial_port: str = "/dev/ttyUSB0"
    serial_baud: int = 115200
    audit_dir: str = "./assets/audit_receipts"
    push_to_hud: bool = False


@dataclass
class DetectionBox:
    x1: float
    y1: float
    x2: float
    y2: float
    confidence: float
    class_id: int

    @property
    def norm_center(self) -> Tuple[float, float]:
        cx = ((self.x1 + self.x2) * 0.5) * 2.0 - 1.0
        cy = ((self.y1 + self.y2) * 0.5) * 2.0 - 1.0
        return (
            float(np.clip(cx, -1.0, 1.0)),
            float(np.clip(cy, -1.0, 1.0)),
        )


@dataclass
class RingPacket:
    seq: int
    timestamp_ms: int
    pan_deg: float
    tilt_deg: float
    state: str
    damping_engaged: bool
    class_id: Optional[int]
    confidence: float
    uart_cmd: str


@dataclass
class FrameStepResult:
    timestamp_ms: int
    fps: float
    temp_c: float
    vram_gb: float
    state: str
    detections: List[DetectionBox]
    locked_class_id: Optional[int]
    class_flicker_blocked: bool
    damped_pan_deg: float
    damped_tilt_deg: float
    damping_engaged: bool
    critic_checkpoint: bool = False
    model_variant: str = "yolo11n_ncnn_model"
    degraded_mode: bool = False
    circuit_tripped: bool = False
    trip_reason: Optional[str] = None
    uart_cmd: str = ""
    zdr_residual_mb: float = 0.0
    zdr_receipt_hash: Optional[str] = None
    hitl_ticket_id: Optional[str] = None


class DualStreamRingBuffer:
    """
    Fixed-capacity ring buffer decoupling Stream A (NCNN vision) from Stream B (UART actuator).
    Overwrite-oldest policy prevents unbounded memory growth under burst load.
    """

    def __init__(self, capacity: int = 16) -> None:
        if capacity < 2:
            raise ValueError("Ring buffer capacity must be >= 2")
        self._capacity = capacity
        self._slots: List[Optional[RingPacket]] = [None] * capacity
        self._head: int = 0
        self._tail: int = 0
        self._count: int = 0
        self._dropped: int = 0
        self._lock = threading.Lock()

    @property
    def capacity(self) -> int:
        return self._capacity

    @property
    def size(self) -> int:
        with self._lock:
            return self._count

    @property
    def dropped_count(self) -> int:
        with self._lock:
            return self._dropped

    def push(self, pkt: RingPacket) -> bool:
        """Push packet; returns True if an older unread slot was overwritten."""
        with self._lock:
            overwrote = False
            if self._count == self._capacity:
                self._tail = (self._tail + 1) % self._capacity
                self._count -= 1
                self._dropped += 1
                overwrote = True
            self._slots[self._head] = pkt
            self._head = (self._head + 1) % self._capacity
            self._count += 1
            return overwrote

    def pop(self) -> Optional[RingPacket]:
        with self._lock:
            if self._count == 0:
                return None
            pkt = self._slots[self._tail]
            self._slots[self._tail] = None
            self._tail = (self._tail + 1) % self._capacity
            self._count -= 1
            return pkt

    def drain(self) -> List[RingPacket]:
        out: List[RingPacket] = []
        while True:
            pkt = self.pop()
            if pkt is None:
                break
            out.append(pkt)
        return out

    def zeroize(self) -> None:
        with self._lock:
            for i in range(self._capacity):
                self._slots[i] = None
            self._head = 0
            self._tail = 0
            self._count = 0


class NcnnEdgeVisionKernel:
    """
    Deterministic edge vision kernel:
    - Model whitelist validation
    - 320x320 / FP16 preprocessing (160x160 degraded)
    - Confidence hysteresis (acquire/hold) + class-switch anti-flicker
    - 5-state damped centroid tracking with 1.35x jump damping
    """

    ALLOWED_MODEL_SUFFIXES = ("_ncnn_model", ".param", ".bin", ".onnx", ".pt")

    def __init__(self, config: EdgeStreamConfig) -> None:
        self.config = config
        self._model: Any = None
        self._initialized: bool = False
        self._state: TrackerState = TrackerState.IDLE_INIT
        self._damped_cx: float = 0.0
        self._damped_cy: float = 0.0
        self._last_raw_cx: float = 0.0
        self._last_raw_cy: float = 0.0
        self._locked_class_id: Optional[int] = None
        self._pending_class_id: Optional[int] = None
        self._pending_class_streak: int = 0
        self._lost_streak: int = 0

    @property
    def state(self) -> TrackerState:
        return self._state

    @property
    def locked_class_id(self) -> Optional[int]:
        return self._locked_class_id

    def validate_model_name(self, name: str) -> None:
        if not name or ".." in name or "/" in name or "\\" in name:
            raise ValueError(f"Model path traversal or invalid name rejected: {name!r}")
        if not any(name.endswith(sfx) for sfx in self.ALLOWED_MODEL_SUFFIXES):
            raise ValueError(f"Model format not in whitelist: {name!r}")

    def load_model(self, custom_model: Any = None) -> None:
        self.validate_model_name(self.config.model_name)
        if custom_model is not None:
            self._model = custom_model
            self._initialized = True
            return
        try:
            from ultralytics import YOLO  # type: ignore

            self._model = YOLO(self.config.model_name, task="detect")
            self._initialized = True
        except Exception:
            self._model = None
            self._initialized = True

    def hot_swap_model(self, new_model_name: str, custom_model: Any = None) -> str:
        """Hot-swap NCNN model variant (v8n/v11n/v26n) while preserving damped gimbal state."""
        self.validate_model_name(new_model_name)
        self.config.model_name = new_model_name
        self.load_model(custom_model=custom_model)
        return self.config.model_name

    def preprocess_frame(self, frame: np.ndarray, degraded_mode: bool = False) -> np.ndarray:
        work = frame
        if self.config.flip_vertical:
            work = np.flipud(work)

        target_sz = self.config.degraded_imgsz if degraded_mode else self.config.imgsz
        h, w = work.shape[:2]
        if (h, w) != (target_sz, target_sz):
            y_idx = np.linspace(0, max(h - 1, 0), target_sz).astype(np.int32)
            x_idx = np.linspace(0, max(w - 1, 0), target_sz).astype(np.int32)
            work = work[np.ix_(y_idx, x_idx)]

        dtype = np.float16 if self.config.half_precision else np.float32
        tensor = work.astype(dtype) / dtype(255.0)
        return np.ascontiguousarray(tensor)

    def _select_primary_with_hysteresis(
        self, candidates: List[DetectionBox]
    ) -> Tuple[Optional[DetectionBox], bool]:
        """
        Apply dual-threshold hysteresis + class-lock anti-flicker (mouse-to-spoon guard).
        Returns (selected_box_or_None, class_flicker_blocked).
        """
        if not candidates:
            return None, False

        # Filter by hold threshold first
        viable = [d for d in candidates if d.confidence >= self.config.conf_hold]
        if not viable:
            return None, False

        if self._locked_class_id is None:
            # Acquisition requires stricter conf_acquire threshold
            acquirable = [d for d in viable if d.confidence >= self.config.conf_acquire]
            if not acquirable:
                return None, False
            primary = max(acquirable, key=lambda d: d.confidence)
            self._locked_class_id = primary.class_id
            self._pending_class_id = None
            self._pending_class_streak = 0
            return primary, False

        # Already locked: prefer same class if still above conf_hold
        same_class = [d for d in viable if d.class_id == self._locked_class_id]
        if same_class:
            self._pending_class_id = None
            self._pending_class_streak = 0
            return max(same_class, key=lambda d: d.confidence), False

        # Candidate has a DIFFERENT class ID -> apply anti-flicker confirmation
        best_other = max(viable, key=lambda d: d.confidence)
        override_conf = self.config.conf_acquire + 0.20
        if best_other.confidence >= override_conf:
            self._locked_class_id = best_other.class_id
            self._pending_class_id = None
            self._pending_class_streak = 0
            return best_other, False

        if best_other.confidence >= self.config.conf_acquire:
            if self._pending_class_id == best_other.class_id:
                self._pending_class_streak += 1
            else:
                self._pending_class_id = best_other.class_id
                self._pending_class_streak = 1

            if self._pending_class_streak >= self.config.class_switch_confirm_frames:
                self._locked_class_id = best_other.class_id
                self._pending_class_id = None
                self._pending_class_streak = 0
                return best_other, False

        # Block single-frame class flicker (e.g., mouse transiently misclassified as spoon)
        return None, True

    def infer_and_track(
        self,
        preprocessed: np.ndarray,
        raw_detections: Optional[List[DetectionBox]] = None,
        degraded_mode: bool = False,
        force_damping: bool = False,
    ) -> Tuple[List[DetectionBox], float, float, bool, bool, TrackerState]:
        if not self._initialized:
            self.load_model()

        candidates: List[DetectionBox] = []
        if raw_detections is not None:
            candidates = list(raw_detections)
        elif self._model is not None:
            results = self._model.predict(
                preprocessed,
                imgsz=preprocessed.shape[0],
                half=self.config.half_precision,
                verbose=False,
            )
            if results and len(results) > 0 and results[0].boxes is not None:
                boxes = results[0].boxes
                xyxyn = boxes.xyxyn.cpu().numpy()
                confs = boxes.conf.cpu().numpy()
                clss = boxes.cls.cpu().numpy()
                for i in range(len(confs)):
                    candidates.append(
                        DetectionBox(
                            x1=float(xyxyn[i][0]),
                            y1=float(xyxyn[i][1]),
                            x2=float(xyxyn[i][2]),
                            y2=float(xyxyn[i][3]),
                            confidence=float(confs[i]),
                            class_id=int(clss[i]),
                        )
                    )

        primary, flicker_blocked = self._select_primary_with_hysteresis(candidates)
        damping_engaged = False

        if primary is not None:
            self._lost_streak = 0
            raw_cx, raw_cy = primary.norm_center
            jump_dist = float(np.hypot(raw_cx - self._last_raw_cx, raw_cy - self._last_raw_cy))
            self._last_raw_cx, self._last_raw_cy = raw_cx, raw_cy

            alpha = self.config.ema_alpha
            if force_damping or jump_dist > self.config.jump_threshold:
                alpha = alpha / self.config.damping_factor
                damping_engaged = True

            self._damped_cx = (1.0 - alpha) * self._damped_cx + alpha * raw_cx
            self._damped_cy = (1.0 - alpha) * self._damped_cy + alpha * raw_cy

            if degraded_mode:
                self._state = TrackerState.DEGRADED_SAFE_MODE
            elif damping_engaged:
                self._state = TrackerState.DAMPED_COASTING
            else:
                self._state = TrackerState.HIGH_SPEED_TRACKING
            accepted = [primary]
        else:
            self._lost_streak += 1
            damping_engaged = True
            decay = self.config.ema_alpha / self.config.damping_factor
            self._damped_cx *= 1.0 - decay
            self._damped_cy *= 1.0 - decay

            if degraded_mode:
                self._state = TrackerState.DEGRADED_SAFE_MODE
            elif self._lost_streak <= self.config.coasting_hold_frames:
                self._state = TrackerState.DAMPED_COASTING
            else:
                self._state = TrackerState.TARGET_LOST_HOLD
                self._locked_class_id = None
            accepted = []

        pan_deg = float(np.clip(self._damped_cx * 45.0, -45.0, 45.0))
        tilt_deg = float(np.clip(-self._damped_cy * 35.0, -35.0, 35.0))
        return accepted, pan_deg, tilt_deg, damping_engaged, flicker_blocked, self._state

    def mark_teardown(self) -> None:
        self._state = TrackerState.ZDR_TEARDOWN

    def zeroize_internal_state(self) -> None:
        self._damped_cx = 0.0
        self._damped_cy = 0.0
        self._last_raw_cx = 0.0
        self._last_raw_cy = 0.0
        self._locked_class_id = None
        self._pending_class_id = None
        self._pending_class_streak = 0
        self._lost_streak = 0
        self._model = None
        self._initialized = False
        self._state = TrackerState.ZDR_TEARDOWN
