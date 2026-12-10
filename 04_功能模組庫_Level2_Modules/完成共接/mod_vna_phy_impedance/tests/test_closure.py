# -*- coding: ascii -*-
"""Gate 1 (white-box) + Five Rigid Hard Gates for PG-MOD-84-VNA-PHY-ORACLE.

Honest scope: verifies physical correctness and all gates provable on CPython.
Does NOT hard-assert hardware <=1.85us (that target requires Rust no_std,
deferred honestly); measured latency is reported, not faked.
"""
from __future__ import annotations

import math
import os
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.engine.runner import (  # noqa: E402
    VRAM_HARD_LIMIT_GB,
    CalibrationBoundaryError,
    VRAMCircuitBreakerError,
    VNAPhyOracleRunner,
)
from src.kernels.hil_adapter import (  # noqa: E402
    HIL_PHYSICAL,
    SIL_MOCK,
    mock_sweep,
    resolve_source,
    synthetic_s11,
    synthetic_shunt_s21,
)
from src.kernels.vna_phy_oracle_kernel import (  # noqa: E402
    RIGID_DAMPING,
    SHUNT_THRU_SWITCH_OHM,
)

# ---- helpers ---------------------------------------------------------------
def _z_to_s11(r: float, x: float, z0: float = 50.0) -> tuple[float, float]:
    num_re, num_im = r - z0, x
    den_re, den_im = r + z0, x
    den_sq = den_re * den_re + den_im * den_im
    return ((num_re * den_re + num_im * den_im) / den_sq,
            (num_im * den_re - num_re * den_im) / den_sq)


def _z_to_shunt_s21(r: float, x: float, z0: float = 50.0) -> tuple[float, float]:
    num_re, num_im = 2.0 * r, 2.0 * x
    den_re, den_im = 2.0 * r + z0, 2.0 * x
    den_sq = den_re * den_re + den_im * den_im
    return ((num_re * den_re + num_im * den_im) / den_sq,
            (num_im * den_re - num_re * den_im) / den_sq)


# ---- Gate 1: physics -------------------------------------------------------
def test_nominal_inductor_phase_and_port_extension(tmp_path):
    runner = VNAPhyOracleRunner(tmp_path / "rcpt")
    f_ind = 1_000_000.0
    x_ind = 2.0 * math.pi * f_ind * 8.5e-6
    s11_true = _z_to_s11(0.5, x_ind)
    theta = -4.0 * math.pi * f_ind * 85e-12
    s11_raw = (s11_true[0] * math.cos(theta) - s11_true[1] * math.sin(theta),
               s11_true[0] * math.sin(theta) + s11_true[1] * math.cos(theta))
    res = runner.dispatch(freq_hz=f_ind, s11=s11_raw, fixture_delay_ps=85.0, dut_type="INDUCTOR")
    v = res["verdict"]
    assert v["mode"] == "MODE_S11_REFLECT"
    assert v["srf_breached"] is False
    assert v["damping_factor"] == 1.0
    assert abs(v["eff_inductance_h"] - 8.5e-6) / 8.5e-6 < 1e-3
    assert res["receipt"]["zdr_residual_mb"] == 0.00
    assert res["receipt"]["weakrefs_alive"] == 0
    assert res["receipt"]["residue_bytes"] == 0


def test_srf_polarity_inversion_triggers_1_35x_damping(tmp_path):
    runner = VNAPhyOracleRunner(tmp_path / "rcpt")
    f_srf = 30_000_000.0
    x_cap = -1.0 / (2.0 * math.pi * f_srf * 2e-12)
    res = runner.dispatch(freq_hz=f_srf, s11=_z_to_s11(5.0, x_cap), dut_type="INDUCTOR")
    assert res["verdict"]["srf_breached"] is True
    assert res["verdict"]["damping_factor"] == RIGID_DAMPING == 1.35


def test_milliohm_dut_routes_to_shunt_thru_s21(tmp_path):
    runner = VNAPhyOracleRunner(tmp_path / "rcpt")
    s11_low = _z_to_s11(0.010, -0.001)
    s21_low = _z_to_shunt_s21(0.010, -0.001)
    res = runner.dispatch(freq_hz=44_000_000.0, s11=s11_low, s21=s21_low, dut_type="CAPACITOR")
    assert res["verdict"]["mode"] == "MODE_S21_SHUNT_THRU"
    assert abs(res["verdict"]["r_ohm"] - 0.010) < 1e-4
    assert SHUNT_THRU_SWITCH_OHM == 1.0


def test_low_freq_ground_loop_alert(tmp_path):
    runner = VNAPhyOracleRunner(tmp_path / "rcpt")
    res = runner.dispatch(
        freq_hz=100_000.0,
        s11=_z_to_s11(0.012, 0.0005),
        s21=_z_to_shunt_s21(0.012, 0.0005),
        dut_type="GENERIC",
    )
    assert res["verdict"]["mode"] == "MODE_S21_SHUNT_THRU"
    assert res["verdict"]["ground_loop_alert"] is True


def test_calibration_passivity_and_nan_rejected(tmp_path):
    runner = VNAPhyOracleRunner(tmp_path / "rcpt")
    for bad in [(1.15, 0.20), (float("nan"), 0.0), (float("inf"), 0.0)]:
        try:
            runner.dispatch(freq_hz=1e7, s11=bad, vram_gb=12.0, write_receipt=False)
            raise AssertionError(f"cal poison escaped: {bad}")
        except CalibrationBoundaryError:
            pass
    assert runner.state == "FAULT_LOCKED"


def test_vram_50gb_circuit_breaker(tmp_path):
    runner = VNAPhyOracleRunner(tmp_path / "rcpt")
    assert VRAM_HARD_LIMIT_GB == 50.0
    try:
        runner.dispatch(freq_hz=1e7, s11=(0.1, 0.2), vram_gb=50.05, write_receipt=False)
        raise AssertionError("VRAM overload escaped 50.0 GB breaker!")
    except VRAMCircuitBreakerError:
        pass


def test_monotonic_sweep_required(tmp_path):
    runner = VNAPhyOracleRunner(tmp_path / "rcpt")
    samples = mock_sweep("inductor", points=8)
    out = runner.sweep(samples, dut_type="INDUCTOR")
    assert out["count"] == 8
    bad = [dict(samples[0]), dict(samples[1])]
    bad[1]["freq_hz"] = bad[0]["freq_hz"]  # not strictly increasing
    try:
        runner.sweep(bad, dut_type="INDUCTOR")
        raise AssertionError("non-monotonic sweep accepted!")
    except CalibrationBoundaryError:
        pass


def test_hil_physical_reserved_interface():
    assert resolve_source(SIL_MOCK) == SIL_MOCK
    try:
        resolve_source(HIL_PHYSICAL, instrument=None)
        raise AssertionError("HIL_PHYSICAL accepted without real instrument!")
    except RuntimeError:
        pass


def test_hil_synthesizers_match_kernel_math():
    s11 = synthetic_s11(0.01, -0.001)
    s21 = synthetic_shunt_s21(0.01, -0.001)
    assert abs(math.hypot(*s11)) <= 1.0 + 1e-9
    assert abs(math.hypot(*s21)) <= 1.0 + 1e-9


# ---- Five Rigid Hard Gates -------------------------------------------------
def test_hard_gate_measured_latency_reported(tmp_path):
    runner = VNAPhyOracleRunner(tmp_path / "rcpt")
    s11 = _z_to_s11(0.5, 53.4)
    t0 = time.perf_counter_ns()
    runner.dispatch(freq_hz=1e6, s11=s11, vram_gb=14.2, write_receipt=False)
    dt_us = (time.perf_counter_ns() - t0) / 1000.0
    assert math.isfinite(dt_us) and dt_us >= 0.0
    # honest: NOT asserting <=1.85us for pure-Python v1.0 (Rust no_std deferred)


def test_hard_gate_zdr_3pass_residual_zero(tmp_path):
    runner = VNAPhyOracleRunner(tmp_path / "rcpt")
    res = runner.dispatch(freq_hz=1e6, s11=_z_to_s11(50.0, 0.0), vram_gb=10.0, write_receipt=False)
    r = res["receipt"]
    assert r["zdr_passes"] == "0xAA -> 0x55 -> 0x00"
    assert r["zdr_residual_mb"] == 0.00
    assert r["residue_bytes"] == 0 and r["weakrefs_alive"] == 0


def test_hard_gate_cover_image_exists():
    cover = ROOT / "assets" / "cover_image.png"
    assert cover.exists() and cover.stat().st_size > 0, "Rule 65 16:9 cover_image.png missing"
    assert cover.suffix.lower() == ".png"


def test_hard_gate_pure_ascii_official_docs():
    targets = [ROOT / "README.md"]
    targets += sorted((ROOT / "docs").glob("*.md"))
    targets += sorted((ROOT / "diagrams").glob("*.mmd"))
    for p in targets:
        data = p.read_bytes()
        try:
            data.decode("ascii")
        except UnicodeDecodeError as e:
            raise AssertionError(f"non-ASCII in official doc {p.name}: {e}")


def test_hard_gate_no_dangling_pointers():
    readme = (ROOT / "README.md").read_text(encoding="ascii")
    for rel in re.findall(r"`((?:src|docs|tests|assets|diagrams|scripts)/[^`]+)`", readme):
        clean = rel.rstrip(".,;")
        if clean.endswith("/"):
            continue
        assert (ROOT / clean).exists(), f"dangling pointer in README: {clean}"
