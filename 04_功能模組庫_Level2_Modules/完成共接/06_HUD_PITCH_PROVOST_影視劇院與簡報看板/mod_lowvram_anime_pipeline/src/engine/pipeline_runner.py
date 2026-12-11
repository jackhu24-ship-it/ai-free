"""PG-MOD-104 End-to-End 3-Stage Low-VRAM Anime Short Pipeline Runner."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Dict, List

MODULE_ROOT = Path(__file__).resolve().parents[2]
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

from src.adapters.stage_adapters import (
    run_comfyui_storyboard_lock,
    run_kokoro_moneyprinter_assembly,
    run_wan21_framepack_video,
)
from src.kernels.anime_pipeline_kernel import (
    HardwareProfile,
    evaluate_ingress,
    scrub_buffer_zdr,
)


def run_pipeline(
    script_lines: List[str],
    profile: HardwareProfile = HardwareProfile.WIN_6GB_VRAM,
    active_vram_gb: float = 4.2,
    load_ratio: float = 0.65,
    aspect_ratio: str = "9:16",
    style_anchor: str = "anime_cel_shaded_v1",
    zero_cjk_mode: bool = False,
) -> Dict[str, object]:
    """Execute ComfyUI lock -> Wan2.1/FramePack -> Kokoro+MoneyPrinterTurbo."""
    joined_text = "\n".join(script_lines)
    decision = evaluate_ingress(
        profile=profile,
        active_vram_gb=active_vram_gb,
        load_ratio=load_ratio,
        text_payload=joined_text,
        zero_cjk_mode=zero_cjk_mode,
    )
    if not decision.allowed:
        residual_mb, worm_id = scrub_buffer_zdr()
        return {
            "status": "BLOCKED",
            "reason": decision.reason,
            "ingress_us": decision.ingress_us,
            "zdr_residual_mb": residual_mb,
            "worm_receipt": worm_id,
            "paid_cloud_usd": 0.0,
        }

    keyframes = run_comfyui_storyboard_lock(
        scenes=script_lines,
        style_anchor=style_anchor,
        aspect_ratio=aspect_ratio,
    )
    video_res = run_wan21_framepack_video(
        keyframes=keyframes,
        backend=decision.target_backend,
        target_fps=decision.target_fps,
        damped=decision.damped,
    )
    assembly_res = run_kokoro_moneyprinter_assembly(
        script_lines=script_lines,
        clips=video_res["clips"],  # type: ignore[arg-type]
    )
    residual_mb, worm_id = scrub_buffer_zdr()

    return {
        "status": "PASS",
        "module_id": "PG-MOD-104-LOWVRAM-ANIME-PIPELINE",
        "profile": profile.value,
        "ingress_us": decision.ingress_us,
        "damped": decision.damped,
        "damping_factor": decision.damping_factor,
        "stage1_keyframes": len(keyframes),
        "stage2_video": video_res,
        "stage3_assembly": assembly_res,
        "zdr_residual_mb": residual_mb,
        "worm_receipt": worm_id,
        "paid_cloud_usd": 0.0,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="PG-MOD-104 Low-VRAM Anime Short Pipeline")
    parser.add_argument("--dry-run", action="store_true", help="Run deterministic offline dry-run")
    parser.add_argument("--profile", default="win_6gb_vram", choices=[p.value for p in HardwareProfile])
    parser.add_argument("--aspect", default="9:16", choices=["9:16", "16:9"])
    parser.add_argument("--zero-cjk", action="store_true", help="Enable 0% CJK leak guard")
    args = parser.parse_args()

    sample_lines = [
        "Hero stands on neon rooftop at dusk",
        "Camera pans across futuristic skyline",
        "Final title card fades in smoothly",
    ]
    result = run_pipeline(
        script_lines=sample_lines,
        profile=HardwareProfile(args.profile),
        aspect_ratio=args.aspect,
        zero_cjk_mode=args.zero_cjk,
    )
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
