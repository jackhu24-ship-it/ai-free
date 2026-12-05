# -*- coding: utf-8 -*-
"""
PHANToM Grid :: MOD_REMOTION_HEADLESS_RENDER_V3_SS :: CLI.

    python remotion_cli.py --schedule config/schedule_sample.json --out render_out

Exit codes:
    0  rendered and sealed (real MP4, ffprobe verified, ZDR clean)
    2  ingress rejection or capture failure (nothing sealed)
    3  governance fault (residual not zero)
    4  environment blocked (no Chrome, no ffmpeg)
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CODE = ROOT / "02_double_track_code"
if str(CODE) not in sys.path:
    sys.path.insert(0, str(CODE))

from headless_capture import ChromeUnavailableError  # noqa: E402
from render_kernel import RemotionGateError, TemplateFreezer  # noqa: E402
from runner import RemotionHeadlessRunner  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description="Remotion headless render")
    ap.add_argument("--schedule", default=str(ROOT / "config" / "schedule_sample.json"))
    ap.add_argument("--out", default=str(ROOT / "render_out"))
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--width", type=int, default=1080)
    ap.add_argument("--height", type=int, default=1920)
    ap.add_argument("--vram-gb", type=float, default=6.5)
    ap.add_argument("--damping", action="store_true", help="simulate a concurrency spike")
    ap.add_argument("--audio", default=None, help="real audio file for EBU R128")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    schedule_path = Path(args.schedule)
    if not schedule_path.is_file():
        print(f"[ERR] schedule not found: {schedule_path}", file=sys.stderr)
        return 2
    schedule = json.loads(schedule_path.read_text(encoding="utf-8"))

    template_dir = ROOT / "templates"
    frozen_hash = TemplateFreezer(template_dir).compute_hash()

    try:
        runner = RemotionHeadlessRunner(
            template_dir=template_dir,
            template_path=template_dir / "locked_hero.html",
            workspace=Path(args.out),
            width=args.width,
            height=args.height,
            fps=args.fps,
        )
    except ChromeUnavailableError as exc:
        print(f"[BLOCKED] {exc}", file=sys.stderr)
        return 4

    try:
        report = runner.run(
            schedule,
            declared_vram_gb=args.vram_gb,
            concurrency_spike=args.damping,
            audio_path=Path(args.audio) if args.audio else None,
            receipt_path=ROOT / "assets" / "audit_receipts" / "distilled_skills.jsonl",
            expected_template_hash=frozen_hash,
        )
    except RemotionGateError as exc:
        print(f"[GATE-REJECT] {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    except ChromeUnavailableError as exc:
        print(f"[BLOCKED] {exc}", file=sys.stderr)
        return 4
    except Exception as exc:  # noqa: BLE001
        print(f"[REJECT] {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False, default=str))
    else:
        r = report["render"]
        print("=" * 66)
        print(" MOD_REMOTION_HEADLESS_RENDER_V3_SS")
        print("=" * 66)
        print(f"  status                {report['status']}")
        print(f"  engine                {r['engine']}")
        print(f"  frames                {r['frames_captured']} captured / "
              f"{r['frames_encoded']} encoded")
        print(f"  size                  {r['width']}x{r['height']}  {r['fps']} fps")
        print(f"  codec                 {r['codec']} / {r['pix_fmt']}")
        print(f"  mp4                   {r['mp4_bytes']} bytes")
        print(f"  mp4 path              {r['mp4_path']}")
        z = report["zdr"]
        print(f"  zdr residual          {z['residual_mb']} MB "
              f"({z['passes']} passes, verified={z['verified_zero']})")
        print(f"  vram measured         {report['vram']['measured']}")
        print("=" * 66)

    if report["zdr"]["verified_zero"] is not True:
        return 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
