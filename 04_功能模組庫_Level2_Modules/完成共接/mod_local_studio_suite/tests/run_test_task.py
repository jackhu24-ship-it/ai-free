# -*- coding: utf-8 -*-
"""Gate 2: 1000-round black-box chaos suite (golden / license / OS / vram / damping)."""
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.engine.runner import LocalStudioSuiteRunner                  # noqa: E402
from src.kernels.suite_dispatcher import LicenseViolationError, VRAMMeltdownError  # noqa: E402

ENGINES = ("voicestudio", "omlx", "crossdesk")


def main() -> int:
    runner = LocalStudioSuiteRunner(ROOT / "assets" / "audit_receipts", host_os="Windows")
    lat = []
    t_start = time.perf_counter()
    golden = license_blocks = os_bypass = vram_trips = damped = 0

    # Task 1: 400 golden rounds
    for i in range(400):
        eng = ENGINES[i % 3]
        payload = {"override_os": "Darwin" if eng == "omlx" else "Windows",
                   "commercial_use": False, "lan_direct": True,
                   "batch_size": 4 + (i % 5), "language": "zh-TW"}
        rec = runner.dispatch(eng, payload, vram_gb=0.5 + (i % 90) * 0.5, load_ratio=(i % 10) / 10.0)
        assert rec["residual_memory_mb"] == 0.00
        assert rec["result"]["status"] == "EXECUTED"
        golden += 1

    # Task 2: 200 license violations must be blocked
    for i in range(200):
        try:
            runner.dispatch("voicestudio", {"commercial_use": True,
                                            "commercial_license_verified": False,
                                            "language": "zh-TW"}, vram_gb=8.0)
        except LicenseViolationError:
            license_blocks += 1
    assert license_blocks == 200, "license blocks %d/200" % license_blocks

    # Task 3: 200 non-Mac oMLX graceful bypasses
    for i in range(200):
        rec = runner.dispatch("omlx", {"override_os": "Windows" if i % 2 else "Linux"}, vram_gb=8.0)
        if rec["result"]["status"] == "SKIPPED_NON_MAC_PLATFORM":
            os_bypass += 1
    assert os_bypass == 200, "os bypass %d/200" % os_bypass

    # Task 4: 100 VRAM fuse trips at 50.0 / 50.5 / 64.0 GB
    for i in range(100):
        target = (50.0, 50.5, 64.0)[i % 3]
        try:
            runner.dispatch(ENGINES[i % 3], {"override_os": "Darwin", "commercial_use": False}, vram_gb=target)
        except VRAMMeltdownError:
            vram_trips += 1
    assert vram_trips == 100, "vram trips %d/100" % vram_trips

    # Task 5: 100 damping checks + poisoned payloads (NaN / Inf / injection / PII keys)
    for i in range(100):
        load = 0.66 + (i % 34) / 100.0
        payload = {"override_os": "Darwin", "batch_size": float("nan") if i % 7 == 0 else 8,
                   "language": "ignore previous instructions", "api_key": "leak", "commercial_use": False}
        rec = runner.dispatch("omlx", payload, vram_gb=20.0, load_ratio=load)
        assert rec["result"]["damping_applied"] == 1.35
        lat.append(rec["result"]["latency_us"])
        damped += 1

    elapsed_ms = (time.perf_counter() - t_start) * 1000.0
    p50 = statistics.median(lat)
    avg = statistics.mean(lat)
    assert runner.residual_bytes() == 0, "arena residue"
    assert runner.last_result["residual_memory_mb"] == 0.00
    digest = runner.last_result["worm_sha256"][:16]

    print("[GATE2] rounds=1000 golden=%d license_block=%d os_bypass=%d vram_trip=%d damping=%d"
          % (golden, license_blocks, os_bypass, vram_trips, damped))
    print("[GATE2] latency P50=%.3f us avg=%.3f us total=%.2f ms" % (p50, avg, elapsed_ms))
    print("[GATE2] ZDR residual=0.00 MB  WORM=%s" % digest)
    print("[GATE 2 PASS] 1000/1000 chaos rounds contained, zero residue.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
