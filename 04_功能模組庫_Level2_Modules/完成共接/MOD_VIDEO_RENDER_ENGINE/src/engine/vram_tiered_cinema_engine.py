"""VRAM-Tiered Cinema Pipeline, H3 17n+5 Shot Contract & License Geo-Fence Engine.

Deep-water engineering absorbed & upgraded from:
  - shanshiba-workflow-32gvram-64gram & shanshiba-workflow-colab
  - blender-previs/references/shot-contract.md (17n+5 frame alignment + locked/push consistency)
  - 2026-YouTube auto-edit & FFmpeg loudness (`alimiter=level=false`)
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Sequence

MAX_VRAM_FUSE_GB = 50.0
MAX_SHOT_SEC = 12.0

MODEL_LICENSE_MATRIX: Dict[str, Dict[str, Any]] = {
    "minimax_h3": {
        "commercial_ok": True,
        "disclosure_required": True,
        "excluded_regions": ("US", "EU", "UK", "KR"),
    },
    "qwen_image_2_1": {
        "commercial_ok": False,
        "disclosure_required": False,
        "excluded_regions": (),
    },
    "breeze_tts_2": {
        "commercial_ok": False,
        "disclosure_required": False,
        "excluded_regions": (),
    },
    "breezyvoice": {
        "commercial_ok": True,
        "disclosure_required": False,
        "excluded_regions": (),
    },
    "voxcpm2": {
        "commercial_ok": True,
        "disclosure_required": False,
        "excluded_regions": (),
    },
    "edge_tts": {
        "commercial_ok": True,
        "disclosure_required": False,
        "excluded_regions": (),
    },
}


def align_h3_frames_17n_plus_5(duration_sec: float, fps: int = 24) -> int:
    """Align shot frame count to MiniMax H3 legal grid: 17n + 5 (min 5 frames)."""
    if duration_sec <= 0 or duration_sec > MAX_SHOT_SEC:
        raise ValueError(f"Shot duration {duration_sec}s must be in (0, {MAX_SHOT_SEC}]")
    raw = max(5, int(round(duration_sec * fps)))
    rem = (5 - (raw % 17)) % 17
    return raw + rem


def select_cinema_compute_tier(vram_gb: float, ram_gb: float, has_colab_pro: bool = False) -> Dict[str, Any]:
    """Route AI cinema pipeline to the safest hardware tier under the 50GB VRAM fuse."""
    if vram_gb > MAX_VRAM_FUSE_GB:
        return {
            "tier": "VRAM_FUSE_CLAMPED_50GB",
            "local_h3": True,
            "local_image": True,
            "local_voice": True,
            "warning": "Clamp batch concurrency strictly under 50.0 GB ASIL-D VRAM E-STOP.",
        }
    if vram_gb >= 32.0 and ram_gb >= 64.0:
        return {
            "tier": "LOCAL_32G_FULL",
            "local_h3": True,
            "local_image": True,
            "local_voice": True,
            "warning": None,
        }
    if vram_gb >= 16.0 and ram_gb >= 32.0:
        return {
            "tier": "LOCAL_16G_OFFLOAD",
            "local_h3": True,
            "local_image": True,
            "local_voice": True,
            "warning": "Enable CPU offload & sequential stage execution; never run H3 + Ollama concurrently.",
        }
    if has_colab_pro:
        return {
            "tier": "COLAB_G4_HYBRID",
            "local_h3": False,
            "local_image": vram_gb >= 12.0,
            "local_voice": vram_gb >= 8.0,
            "warning": "Colab G4 VMs run in US/EU (geo-excluded for MiniMax H3); always stop VM after batch (8.9 units/hr).",
        }
    return {
        "tier": "STATIC_FALLBACK_NO_GPU",
        "local_h3": False,
        "local_image": False,
        "local_voice": False,
        "warning": "Insufficient VRAM and no Colab; export shot specs + prompt.txt or use static keyframes.",
    }


def validate_shot_contract(shots: Sequence[Dict[str, Any]], fps: int = 24) -> Dict[str, Any]:
    """Validate machine-readable camera_plan shot contract (from blender-previs/shot-contract.md)."""
    errors: List[str] = []
    camera_groups: Dict[str, List[str]] = {}

    for s in shots:
        sid = str(s.get("shot", "UNKNOWN"))
        motion = str(s.get("motion", "static")).lower()
        delivered = str(s.get("delivered", motion)).lower()
        dur = float(s.get("duration_sec", 0.0))
        frames = int(s.get("frames", 0))
        cam = str(s.get("camera", sid))
        prompt = str(s.get("prompt", "")).lower()

        if dur <= 0 or dur > MAX_SHOT_SEC:
            errors.append(f"{sid}: duration_sec {dur} exceeds 12.0s cap")
        if frames < 5 or (frames - 5) % 17 != 0:
            errors.append(f"{sid}: frames {frames} violates H3 17n+5 alignment")
        if motion != delivered:
            errors.append(f"{sid}: motion '{motion}' != delivered '{delivered}'")
        if motion == "static" and any(k in prompt for k in ("slow push", "dolly in", "zoom in", "pan right")):
            errors.append(f"{sid}: static/locked shot contradicts camera movement in prompt")
        if s.get("has_dialogue") is False and not s.get("silent_guide_audio", False):
            errors.append(f"{sid}: non-speaking shot missing silent_guide_audio (risk of AI mumbling)")

        camera_groups.setdefault(cam, []).append(sid)

    return {
        "passed": len(errors) == 0,
        "shot_count": len(shots),
        "distinct_camera_setups": len(camera_groups),
        "identical_camera_setups": {k: v for k, v in camera_groups.items() if len(v) > 1},
        "errors": errors,
    }


def audit_cinema_license_chain(
    models_used: Sequence[str],
    commercial: bool = True,
    target_regions: Sequence[str] = ("TW",),
) -> Dict[str, Any]:
    """3-Question Commercial & Region License Gate across the entire video toolchain."""
    blockers: List[str] = []
    disclosures: List[str] = []
    regions_upper = {r.upper() for r in target_regions}

    for m in models_used:
        key = m.lower().strip()
        meta = MODEL_LICENSE_MATRIX.get(key)
        if not meta:
            blockers.append(f"{m}: unknown license (manual legal check required)")
            continue
        if commercial and not meta["commercial_ok"]:
            blockers.append(f"{m}: NON-COMMERCIAL ONLY (blocks commercial release)")
        bad_reg = regions_upper.intersection(meta["excluded_regions"])
        if bad_reg:
            blockers.append(f"{m}: excluded in target region(s) {sorted(bad_reg)}")
        if meta["disclosure_required"]:
            disclosures.append(m)

    return {
        "approved": len(blockers) == 0,
        "blockers": blockers,
        "ai_disclosure_required_for": disclosures,
    }


def build_ffmpeg_loudness_filter(gain_db: float) -> str:
    """Return proven FFmpeg loudness filter with `alimiter=level=false` (prevents auto-boost bug)."""
    return f"volume={gain_db:.2f}dB,alimiter=limit=0.89:level=false"
