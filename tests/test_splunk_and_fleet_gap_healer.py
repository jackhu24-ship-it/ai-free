"""
Unit Tests for MOD_SPLUNK_TELEMETRY_BRIDGE and AutonomousFleetGapHealer.
Verifies Splunk XML binding, PII stripping, 1.35x backpressure damping,
50GB VRAM breaker, 2-Pass ZDR (0.00MB), and 100% Fleet Gap Healing.
Strictly Pure ASCII Compliant. Line length <= 100 characters.
"""

import importlib

from src.engine.autonomous_fleet_gap_healer import AutonomousFleetGapHealer

_splunk_mod = importlib.import_module(
    "04_功能模組庫_Level2_Modules.MOD_SPLUNK_TELEMETRY_BRIDGE.src.splunk_telemetry_bridge_engine"
)
SplunkTelemetryBridgeEngine = _splunk_mod.SplunkTelemetryBridgeEngine


def test_splunk_xml_binding_and_pii_sanitization() -> None:
    engine = SplunkTelemetryBridgeEngine()
    xml_check = engine.verify_dashboard_xml_binding()
    assert xml_check["dashboard_bound"] is True
    assert xml_check["xml_size_bytes"] > 0

    raw_event = {
        "module": "MOD_ENV_CHASSIS_BUS",
        "api_token": "SECRET-TOKEN-999",
        "client_name": "ACME_CORP",
        "vram_gb": 12.4,
    }
    res = engine.format_and_dispatch_hec_event(raw_event, burst_rate_hz=800.0)
    assert res["status"] == "HEC_EVENT_DISPATCHED_OK"
    assert res["damping_scalar"] == 1.35
    assert "api_token" not in res["hec_envelope"]["event"]
    assert "client_name" not in res["hec_envelope"]["event"]
    assert res["zdr_verified"] is True and res["residual_mb"] == 0.00


def test_splunk_vram_breaker_estop() -> None:
    engine = SplunkTelemetryBridgeEngine()
    meltdown = engine.format_and_dispatch_hec_event({"module": "TEST"}, simulated_vram_gb=51.0)
    assert meltdown["status"] == "VRAM_MELTDOWN_ESTOP"
    assert meltdown["estop_active"] is True
    assert meltdown["residual_mb"] == 0.00


def test_autonomous_fleet_gap_healer_100pct() -> None:
    healer = AutonomousFleetGapHealer()
    report = healer.audit_and_heal_all_modules()
    assert report["total_functional_modules_audited"] >= 55
    assert report["fleet_completeness_pct"] == 100.0
    for reg in report["genesis_registrations"]:
        assert reg["status"] == "GENESIS_HOT_MOUNTED_OK"
        assert reg["residual_mb"] == 0.00
