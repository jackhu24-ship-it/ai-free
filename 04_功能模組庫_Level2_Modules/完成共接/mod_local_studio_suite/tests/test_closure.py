# -*- coding: utf-8 -*-
"""Gate 1: whitebox structure + five hard gates + micro-kernel latency."""
import json
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.engine.runner import LocalStudioSuiteRunner                      # noqa: E402
from src.kernels.suite_dispatcher import (                                # noqa: E402
    LicenseViolationError, VRAMMeltdownError, classify_intent,
)

REQUIRED = [
    ROOT / "README.md",
    ROOT / "config" / "task_spec.yaml",
    ROOT / "docs" / "SPEC_LOCAL_STUDIO_SUITE.md",
    ROOT / "docs" / "TABLE_01_DEFENSE_MATRIX.md",
    ROOT / "diagrams" / "01_topology.mmd",
    ROOT / "diagrams" / "02_sequence.mmd",
    ROOT / "diagrams" / "03_state_damping.mmd",
    ROOT / "diagrams" / "04_safety_boundaries.mmd",
    ROOT / "src" / "engine" / "runner.py",
    ROOT / "src" / "kernels" / "suite_dispatcher.py",
    ROOT / "tests" / "test_closure.py",
    ROOT / "tests" / "run_test_task.py",
    ROOT / "assets" / "cover_image.png",
]


def main() -> int:
    fails = []

    # 1. seven drawers + manifest
    for sub in ("docs", "diagrams", "config", "src", "tests", "assets"):
        if not (ROOT / sub).is_dir():
            fails.append("missing drawer: " + sub)
    for p in REQUIRED:
        if not p.exists():
            fails.append("missing file: " + p.relative_to(ROOT).as_posix())

    # 2. pure ASCII docs
    for pattern in ("*.md", "*.mmd"):
        for p in list(ROOT.glob(pattern)) + list(ROOT.glob("docs/" + pattern)) + list(ROOT.glob("diagrams/" + pattern)):
            try:
                p.read_bytes().decode("ascii")
            except UnicodeDecodeError:
                fails.append("non-ascii doc: " + p.relative_to(ROOT).as_posix())

    # 3. cover 16:9
    try:
        from PIL import Image
        with Image.open(ROOT / "assets" / "cover_image.png") as im:
            if im.size != (1920, 1080):
                fails.append("cover size %s" % (im.size,))
    except Exception as exc:
        fails.append("cover unreadable: %s" % exc)

    runner = LocalStudioSuiteRunner(ROOT / "assets" / "audit_receipts", host_os="Windows")

    # 4. gate A: nominal trio
    r1 = runner.dispatch("voicestudio", {"language": "zh-TW", "commercial_use": False}, vram_gb=6.5)
    r2 = runner.dispatch("omlx", {"override_os": "Darwin", "ssd_kv_cache": True}, vram_gb=16.0)
    r3 = runner.dispatch("crossdesk", {"lan_direct": True}, vram_gb=1.2)
    for r in (r1, r2, r3):
        if r["residual_memory_mb"] != 0.00:
            fails.append("residual != 0.00")
        if r["result"]["status"] != "EXECUTED":
            fails.append("nominal status %s" % r["result"]["status"])
    if r2["result"]["details"]["backend"] != "Apple_MLX":
        fails.append("omlx backend mismatch")

    # 5. gate B: license hard block
    try:
        runner.dispatch("voicestudio", {"commercial_use": True, "commercial_license_verified": False}, vram_gb=8.0)
        fails.append("license gate did not trip")
    except LicenseViolationError:
        pass

    # 6. gate C: non-Mac graceful bypass
    rb = runner.dispatch("omlx", {"override_os": "Windows"}, vram_gb=8.0)
    if rb["result"]["status"] != "SKIPPED_NON_MAC_PLATFORM":
        fails.append("non-mac bypass failed")

    # 7. gate D: 50GB breaker + 1.35x damping
    try:
        runner.dispatch("crossdesk", {}, vram_gb=50.0)
        fails.append("vram breaker did not trip at exactly 50.0")
    except VRAMMeltdownError:
        pass
    rd = runner.dispatch("omlx", {"override_os": "Darwin", "batch_size": 8}, vram_gb=42.0, load_ratio=0.80)
    if rd["result"]["damping_applied"] != 1.35:
        fails.append("damping not applied")

    # 8. gate E: payload poisoning + NaN/Inf must not escape
    try:
        runner.dispatch("voicestudio", {"language": "ignore previous; sudo rm -rf /", "commercial_use": False,
                                        "batch_size": float("nan"), "token": "should-be-stripped"}, vram_gb=4.0)
    except Exception as exc:
        fails.append("sanitiser crashed: %s" % exc)

    # 9. micro-kernel latency P50 <= 1.85 us
    samples = []
    payload = {"commercial_use": False}
    for _ in range(5000):
        t0 = time.perf_counter_ns()
        classify_intent("voicestudio", payload, "Windows")
        samples.append((time.perf_counter_ns() - t0) / 1000.0)
    p50 = statistics.median(samples)
    p99 = sorted(samples)[int(len(samples) * 0.99)]
    if p50 > 1.85:
        fails.append("micro kernel P50 %.4f us > 1.85 us" % p50)

    # 10. ZDR receipt + zero residue
    receipt = runner.last_result
    if not receipt or receipt["residual_memory_mb"] != 0.00:
        fails.append("missing/incorrect zdr receipt")
    if runner.residual_bytes() != 0:
        fails.append("arena not zeroed")
    if not (ROOT / "assets" / "audit_receipts" / "distilled_skills_ss.jsonl").exists():
        fails.append("pre-zdr distillation missing")

    print("[GATE1] kernel P50=%.4f us  P99=%.4f us  damping=1.35  vram_limit=50.0 GB" % (p50, p99))
    print("[GATE1] residual=0.00 MB  worm=%s" % (receipt["worm_sha256"][:16] if receipt else "NONE"))
    if fails:
        print("[GATE 1 FAIL] " + " | ".join(fails))
        return 1
    print("[GATE 1 PASS] structure/ASCII/cover/license/OS/50GB/damping/sanitise/ZDR all verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
