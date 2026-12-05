# -*- coding: utf-8 -*-
"""
PHANToM Grid :: MOD_ANALOG_FEEDBACK_STABILIZER_V2_SS :: CLI.

    python analog_stabilizer_cli.py --spec config/sample_spec.json
    python analog_stabilizer_cli.py --spec config/sample_spec.json --json

Exit codes:
    0  run completed and ZDR scan is clean
    2  ingress rejection (nothing solved)
    3  governance fault (residual not zero)
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from analog_feedback_kernel import (  # noqa: E402
    AnalogFeedbackStabilizerSS,
    AnalogHilError,
    AnalogSpecError,
)


def main() -> int:
    ap = argparse.ArgumentParser(description="Analog Feedback Stabilizer SS")
    ap.add_argument("--spec", default=str(ROOT / "config" / "sample_spec.json"))
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    path = Path(args.spec)
    if not path.is_file():
        print(f"[ERR] spec not found: {path}", file=sys.stderr)
        return 2
    payload = json.loads(path.read_text(encoding="utf-8"))
    raw_spec = payload.get("spec", payload)
    samples = payload.get("samples")
    mode = payload.get("mode", "SIL_MOCK")

    engine = AnalogFeedbackStabilizerSS(
        mode=mode,
        zdr_passes=3,
        skill_log_path=ROOT / "assets" / "distilled_skills_ss.jsonl",
    )

    try:
        report = engine.run(raw_spec, samples=samples)
    except (AnalogSpecError, AnalogHilError, ValueError) as exc:
        print(f"[REJECT] {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False, default=str))
    else:
        res = report.get("result", report)
        print("=" * 66)
        print(" MOD_ANALOG_FEEDBACK_STABILIZER_V2_SS")
        print("=" * 66)
        for key in (
            "mode",
            "closed_loop_gain",
            "estimated_bandwidth_hz",
            "unity_gain_hz",
            "phase_margin_deg",
            "miller_multiplier",
            "effective_miller_cap_pf",
            "q_point_margin_v",
            "q_point_warning",
            "clipping_events",
            "damping_applied",
        ):
            if key in res:
                print(f"  {key:<26} {res[key]}")
        if res.get("damping_reasons"):
            print(f"  {'damping_reasons':<26} {', '.join(res['damping_reasons'])}")
        zdr = report.get("zdr", {})
        if zdr:
            print(f"  {'zdr_residual_mb':<26} {zdr.get('residual_mb')} "
                  f"({zdr.get('passes')} passes, verified={zdr.get('verified_zero')})")
        vram = report.get("vram", {}) or report.get("vram_staging", {})
        if vram:
            print(f"  {'vram_measured':<26} {vram.get('measured')} "
                  f"(used_gb={vram.get('used_gb')})")
        print("=" * 66)

    zdr = report.get("zdr", {}) or {}
    if zdr and zdr.get("verified_zero") is False:
        return 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
