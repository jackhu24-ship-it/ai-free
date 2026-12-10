import os
import sys

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, BASE_DIR)

from src.runner import OmniContestCreativeRunner, DAMPING_FACTOR

def test_all_ss_grade_gates():
    assert DAMPING_FACTOR == 1.35
    for folder in ["docs", "diagrams"]:
        full_dir = os.path.join(BASE_DIR, folder)
        for fname in os.listdir(full_dir):
            assert fname.isascii(), f"Non-ASCII filename: {fname}"

    runner = OmniContestCreativeRunner()
    try:
        runner.run("Meta VR Start 2026", simulated_vram_gb=51.5)
        assert False, "Failed VRAM meltdown check"
    except MemoryError:
        pass

    contests = [
        "Kiroween 2026",
        "Meta VR Start 2026",
        "AWS CDS Agentic AI",
        "GitLab Transcend",
        "PayPal AI Hackathon",
        "OpenCV AI 2026",
        "AMD AI League",
        "DeveloperWeek 2027"
    ]
    for c in contests:
        res = runner.run(c, simulated_vram_gb=14.2)
        assert res["receipt"]["tier"] == "SS-GRADE-SOVEREIGN"
        assert res["receipt"]["title_safe_box_ratio"] == 0.80
        assert res["receipt"]["zdr_wipe_status"] == "VERIFIED_0xAA_TO_0x00"
        assert res["deliverables"]["pitch_deck_pdf_spec"]["hero_h1_pt"] == 56
        assert res["deliverables"]["pitch_deck_pdf_spec"]["page_count"] == 10
        assert res["deliverables"]["business_plan_pdf_spec"]["page_count"] == 12

    print("ALL_SS_GRADE_SOVEREIGN_GATES_PASSED")

if __name__ == "__main__":
    test_all_ss_grade_gates()
