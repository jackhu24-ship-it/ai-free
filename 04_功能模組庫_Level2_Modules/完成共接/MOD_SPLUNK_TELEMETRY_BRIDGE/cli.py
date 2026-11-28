#!/usr/bin/env python3
"""
PHANToM Grid - Level 4 Sovereign CLI for MOD_SPLUNK_TELEMETRY_BRIDGE.
Strictly Pure ASCII Compliant. Line length <= 100 characters.
"""

from pathlib import Path
import sys

_src_dir = Path(__file__).resolve().parent / "src"
if str(_src_dir) not in sys.path:
    sys.path.insert(0, str(_src_dir))

from splunk_telemetry_bridge_engine import SplunkTelemetryBridgeEngine  # noqa: E402


def main() -> None:
    engine = SplunkTelemetryBridgeEngine()
    xml_info = engine.verify_dashboard_xml_binding()
    res = engine.format_and_dispatch_hec_event(
        {"module": "MOD_ENV_CHASSIS_BUS", "severity": "INFO", "latency_us": 0.42}
    )
    print(f"[+] Splunk XML Dashboard Bound: {xml_info['dashboard_bound']}")
    print(f"[+] HEC Dispatch Status: {res['status']} | Receipt: {res['worm_receipt']}")


if __name__ == "__main__":
    main()
