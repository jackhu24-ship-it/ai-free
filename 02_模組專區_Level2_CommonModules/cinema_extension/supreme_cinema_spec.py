# -*- coding: utf-8 -*-
"""
PHANToM GRID :: 殿堂級好萊塢電影視效規格契約 (supreme_cinema_spec.py)
"""
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional

@dataclass
class CameraKeyframe:
    frame_id: int
    pose_6dof: List[float] = field(default_factory=list)
    fov_deg: float = 65.0
    focal_length_mm: float = 35.0

@dataclass
class CinemaShotIngress:
    shot_id: str
    script_text: str
    waypoints: List[List[float]] = field(default_factory=list)
    lens_mm: float = 35.0
    aspect_ratio: str = "2.39:1"
    target_fps: float = 24.0

@dataclass
class CinemaRenderOutput:
    shot_count: int
    usd_schema: str
    active_damping: float
    dual_streams_compliant: bool
    zdr_verified: bool
    worm_hash: str
    render_quality: str = "PRISTINE_4K"
    aspect_ratio: str = "2.39:1 CinemaScope"

@dataclass(frozen=True)
class HollywoodCinemaSpecs:
    CANVAS_WIDTH: int = 3840
    CANVAS_HEIGHT: int = 1600
    ASPECT_RATIO: float = 2.39
    TARGET_FPS: float = 24.0
    MAX_SPLINE_JERK_G: float = 0.5
    MAX_SAFE_JERK_G: float = 0.2
    CIRCUIT_BREAKER_VRAM_GB: float = 50.0
    MAX_SAFE_VRAM_GB: float = 45.0
    MAX_GAMUT_OUT_OF_BOUNDS: float = 0.0005
    GEODESIC_DRIFT_NOMINAL: float = 0.08
    GEODESIC_DRIFT_CRITICAL: float = 0.15
    TEMPORAL_DAMPING_FACTOR: float = 1.35
    MAX_AV_SYNC_DRIFT_MS: float = 5.0
    ZDR_PASS1_BYTE: int = 0xAA
    ZDR_PASS2_BYTE: int = 0x00

HollywoodSpecs = HollywoodCinemaSpecs
class HollywoodVRAMMeltdownException(Exception): pass
class SplineJerkViolationException(Exception): pass
class _ZDRFilmBuffer(bytearray): pass