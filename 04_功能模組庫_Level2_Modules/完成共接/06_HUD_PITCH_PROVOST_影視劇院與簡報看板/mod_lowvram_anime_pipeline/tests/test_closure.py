"""PG-MOD-104 Gate 1 (Whitebox Closure) & Gate 2 (1,000-Round Chaos Stress Test)."""

from __future__ import annotations

import statistics
import sys
from pathlib import Path

MODULE_ROOT = Path(__file__).resolve().parents[1]
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

from src.engine.pipeline_runner import run_pipeline
from src.kernels.anime_pipeline_kernel import (
    HardwareProfile,
    INGRESS_CEILING_US,
    evaluate_ingress,
    scrub_buffer_zdr,
)


def test_gate1_whitebox_closure() -> None:
    spec_path = MODULE_ROOT / "docs" / "SPEC_LOWVRAM_ANIME_PIPELINE.md"
    assert spec_path.exists(), "Spec file missing"
    spec_text = spec_path.read_text(encoding="ascii")
    assert spec_text.count("```mermaid") == 4, "Must contain 4 Mermaid charts"

    # Warm-path ingress check (warm up once, then measure 100 calls)
    evaluate_ingress(HardwareProfile.WIN_6GB_VRAM, 4.0, 0.50, "Hero scene", True)
    latencies = [
        evaluate_ingress(HardwareProfile.WIN_6GB_VRAM, 4.0, 0.50, "Hero scene", True).ingress_us
        for _ in range(100)
    ]
    p50_us = statistics.median(latencies)
    assert p50_us <= INGRESS_CEILING_US, f"Ingress P50 {p50_us:.4f} us > {INGRESS_CEILING_US} us"

    # End-to-end 3-stage dry-run
    res = run_pipeline(
        script_lines=["Scene 1 hero", "Scene 2 pan", "Scene 3 outro"],
        profile=HardwareProfile.WIN_6GB_VRAM,
        active_vram_gb=4.5,
        load_ratio=0.75,
        zero_cjk_mode=True,
    )
    assert res["status"] == "PASS"
    assert res["damped"] is True
    assert res["damping_factor"] == 1.35
    assert res["stage1_keyframes"] == 3
    assert res["stage3_assembly"]["audio_lufs"] == -14.0  # type: ignore[index]
    assert res["zdr_residual_mb"] == 0.0
    assert res["paid_cloud_usd"] == 0.0

    # 50.0 GB VRAM hard fuse
    fuse_res = run_pipeline(["Scene 1"], profile=HardwareProfile.WIN_8GB_VRAM, active_vram_gb=50.5)
    assert fuse_res["status"] == "BLOCKED"
    assert "VRAM_HARD_FUSE" in str(fuse_res["reason"])
    assert fuse_res["zdr_residual_mb"] == 0.0

    # 0% CJK leak guard
    cjk_res = run_pipeline(["中文測試字幕"], profile=HardwareProfile.MAC_8GB_UNIFIED, zero_cjk_mode=True)
    assert cjk_res["status"] == "BLOCKED"
    assert "CJK_LEAK" in str(cjk_res["reason"])

    print(f"[PASS] Gate 1 Whitebox Closure: P50={p50_us:.4f} us <= {INGRESS_CEILING_US} us | ZDR=0.00 MB | {res['worm_receipt']}")


def test_gate2_chaos_1000() -> None:
    latencies = []
    blocked_vram = 0
    blocked_cjk = 0
    passed = 0

    for i in range(1000):
        if i % 10 == 0:
            r = evaluate_ingress(HardwareProfile.WIN_8GB_VRAM, 52.0, 0.90, "ok", True)
            assert not r.allowed
            blocked_vram += 1
        elif i % 10 == 1:
            r = evaluate_ingress(HardwareProfile.MAC_16GB_UNIFIED, 8.0, 0.50, "中文", True)
            assert not r.allowed
            blocked_cjk += 1
        else:
            prof = list(HardwareProfile)[i % len(HardwareProfile)]
            r = evaluate_ingress(prof, 4.0, 0.60 + (i % 3) * 0.1, "English prompt", True)
            assert r.allowed
            passed += 1
        latencies.append(r.ingress_us)

    residual_mb, worm_id = scrub_buffer_zdr(8192)
    assert residual_mb == 0.0
    p50_us = statistics.median(latencies)
    print(f"[PASS] Gate 2 Chaos 1000/1000: passed={passed} vram_blocked={blocked_vram} cjk_blocked={blocked_cjk} P50={p50_us:.4f} us ZDR={residual_mb:.2f} MB {worm_id}")


if __name__ == "__main__":
    test_gate1_whitebox_closure()
    test_gate2_chaos_1000()
