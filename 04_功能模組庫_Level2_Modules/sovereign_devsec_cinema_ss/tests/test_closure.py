# -*- coding: utf-8 -*-
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.runner import SovereignDevSecCinemaRunner

def main() -> int:
    ledger = ROOT / "assets" / "audit_receipts" / "distilled_skills_ss.jsonl"
    if ledger.exists():
        ledger.unlink()
    runner = SovereignDevSecCinemaRunner(
        hardware_mode="SIL_MOCK",
        receipt_dir=ROOT / "assets" / "audit_receipts",
        skill_ledger_path=ledger,
    )

    # 1. Ingress Latency <= 1.85 us
    latencies = []
    for _ in range(300):
        t0 = time.perf_counter_ns()
        runner._phase1_ingress({"data_payload": "CLEAN_ADVISORY_JSON"})
        latencies.append((time.perf_counter_ns() - t0) / 1000.0)
    p50_us = round(statistics.median(latencies), 4)
    assert p50_us <= 1.85, f"Ingress latency {p50_us}us > 1.85us"

    # 2. TMR Anti-SEU Majority Voter & ASIL-D FMEDA
    r_tmr = runner.execute({
        "data_payload": "ADVISORY_SCAN_OK",
        "vram_channels_gb": (18.5, 18.5, 99.9),
        "confidence": 0.99,
    })
    assert r_tmr["tmr_seu_corrected"] is True and r_tmr["damping_scalar"] == 1.35
    assert r_tmr["fmeda"]["spfm_pct"] >= 99.0 and r_tmr["fmeda"]["pmhf_fit"] < 10.0

    # 3. 50GB VRAM Breaker & 8% Sovereign Commander Gate
    r_vram = runner.execute({"data_payload": "HEAVY_RENDER", "vram_channels_gb": (52.4, 52.4, 52.4)})
    assert r_vram["verdict"] == "TRIP_50GB_BREAKER" and r_vram["vram_breaker_tripped"] is True

    r_hitl = runner.execute({"data_payload": "MERGE_PLAN", "self_merge_requested": True})
    assert r_hitl["verdict"] == "HITL_APPROVAL_REQUIRED" and r_hitl["commander_gate_locked"] is True

    # 4. 3-Pass DoD ZDR (0.00 MB) & Rule-65 Deliverables Check
    assert r_tmr["zdr_verified"] is True and r_tmr["zdr_residual_mb"] == 0.00
    assert (ROOT / "assets" / "cover_image.png").exists()
    assert (ROOT / "templates_vault" / "sovereign_cinema_60fps.html").exists()
    assert (ROOT / "docs" / "SPEC_42_SOVEREIGN_DEVSEC_CINEMA.md").exists()

    print(f"[GATE 1 CLOSURE PASS] P50={p50_us}us | TMR=OK | 50GB_Fuse=OK | HITL=OK | 3-Pass_ZDR=0.00MB")
    return 0

if __name__ == "__main__":
    sys.exit(main())
