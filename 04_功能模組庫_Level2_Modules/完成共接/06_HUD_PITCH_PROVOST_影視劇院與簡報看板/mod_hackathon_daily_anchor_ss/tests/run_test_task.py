"""Gate 2: Black-Box Chaos & Stress Test for PG-MOD-86."""

from __future__ import annotations

import sys
import time
import tracemalloc
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.engine.runner import HackathonDailyAnchorRunner


MESSY_CONTESTS = [
    """
    https://devpost.com/hackathons/alexa-ring-2027
    !!! REGISTER NOW !!! Sponsors: Amazon Alexa+, Ring Camera, Fire TV
    Track: Smart Home & Elderly Care
    Deadline: March 30, 2027
    Criteria: Impact 45% | Innovation 35% | Presentation 20%
    Use multi-agent voice + edge computer vision sensor alerts for daily life.
    """,
    """
    2027 台灣防詐與生活 AI 黑客松
    截止日：2027/05/01
    主題：語音通話防詐、合約法務文件解析與個資隱私保護
    評分標準：實用性 50%、安全性 30%、現場展示 20%
    """,
    """
    Random noisy Discord dump @everyone check pins
    we need an IoT thermal sensor safety monitor for old home appliances
    zero cloud leak required
    """,
]


def run_chaos_stress() -> None:
    runner = HackathonDailyAnchorRunner()

    # 1. Empty input must fail fast
    try:
        runner.run("   \n\t  ")
        raise AssertionError("Empty input should raise ValueError")
    except ValueError:
        pass

    # 2. Messy real-world contests
    for idx, blob in enumerate(MESSY_CONTESTS, 1):
        out = runner.run(blob)
        assert len(out["recommended_daily_scenes"]) >= 3, f"Case {idx} < 3 scenes"
        assert all(c["anti_theory_passed"] for c in out["recommended_daily_scenes"])
        assert out["zdr_audit"]["residual_mb"] == 0.0

    # 3. 1,000-iteration throughput & memory stability check
    tracemalloc.start()
    mem_before = tracemalloc.get_traced_memory()[0]
    t0 = time.perf_counter()
    for i in range(1000):
        res = runner.run(MESSY_CONTESTS[i % len(MESSY_CONTESTS)])
        assert res["zdr_audit"]["verified_zero"] is True
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    mem_after = tracemalloc.get_traced_memory()[0]
    tracemalloc.stop()

    delta_kb = (mem_after - mem_before) / 1024.0
    avg_ms = elapsed_ms / 1000.0
    assert delta_kb < 512.0, f"Memory delta too high: {delta_kb:.2f} KB"

    # 4. Test-the-Tester: 12 Adversarial Theory-Overload Traps
    twelve_traps = [
        "Autonomous SRE Kubernetes Telemetry Hub for Alexa+",
        "Deterministic ASIL-D Microkernel Mutex Guard on Ring",
        "Zero-Trust ZDR VRAM Orchestrator for PDF Legal Audits",
        "Idempotent Backpressure State Machine for Multi-Agent Workflows",
        "FPGA ASIC Hardware Telemetry Bridge for Fire TV",
        "Distributed Consensus Kernel for Voice Call Routing",
        "Multi-Tier Microservice Orchestrator for Camera Streams",
        "Low-Latency Deterministic SRE Agent for Vultr Cloud",
        "Kernel-Level ZDR Memory Sanitizer for Healthcare PDFs",
        "Automated Kubernetes Telemetry & Mutex Watchdog",
        "ASIC-Accelerated State Machine for Ring Computer Vision",
        "Enterprise SRE Backpressure Hub for Bee Wearables",
    ]
    assert len(twelve_traps) == 12
    for idx, trap in enumerate(twelve_traps, 1):
        out = runner.run(trap)
        assert out["input_theory_trap_detected"] is True, f"Trap {idx} missed jargon!"
        assert all(c["anti_theory_passed"] for c in out["recommended_daily_scenes"])
        assert len(out["downstream_handoff"]["MOD_74_MACRO_COMPACTOR"]["three_box_architecture"]) <= 3
        assert out["zdr_audit"]["residual_mb"] == 0.0

    print(
        f"GATE_2_BLACKBOX_CHAOS_V3: PASS | 12/12 Theory Traps Caught | "
        f"1000 runs in {elapsed_ms:.1f} ms (avg {avg_ms:.3f} ms/run) | "
        f"mem_delta={delta_kb:.2f} KB | ZDR=0.00 MB"
    )


if __name__ == "__main__":
    run_chaos_stress()
