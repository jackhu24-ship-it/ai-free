# -*- coding: utf-8 -*-
"""Gate 1: PoE V3-SS Whitebox Verification (25kOhm PD, 120W Shedding, VLAN Isolation, TMR, Hysteresis, ZDR)."""

from __future__ import annotations

import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.engine.mcp_server import StdioMCPPoESentinelServer
from src.engine.runner import PoENetSentinelV3Runner
from src.kernels.deterministic_zdr_kernel import VRAMCircuitBreakerError
from src.kernels.poe_topology_arbitrator import PoESafetyError


def main() -> None:
    print("=== [GATE 1] PoE V3-SS Whitebox Verification ===")

    png = (ROOT / "assets" / "cover_image.png").read_bytes()
    assert png[:8] == b"\x89PNG\r\n\x1a\n"
    assert struct.unpack(">II", png[16:24]) == (1920, 1080)
    assert len(list((ROOT / "diagrams").glob("*.mmd"))) == 4
    print("[PASS] Gate 0: Drawers, 4 .mmd & 1920x1080 Rule-65 Cover Verified")

    runner = PoENetSentinelV3Runner(ROOT)

    # 1. TMR SEU Self-Healing + >=80% Budget Shedding + 92m 100Mbps Rate Degrade + .usda
    r1 = runner.run_pipeline("out/rack.usda", vram_channels=(22.0, 888.0, 22.1), export_usda=True)
    assert r1["tmr_healed"] is True
    assert r1["budget_damped"] is True
    assert r1["rate_degraded_ports"] == 1
    assert (ROOT / r1["usda_artifact"]).exists()
    print("[PASS] Gate 1: TMR SEU Heal, 120W Budget 1.35x Shedding, >85m Rate Guard & .usda Verified")

    # 2. 25kOhm Non-PoE Protection & Camera->Host VLAN Isolation Gate
    for bad_ports in (
        [{"port_id": "LAPTOP_NIC", "pd_kohm": 1.2, "cable_m": 10.0, "requested_w": 15.4, "vlan": "HOST_VLAN_10"}],
        [{"port_id": "ROGUE_CAM", "pd_kohm": 25.0, "cable_m": 20.0, "requested_w": 15.4, "vlan": "CAMERA_VLAN_20", "bridge_to_host_internet": True}],
        [{"port_id": "LONG_CAT5", "pd_kohm": 25.0, "cable_m": 125.0, "requested_w": 15.4, "vlan": "CAMERA_VLAN_20"}],
    ):
        try:
            runner.run_pipeline("out/bad.usda", ports=bad_ports, write_receipt=False)
            raise AssertionError("Expected PoESafetyError")
        except PoESafetyError:
            pass
    print("[PASS] Gate 2: 25kOhm Signature Gate, <=100m Cable Limit & Camera VLAN Isolation Verified")

    # 3. Dual-Threshold Hysteresis & 8% HITL Gate
    r_damp = runner.run_pipeline("out/d1.usda", vram_channels=(48.4, 48.4, 48.4), write_receipt=False)
    assert r_damp["damped"] is True
    r_hold = runner.run_pipeline("out/d2.usda", vram_channels=(46.8, 46.8, 46.8), write_receipt=False)
    assert r_hold["damped"] is True
    r_hitl = runner.run_pipeline("out/hitl.usda", topology_confidence=0.85)
    assert r_hitl["status"] == "HITL_8PCT_LOCKED"
    print("[PASS] Gate 3: Dual-Threshold Hysteresis & 8% HITL Gate Verified")

    # 4. Stdio MCP Bridge & Zero-IP/MAC Pre-ZDR JSONL + 50GB Breaker
    mcp = StdioMCPPoESentinelServer(ROOT)
    assert len(mcp.handle_request({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})["result"]["tools"]) == 4
    jsonl_txt = (ROOT / "assets" / "audit_receipts" / "distilled_skills_ss.jsonl").read_text(encoding="ascii")
    assert "192.168." not in jsonl_txt and "[REDACTED_IP]" in jsonl_txt and "[REDACTED_MAC]" in jsonl_txt
    try:
        runner.run_pipeline("out/boom.usda", vram_channels=(50.2, 50.1, 50.3), write_receipt=False)
        raise AssertionError("Expected VRAMCircuitBreakerError")
    except VRAMCircuitBreakerError:
        print("[PASS] Gate 4: Stdio MCP, Zero-IP/MAC Pre-ZDR Scrub & 50.0 GB Breaker Verified")


if __name__ == "__main__":
    main()
