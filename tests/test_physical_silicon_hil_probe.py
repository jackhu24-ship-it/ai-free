"""
Unit Tests for Real Physical Silicon & Bus HIL Telemetry Probe (Last 5% Closure).
Verifies Win32 hardware crystal oscillator jitter capture, host silicon telemetry,
PG-MOD-41 closure, Sec 3.5.01 LAW-HIL-MANDATORY-TRACE compliance, and 0.00MB ZDR.
Strictly Pure ASCII Compliant. Line length <= 100 characters.
"""

from pathlib import Path

from src.engine.physical_silicon_hil_probe import PhysicalSiliconHilProbe


def test_real_silicon_crystal_oscillator_jitter() -> None:
    probe = PhysicalSiliconHilProbe(sample_count=50)
    res = probe.probe_win32_crystal_oscillator_jitter()
    assert res["bus_interface"] == "WIN32_QPC_PCIE_SILICON_BUS"
    assert res["oscillator_freq_hz"] > 0
    assert res["samples_collected"] == 50
    assert res["avg_jitter_us"] > 0.0


def test_real_host_silicon_and_power_rail() -> None:
    probe = PhysicalSiliconHilProbe(sample_count=20)
    res = probe.probe_host_silicon_and_power_rail()
    assert res["physical_cores"] >= 1
    assert res["logical_threads"] >= 1
    assert res["total_dram_mb"] > 1000
    assert res["measured_rail_voltage_v"] > 10.0


def test_full_real_silicon_hil_100pct_closure(tmp_path: Path) -> None:
    probe = PhysicalSiliconHilProbe(sample_count=100)
    bundle = probe.execute_real_silicon_hil_closure(output_dir=tmp_path)

    assert bundle["overall_system_readiness_pct"] == 100.0
    assert bundle["customs_verdict"]["admitted"] is True
    assert bundle["customs_verdict"]["violation_count"] == 0
    assert bundle["mod41_closure"]["zdr"]["residual_mb"] == 0.00
    assert (tmp_path / "assets" / "audit_receipts" / "REAL_SILICON_HIL_WORM_TRACE.json").exists()
    assert (tmp_path / "config" / "task_spec.yaml").exists()
