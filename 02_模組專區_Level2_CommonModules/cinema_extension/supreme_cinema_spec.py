# -*- coding: utf-8 -*-
"""
PHANToM GRID :: supreme_cinema_spec.py
軌道 B: 契約規格、資料結構、硬邊界常數與 Pydantic 檢驗
"""

import enum
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field, field_validator

# ---------------------------------------------------------------------------
# 硬邊界數值常數定義 (SSOT)
# ---------------------------------------------------------------------------
VRAM_LIMIT_GIB: float = 50.0
MAX_GEODESIC_DRIFT: float = 0.08
CRITICAL_GEODESIC_DRIFT: float = 0.15
DAMPING_FACTOR_CRITIC: float = 1.35
NCCL_MIN_OVERLAP_RATIO: float = 0.85
MAX_AV_SYNC_DRIFT_MS: float = 1.0
TITLE_SAFE_MARGIN_PX: int = 110


class CinemaScopeFormat(str, enum.Enum):
    CINEMA_SCOPE_4K = "3840x1600_2.39_ANAMORPHIC"
    CINEMA_SCOPE_2K = "1920x800_2.39_ANAMORPHIC"


class ColorSpaceACES(str, enum.Enum):
    ACES_2_0_CG = "ACEScg"
    ACES_2_0_AP0 = "ACES2065-1_AP0"
    ACES_2_0_AP1 = "ACEScc_AP1"


class MasteringStandard(str, enum.Enum):
    PRORES_4444_XQ = "Apple_ProRes_4444_XQ"
    SMPTE_2067_2_IMF = "SMPTE_2067-2_IMF"
    DOLBY_ATMOS_7_1_4 = "Dolby_Atmos_7.1.4"


class CameraKeyframe(BaseModel):
    frame_index: int = Field(..., ge=0)
    position: List[float] = Field(..., min_length=3, max_length=3)
    rotation_quaternion: List[float] = Field(..., min_length=4, max_length=4)
    focal_length_mm: float = Field(default=50.0, gt=0.0)
    aperture_fstop: float = Field(default=2.8, gt=0.0)

    @field_validator("rotation_quaternion")
    @classmethod
    def validate_quaternion_norm(cls, v: List[float]) -> List[float]:
        norm_sq = sum(x * x for x in v)
        if abs(norm_sq - 1.0) > 1e-3:
            raise ValueError(f"四元數未正規化: norm^2 = {norm_sq:.6f} != 1.0")
        return v


class CinemaShotIngress(BaseModel):
    shot_id: str = Field(..., min_length=1)
    scene_name: str
    script_beat_text: str
    emotional_tension: float = Field(..., ge=0.0, le=1.0)
    target_fps: float = Field(default=24.0)
    keyframes: List[CameraKeyframe] = Field(..., min_length=2)
    audio_sample_rate_hz: int = Field(default=48000)
    color_space: ColorSpaceACES = Field(default=ColorSpaceACES.ACES_2_0_CG)

    @field_validator("target_fps")
    @classmethod
    def validate_fps(cls, v: float) -> float:
        if v not in [24.0, 48.0, 60.0]:
            raise ValueError(f"不符合好萊塢標準 FPS (24/48/60): {v}")
        return v


class CinemaRenderOutput(BaseModel):
    shot_id: str
    success: bool
    status_message: str
    vram_peak_gib: float
    geodesic_drift_max: float
    damping_applied: bool
    nccl_overlap_ratio: float
    av_sync_drift_ms: float
    mastering_hash_sha256: str
    zdr_purged_bytes: int
    zero_remanence_verified: bool
    audit_metadata: Dict[str, Any]
