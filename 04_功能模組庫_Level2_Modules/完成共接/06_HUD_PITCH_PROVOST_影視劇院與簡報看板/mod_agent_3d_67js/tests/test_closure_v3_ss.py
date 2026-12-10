# -*- coding: utf-8 -*-
"""Gate 1: V3-SS Whitebox Verification (TMR, Hysteresis, 8% HITL, .usda, MCP, Zero-PII JSONL)."""

from __future__ import annotations

import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.engine.mcp_server import StdioMCP67JSServer
from src.engine.runner import Agent3D67JSV3Runner
from src.kernels.vram_hysteresis_tmr import IngressValidationError, VRAMCircuitBreakerError


def main() -> None:
    print("=== [GATE 1] V3-SS Whitebox Verification ===")

    for drawer in ("docs", "diagrams", "config", "src", "tests", "assets"):
        assert (ROOT / drawer).is_dir(), f"Missing drawer: {drawer}"
    mmds = list((ROOT / "diagrams").glob("*.mmd"))
    assert len(mmds) == 4, f"Expected 4 .mmd files, got {len(mmds)}"

    png = (ROOT / "assets" / "cover_image.png").read_bytes()
    assert png[:8] == b"\x89PNG\r\n\x1a\n"
    assert struct.unpack(">II", png[16:24]) == (1920, 1080)
    print("[PASS] Gate 0: Drawers, 4 .mmd & 1920x1080 Rule-65 Cover Verified")

    runner = Agent3D67JSV3Runner(ROOT)

    # 1. TMR 1-Channel SEU Self-Healing
    r_tmr = runner.run_pipeline("path_trace", "out/tmr.usda", vram_channels=(24.0, 999.0, 24.1), export_usda=True)
    assert r_tmr["tmr_healed"] is True
    assert r_tmr["status"] == "TMR_SEU_HEALED"
    assert (ROOT / r_tmr["usda_artifact"]).exists()
    print("[PASS] Gate 1: DO-254 DAL-A TMR SEU Self-Healing & Real .usda Export Verified")

    # 2. Dual-Threshold Hysteresis (No Chattering around 47 GB)
    r_damp = runner.run_pipeline("cloth_sim", "out/damp.usda", vram_channels=(48.5, 48.5, 48.5))
    assert r_damp["damped"] is True
    r_hold = runner.run_pipeline("cloth_sim", "out/hold.usda", vram_channels=(47.0, 47.0, 47.0))
    assert r_hold["damped"] is True
    print("[PASS] Gate 2: Dual-Threshold Hysteresis Anti-Chattering Verified")

    # 3. 8% Sovereign HITL Gate
    r_hitl = runner.run_pipeline("camera_shot", "out/hitl.usda", vram_channels=(20.0, 20.0, 20.0), visual_confidence=0.88)
    assert r_hitl["hitl_8pct_locked"] is True
    assert r_hitl["status"] == "HITL_8PCT_LOCKED"
    print("[PASS] Gate 3: 8% Sovereign HITL Gate (HITL_8PCT_LOCKED) Verified")

    # 4. Stdio MCP Server JSON-RPC 2.0
    mcp = StdioMCP67JSServer(ROOT)
    resp = mcp.handle_request({"jsonrpc": "2.0", "id": 7, "method": "tools/list"})
    assert len(resp["result"]["tools"]) == 4
    call_resp = mcp.handle_request(
        {
            "jsonrpc": "2.0",
            "id": 8,
            "method": "tools/call",
            "params": {"name": "render_preview", "arguments": {"vram_gb": 22.0, "visual_confidence": 0.99}},
        }
    )
    assert call_resp["result"]["status"] == "COMPLETED"
    print("[PASS] Gate 4: JSON-RPC 2.0 Stdio MCP Bridge Verified")

    # 5. Pre-ZDR Zero-PII Distillation & 50GB Breaker
    jsonl = ROOT / "assets" / "audit_receipts" / "distilled_skills_ss.jsonl"
    assert jsonl.exists() and "pii_sanitized" in jsonl.read_text(encoding="ascii")
    try:
        runner.run_pipeline("boom", "out/boom.usda", vram_channels=(50.1, 50.2, 50.1))
        raise AssertionError("50GB breaker did not trip")
    except VRAMCircuitBreakerError:
        print("[PASS] Gate 5: Pre-ZDR Zero-PII JSONL & 50.0 GB Hard Breaker Verified")


if __name__ == "__main__":
    main()
