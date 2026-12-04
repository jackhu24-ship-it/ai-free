"""Gate 1: White-Box Unit & Anti-Theory Closure Tests for PG-MOD-86."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.engine.runner import HackathonDailyAnchorRunner
from src.kernels.daily_scene_translator import AntiTheoryGate, wipe_buffer_3pass_zdr


def test_anti_theory_gate_catches_jargon() -> None:
    gate = AntiTheoryGate()
    bad_title = "基於四階段狀態機與 2-Pass ZDR 的多代理治理中樞"
    bad_open = "本系統採用 Spec-First 與 50GB 顯存熔斷保護。"
    passed, violations = gate.audit_opening(bad_title, bad_open)
    assert not passed, "AntiTheoryGate failed to catch backend jargon!"
    assert len(violations) >= 3, f"Expected >=3 jargon violations, got {violations}"

    good_title = "MedGuard — 長輩用藥防呆哨兵"
    good_open = "我阿嬤昨天差點吃錯兩倍血壓藥，拍一張藥袋 1 秒幫你核對劑量。"
    passed2, violations2 = gate.audit_opening(good_title, good_open)
    assert passed2 and violations2 == [], f"Unexpected violations: {violations2}"


def test_full_four_phase_closure() -> None:
    sample = """
    DeveloperWeek 2027 Hackathon ($100k+)
    Deadline: 2027-02-15
    Track: Multimodal AI & Edge Safety
    Build with Voice, Multi-Agent, and OCR document analysis.
    Judging Criteria: Practicality 40%, Technical Depth 30%, Demo Pitch 30%
    """
    runner = HackathonDailyAnchorRunner()
    res = runner.run(sample)

    assert res["module_id"] == "PG-MOD-86-HACKATHON-DAILY-ANCHOR"
    assert res["contest_profile"]["deadline"] == "2027-02-15"
    assert res["contest_profile"]["judging_weights"]["Practicality"] == 40
    assert len(res["recommended_daily_scenes"]) >= 3
    for cand in res["recommended_daily_scenes"]:
        assert cand["anti_theory_passed"] is True, f"Jargon leaked: {cand['jargon_violations']}"

    trio = res["downstream_handoff"]
    assert len(trio["MOD_74_MACRO_COMPACTOR"]["three_box_architecture"]) <= 3
    assert res["narrative_split"] == {"pain_and_demo_pct": 70, "behind_the_hood_phantom_pct": 30}
    assert "BUILD_0_to_1" in res["build_ship_shape_loop"]
    assert res["zdr_audit"]["verified_zero"] is True
    assert res["zdr_audit"]["residual_mb"] == 0.0
    assert res["worm_receipt"].startswith("WORM-PG86-V3-")
    assert res["hitl_status"] == "AUTO_APPROVED"
    assert res["pre_zdr_distilled"]["pii_stripped"] is True
    assert "PG_MOD_32_10P_DECK" in res["downstream_handoff"]

    # 8% Commander Confidence Gate on ambiguous input
    ambiguous = runner.run("General open innovation challenge with no specific tools.")
    assert ambiguous["hitl_status"] == "HITL_APPROVAL_REQUIRED_8PCT_GATE"
    assert len(ambiguous["recommended_daily_scenes"]) >= 3


def test_zdr_buffer_wipe_genuine() -> None:
    secret = bytearray(b"SENSITIVE_HACKATHON_API_KEY_AND_RULES_12345")
    report = wipe_buffer_3pass_zdr(secret)
    assert report["verified_zero"] is True
    assert report["residual_mb"] == 0.0
    assert all(b == 0 for b in secret)


def test_vram_breaker_cover_and_pure_ascii_spec() -> None:
    # 50GB VRAM hard breaker
    runner = HackathonDailyAnchorRunner()
    tripped = False
    try:
        runner.run("Valid hackathon prompt with Voice and OCR", vram_gb=51.2)
    except MemoryError:
        tripped = True
    assert tripped, "50GB VRAM circuit breaker failed to trip!"

    # Pure ASCII check on international English spec
    spec_en = (ROOT / "docs/SPEC_EN_PURE_ASCII.md").read_text(encoding="utf-8")
    assert all(ord(ch) <= 127 for ch in spec_en), "Non-ASCII leaked in SPEC_EN_PURE_ASCII.md"

    # Rule 65 16:9 cover image check
    cover = ROOT / "assets/cover_image.png"
    assert cover.exists() and cover.stat().st_size > 1024, "Missing or invalid cover_image.png"


if __name__ == "__main__":
    test_anti_theory_gate_catches_jargon()
    test_full_four_phase_closure()
    test_zdr_buffer_wipe_genuine()
    test_vram_breaker_cover_and_pure_ascii_spec()
    print("GATE_1_WHITEBOX_CLOSURE: PASS (4/4)")
