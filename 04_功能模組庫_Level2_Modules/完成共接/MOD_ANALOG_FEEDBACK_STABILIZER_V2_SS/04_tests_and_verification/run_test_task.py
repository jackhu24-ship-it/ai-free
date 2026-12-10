# -*- coding: utf-8 -*-
"""
PHANToM Grid :: MOD_ANALOG_FEEDBACK_STABILIZER_V2_SS
04_tests_and_verification/run_test_task.py

Gate 1 (white box, deterministic golden) + Gate 2 (black box chaos).
Every assertion is a physical/honesty invariant, not a smoke test.

Exit code 0 only when all checks pass.
"""
from __future__ import annotations

import json
import math
import sys
import traceback
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from analog_feedback_kernel import (  # noqa: E402
    AnalogFeedbackStabilizerSS,
    AnalogHilError,
    AnalogSpecError,
)
from sensor_0_5v_conditioner import Sensor0To5VConditioner  # noqa: E402
from zdr_audit import ZdrVault  # noqa: E402

RESULTS: List[Dict[str, Any]] = []


def check(name: str, condition: bool, evidence: Any = None) -> None:
    RESULTS.append({"check": name, "pass": bool(condition), "evidence": evidence})
    if not condition:
        raise AssertionError(f"{name} :: {evidence}")


def run_case(name: str, fn) -> None:
    try:
        fn()
    except AssertionError as exc:
        RESULTS.append({"case": name, "status": "FAIL", "error": str(exc)})
    except Exception as exc:  # noqa: BLE001
        RESULTS.append(
            {"case": name, "status": "ERROR", "error": f"{type(exc).__name__}: {exc}", "tb": traceback.format_exc()[-600:]}
        )
    else:
        RESULTS.append({"case": name, "status": "PASS"})


BASE_SPEC = {
    "vcc": 5.0,
    "v_bias": 2.5,
    "open_loop_gain_db": 80.0,
    "gbw_hz": 1.0e6,
    "feedback_beta": 0.1,
    "miller_cap_pf": 0.02,
    "second_pole_hz": 5.0e6,
}
NOMINAL_SAMPLES = [0.4 * ((i % 20) / 20.0 - 0.5) for i in range(40)]


def engine(**kwargs) -> AnalogFeedbackStabilizerSS:
    kwargs.setdefault("mode", "SIL_MOCK")
    kwargs.setdefault("skill_log_path", ROOT / ".test_skills.jsonl")
    return AnalogFeedbackStabilizerSS(**kwargs)


# --------------------------------------------------------------------------
# Gate 1 -- deterministic golden invariants
# --------------------------------------------------------------------------
def golden_nominal() -> None:
    out = engine().run(BASE_SPEC, NOMINAL_SAMPLES)
    r = out["result"]
    # two-pole math: dominant pole = GBW/A0 = 100 Hz, UGBW ~ 100 kHz
    check("golden.dominant_pole_100hz", abs(r["dominant_pole_hz"] - 100.0) < 0.5, r["dominant_pole_hz"])
    check("golden.unity_gain_near_100khz", 90_000 < r["unity_gain_hz"] < 110_000, r["unity_gain_hz"])
    check("golden.closed_loop_gain_10", abs(r["closed_loop_gain"] - 9.99) < 0.05, r["closed_loop_gain"])
    check("golden.no_spurious_damping", r["damping_applied"] == 1.0, r["damping_reasons"])
    check("golden.no_clipping", r["clipping_events"] == 0, r["clipping_events"])
    check("golden.zdr_three_passes", out["zdr"]["passes"] == 3, out["zdr"]["passes"])
    check("golden.zdr_zero_residual", out["zdr"]["verified_zero"] is True and out["zdr"]["residual_mb"] == 0.0, out["zdr"])
    check("golden.vram_not_fabricated", out["vram"]["measured"] is False and out["vram"]["used_gb"] is None, out["vram"])
    check("golden.distilled_has_no_pii", "path" not in out["distilled_rule"] and "user" not in out["distilled_rule"], sorted(out["distilled_rule"]))


def low_pm_triggers_damping() -> None:
    spec = dict(BASE_SPEC, second_pole_hz=20_000.0)
    r = engine().run(spec, NOMINAL_SAMPLES)["result"]
    check("pm.low_margin_detected", r["phase_margin_deg"] < 45.0, r["phase_margin_deg"])
    check("pm.damping_1_35", r["damping_applied"] == 1.35, r["damping_applied"])
    check("pm.reason_present", any("PM" in s for s in r["damping_reasons"]), r["damping_reasons"])


def clipping_is_real() -> None:
    samples = [10.0, -10.0, 3.0, -3.0]
    out = engine().run(BASE_SPEC, samples)
    r = out["result"]
    check("clip.events_counted", r["clipping_events"] >= 2, r["clipping_events"])
    check(
        "clip.output_within_rails",
        all(0.0 <= v <= 5.0 for v in r["output_samples"]),
        r["output_samples"],
    )
    check("clip.q_warning_independent", r["q_point_warning"] in (True, False), r["q_point_warning"])


def damping_reduces_overdrive() -> None:
    spec = dict(BASE_SPEC, second_pole_hz=20_000.0)
    r = engine().run(spec, [6.0, -6.0])["result"]
    check("damp.applied", r["damping_applied"] == 1.35, r["damping_applied"])
    # compressed magnitude must not exceed the un-damped wanted swing
    wanted = r["closed_loop_gain"] * 6.0
    check(
        "damp.compressed_below_raw",
        all(abs(v - 2.5) <= wanted + 1e-9 for v in r["output_samples"]),
        {"wanted": wanted, "out": r["output_samples"]},
    )


def q_point_near_rail() -> None:
    spec = dict(BASE_SPEC, v_bias=0.2)
    r = engine().run(spec, [0.01, -0.01])["result"]
    check("qpoint.warning_true", r["q_point_warning"] is True, r["q_point_margin_v"])
    check("qpoint.margin_reported", r["q_point_margin_v"] == 0.2, r["q_point_margin_v"])


def zdr_tamper_detected() -> None:
    vault = ZdrVault()
    buf = vault.allocate(64)
    buf[:] = b"\x11" * 64
    report = vault.wipe({"probe": True}, passes=3)
    check("zdr.audit_clean_after_wipe", vault.scan_residual() == 0 and report.verified_zero, report.as_dict())
    buf[7] = 0xAA  # simulate an un-wiped residue
    check("zdr.tamper_is_detected", vault.scan_residual() == 1, vault.scan_residual())
    check("zdr.pass_count_honest", report.passes == 3, report.passes)


# --------------------------------------------------------------------------
# Gate 2 -- black box chaos
# --------------------------------------------------------------------------
def chaos_rejections() -> None:
    bad_specs = [
        (dict(BASE_SPEC, vcc=float("nan")), "nan_vcc"),
        (dict(BASE_SPEC, gbw_hz=float("inf")), "inf_gbw"),
        ({k: v for k, v in BASE_SPEC.items() if k != "vcc"}, "missing_key"),
        (dict(BASE_SPEC, feedback_beta=0.0), "beta_zero"),
        (dict(BASE_SPEC, feedback_beta=1.5), "beta_over_one"),
        (dict(BASE_SPEC, vcc=0.0), "vcc_zero"),
        (dict(BASE_SPEC, v_bias=5.0), "bias_on_rail"),
        (dict(BASE_SPEC, miller_cap_pf=-1.0), "negative_miller"),
    ]
    for spec, label in bad_specs:
        raised = False
        try:
            engine().run(spec, NOMINAL_SAMPLES)
        except AnalogSpecError:
            raised = True
        check(f"chaos.spec_rejects_{label}", raised, label)

    # bool must never pass a numeric gate
    raised = False
    try:
        engine().run(dict(BASE_SPEC, vcc=True), NOMINAL_SAMPLES)
    except AnalogSpecError:
        raised = True
    check("chaos.bool_vcc_rejected", raised, "bool")

    # NaN / bool samples must be rejected
    for bad_samples, label in (([1.0, float("nan")], "nan"), ([1.0, True], "bool")):
        raised = False
        try:
            engine().run(BASE_SPEC, bad_samples)
        except ValueError:
            raised = True
        check(f"chaos.sample_rejects_{label}", raised, label)


def chaos_hil_requires_source() -> None:
    raised = False
    try:
        engine(mode="HIL_PHYSICAL").run(BASE_SPEC, samples=None)
    except AnalogHilError:
        raised = True
    check("hil.no_source_rejected", raised, "AnalogHilError")

    out = engine(mode="HIL_PHYSICAL").run(
        BASE_SPEC, samples=None, measurement_source=lambda: [0.1, -0.1, 0.05]
    )
    check("hil.real_source_accepted", out["result"]["mode"] == "HIL_PHYSICAL", out["result"]["mode"])


def chaos_sensor_conditioner() -> None:
    cond = Sensor0To5VConditioner(alpha=0.3, deadband_v=0.01)
    rep = cond.condition_stream([512, 515, 509, 540, 1025], input_is_adc_counts=True, baseline_v=2.5)
    d = rep.as_dict()
    check("sensor.adc_1025_counted", d["adc_overflow_events"] == 1, d["adc_overflow_events"])
    check("sensor.out_of_range_total", d["out_of_range_events"] == 1, d["out_of_range_events"])
    check("sensor.clamped_to_rail", max(d["conditioned_volts_0_5v"]) <= 5.0, d["conditioned_volts_0_5v"])

    rail = cond.condition_stream([5.4, -0.2], input_is_adc_counts=False)
    check("sensor.rail_overflow_counted", rail.as_dict()["rail_overflow_events"] == 2, rail.as_dict()["rail_overflow_events"])

    for bad, label in (([1.0, float("nan")], "nan"), ([1.0, True], "bool")):
        raised = False
        try:
            cond.condition_stream(bad)
        except ValueError:
            raised = True
        check(f"sensor.rejects_{label}", raised, label)

    for kwargs, label in (
        ({"alpha": 0.0}, "alpha_zero"),
        ({"alpha": 1.5}, "alpha_over_one"),
        ({"adc_resolution_bits": 4}, "bits_too_low"),
        ({"deadband_v": -1.0}, "negative_deadband"),
    ):
        raised = False
        try:
            Sensor0To5VConditioner(**kwargs)
        except ValueError:
            raised = True
        check(f"sensor.config_rejects_{label}", raised, label)


def main() -> int:
    cases = [
        ("golden_nominal", golden_nominal),
        ("low_pm_triggers_damping", low_pm_triggers_damping),
        ("clipping_is_real", clipping_is_real),
        ("damping_reduces_overdrive", damping_reduces_overdrive),
        ("q_point_near_rail", q_point_near_rail),
        ("zdr_tamper_detected", zdr_tamper_detected),
        ("chaos_rejections", chaos_rejections),
        ("chaos_hil_requires_source", chaos_hil_requires_source),
        ("chaos_sensor_conditioner", chaos_sensor_conditioner),
    ]
    for name, fn in cases:
        run_case(name, fn)

    checks = [r for r in RESULTS if "check" in r]
    failed = [r for r in RESULTS if r.get("status") in ("FAIL", "ERROR") or (("check" in r) and not r["pass"])]
    summary = {
        "module": "MOD_ANALOG_FEEDBACK_STABILIZER_V2_SS",
        "gate": "Gate1+Gate2",
        "checks": len(checks),
        "passed": sum(1 for r in checks if r["pass"]),
        "cases": len(cases),
        "failed": len(failed),
        "verdict": "PASS" if not failed and len(checks) >= 25 else "FAIL",
    }
    print(json.dumps({"summary": summary, "results": RESULTS}, indent=2, ensure_ascii=False))
    return 0 if summary["verdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())

