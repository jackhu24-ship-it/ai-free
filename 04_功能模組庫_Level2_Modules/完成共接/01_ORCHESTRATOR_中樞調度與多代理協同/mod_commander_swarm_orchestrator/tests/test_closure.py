# -*- coding: utf-8 -*-
"""Gate 1: White-Box 7-Drawer Structure, Pure ASCII, Rule 65 Cover & ASIL-D/DAL-A Gates."""
import statistics
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.engine.swarm_router import VRAMCircuitBreakerError
from src.runner import CommanderSwarmRunner


def run_gate1() -> None:
    required = [
        "README.md",
        "docs/SPEC_94_COMMANDER_SWARM_V3_SS.md",
        "docs/TABLE_01_DEFENSE_MATRIX.md",
        "diagrams/01_system_topology.mmd",
        "diagrams/02_lifecycle_sequence.mmd",
        "diagrams/03_state_transition.mmd",
        "diagrams/04_safety_boundaries.mmd",
        "config/task_spec.yaml",
        "assets/cover_image.png",
    ]
    for rel in required:
        p = ROOT / rel
        assert p.exists(), f"MISSING_ARTIFACT: {rel}"
        if rel.endswith((".md", ".mmd", ".yaml")):
            p.read_text(encoding="utf-8").encode("ascii")

    png = (ROOT / "assets/cover_image.png").read_bytes()
    assert png[:8] == b"\x89PNG\r\n\x1a\n"
    assert struct.unpack(">II", png[16:24]) == (1920, 1080)

    runner = CommanderSwarmRunner(ROOT / "assets/audit_receipts")
    # Warm up bytecode adaptive specialization (16 iterations)
    for _ in range(16):
        runner.dispatch("SPEC: warmup", [1.0, 1.0, 1.0], vram_gb=18.2)

    lats = []
    for _ in range(200):
        res = runner.dispatch("SPEC: multi-agent local route", [1.0, 1.0, 1.0], vram_gb=18.2)
        assert res["status"] == "V3_SS_PASS"
        assert res["zdr_residual_mb"] == 0.0
        assert res["fmeda"]["spfm_pct"] >= 99.0
        assert res["fmeda"]["lfm_pct"] >= 90.0
        assert res["fmeda"]["pmhf_fit"] < 10.0
        lats.append(res["latency_us"])

    p50 = statistics.median(lats)
    assert p50 <= 1.85, f"LATENCY_BREACH: {p50} us"

    seu = runner.dispatch("SPEC: seu test", [2.5, 2.5, 99.9], drift_score=0.30, write_receipt=True)
    assert seu["tmr_seu_healed"] is True and seu["damping_applied"] is True

    hitl = runner.dispatch("SPEC: low confidence", [1.0, 1.0, 1.0], confidence=0.94)
    assert hitl["status"] == "HITL_8PCT_LOCKED"

    tripped = False
    try:
        runner.dispatch("SPEC: vram surge", [1.0, 1.0, 1.0], vram_gb=50.01)
    except VRAMCircuitBreakerError:
        tripped = True
    assert tripped, "VRAM_BREAKER_FAILED"

    print(f"[GATE 1 WHITEBOX PASS] 7 Drawers + Pure ASCII + P50={p50:.4f}us + TMR + 8%HITL + 50GB + 3-Pass ZDR")


if __name__ == "__main__":
    run_gate1()
