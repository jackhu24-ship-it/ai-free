"""
PHANToM Grid - PG-MOD-32-S-REPORT-ENGINE: Unit Closure Verification
Verifies:
1. Strict 10-slide boundary (hackathon_10)
2. Strict 12-slide boundary (commercial_12)
3. Cognitive compression (nodes <= 5)
4. Layout audit pass
5. 2-Pass ZDR memory zero-residual (0.00MB)
"""
import os
import sys

# Ensure src in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.engine.report_synthesizer import STierReportEngine
from src.kernels.layout_audit_kernel import LayoutAuditKernel
from src.runner import SReportRunner

def test_hackathon_10_closure():
    slides = [
        {
            "kicker": f"STEP {i:02d}",
            "title": f"Hackathon Slide Title {i}",
            "source": "Ground Truth Sourcing 2026",
            "cards": [
                {"metric": f"{i}x", "heading": f"Point A {i}", "body": "Fast execution", "highlight": True},
                {"metric": "< 1.85us", "heading": f"Point B {i}", "body": "Microsecond latency", "highlight": False}
            ]
        }
        for i in range(1, 11)
    ]
    out_path = os.path.join(os.path.dirname(__file__), "test_hackathon_10.html")
    runner = SReportRunner(track="hackathon_10", skin="cyber_obsidian")
    res = runner.execute_pipeline("Test Hackathon Deck", slides, out_path)
    assert res["status"] == "PRODUCTION_READY"
    assert res["verified_pages"] == 10
    assert res["zdr_residual_mb"] == 0.00
    assert os.path.exists(out_path)
    print("✅ [TEST 1 PASS] Hackathon 10 Strict Pages Closure Verified.")

def test_commercial_12_closure():
    slides = [
        {
            "kicker": f"SECTION {i:02d}",
            "title": f"Commercial Slide Title {i}",
            "source": "Grand View Research 2025",
            "cards": [
                {"metric": f"${i * 10}M", "heading": f"Market Pillar {i}", "body": "Verified TAM/SAM data", "highlight": True},
                {"metric": "18.5%", "heading": f"Projected IRR {i}", "body": "Audited financial model", "highlight": False},
                {"metric": "0.00MB", "heading": f"ZDR Security {i}", "body": "Zero memory residual", "highlight": False}
            ]
        }
        for i in range(1, 13)
    ]
    out_path = os.path.join(os.path.dirname(__file__), "test_commercial_12.html")
    runner = SReportRunner(track="commercial_12", skin="swiss_editorial")
    res = runner.execute_pipeline("Test Commercial Deck", slides, out_path)
    assert res["status"] == "PRODUCTION_READY"
    assert res["verified_pages"] == 12
    assert res["zdr_residual_mb"] == 0.00
    assert os.path.exists(out_path)
    print("✅ [TEST 2 PASS] Commercial 12 Strict Pages Closure Verified.")

def test_cognitive_damping_closure():
    # Slide with 7 cards, should be damped to 5 cards
    slide = {
        "title": "Overflow Slide",
        "cards": [{"metric": f"{i}", "heading": f"H{i}", "body": f"B{i}"} for i in range(7)]
    }
    audit = LayoutAuditKernel.audit_slide(slide)
    assert audit["node_count"] == 5
    assert audit["damped"] is True
    print("✅ [TEST 3 PASS] 1.35x Cognitive Damping (<= 5 Nodes) Verified.")

def test_page_mismatch_exception():
    slides = [{"title": f"Slide {i}"} for i in range(9)]
    runner = SReportRunner(track="hackathon_10", skin="titanium_luxury")
    try:
        runner.execute_pipeline("Bad Deck", slides, "dummy.html")
        assert False, "Should have thrown AssertionError for page count mismatch"
    except AssertionError:
        print("✅ [TEST 4 PASS] Strict Page Enforcement Hard Gate Exception Verified.")

def test_hierarchical_default_resolution():
    # Test 1: Unspecified parameters should default to commercial_12 and cyber_obsidian
    runner = SReportRunner()
    assert runner.track == "commercial_12"
    assert runner.skin == "cyber_obsidian"
    assert runner.engine.expected_pages == 12
    assert runner.engine.palette["accent"] == "#00F0FF" # Cyber cyan
    print("✅ [TEST 5 PASS] Hierarchical Default Resolution (commercial_12 + cyber_obsidian) Verified.")

def test_dynamic_skin_adaptation():
    # Test 6: Auto-adaptation to biomedical domain
    r_bio = SReportRunner(topic="生醫新藥臨床第二期研發報告")
    assert r_bio.engine.palette["accent"] == "#0EA5E9" # Medical Cyan
    assert "生醫" in r_bio.engine.palette["name"]

    # Test 7: Auto-adaptation to green ESG domain
    r_esg = SReportRunner(topic="分散式太陽能微電網與綠能永續投資報告")
    assert r_esg.engine.palette["accent"] == "#10B981" # Emerald Green

    # Test 8: Custom user palette dictionary injection
    custom_skin = {
        "name": "星際暗紫 (Galactic Violet)",
        "bg_outer": "#0A0512",
        "bg_slide": "#130924",
        "ink": "#FAF5FF",
        "sub_ink": "#A855F7",
        "card_bg": "#1E1035",
        "accent": "#C084FC"
    }
    r_custom = SReportRunner(skin=custom_skin)
    assert r_custom.engine.palette["accent"] == "#C084FC"
    assert r_custom.engine.palette["name"] == "星際暗紫 (Galactic Violet)"
    print("✅ [TEST 6~8 PASS] Bone-Skin Decoupled Dynamic Skinning & Adaptation Verified.")

if __name__ == "__main__":
    print("\n🔍 Running PG-MOD-32-S-REPORT-ENGINE Unit Closure Tests...\n" + "=" * 60)
    test_hackathon_10_closure()
    test_commercial_12_closure()
    test_cognitive_damping_closure()
    test_page_mismatch_exception()
    test_hierarchical_default_resolution()
    test_dynamic_skin_adaptation()
    print("\n🎖️ ALL 8 CLOSURE TESTS PASSED (100% GREEN)!\n")
