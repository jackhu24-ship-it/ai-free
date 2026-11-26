"""
PHANToM Grid - MOD_73_PITCH_ENGINE: run_test_task
黑盒端到端任務驗收腳本
"""
import sys
from pathlib import Path

MODULE_ROOT = Path(__file__).resolve().parent.parent
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

from src.runner import PitchRunner
from src.engine.pitch_synthesizer import PitchSynthesizer

def main():
    print("[*] Executing Step 4 Black-Box E2E Task Verification for MOD_73_PITCH_ENGINE...")
    runner = PitchRunner(project_name="Aria_Titan_E2E_Pitch", target_seconds=240.0)
    synthesizer = PitchSynthesizer(project_name="Aria_Titan_E2E_Pitch")

    meta = {
        "problem_statement": "Extreme latency in multi-agent financial consensus",
        "target_persona": "Institutional Quant Traders",
        "revenue_model": "Volume-based fee 0.05% + Sovereign Node License",
        "demo_summary": "Sub-millisecond settlement live demo"
    }

    # 1. Nominal flow
    assert runner._phase1_ingress(meta), "Ingress failed"
    runner._phase2_staging("Greetings judges, welcome to the real-time pitch..." * 15)
    ok, msg = runner._phase3_compute(words_per_minute=220)
    assert ok, "Compute failed"
    receipt = runner._phase4_governance()
    assert receipt["status"] == "PRODUCTION_READY", "Governance failed"
    print(f"  [SUCCESS] Nominal Verification: {receipt['receipt_id']}")

    # 2. Slide structure check
    slides = synthesizer.build_slide_deck_spec(meta)
    assert len(slides) == 8, f"Expected 8 slides, got {len(slides)}"
    print(f"  [SUCCESS] 8-Slide Deck verified.")

    # 3. Q&A Defense Matrix
    qna = synthesizer.build_qna_defense_matrix()
    assert len(qna) >= 3, "Insufficient Q&A defense coverage"
    print(f"  [SUCCESS] Q&A Defense Matrix verified ({len(qna)} pairs).")

    print("\n========================================================")
    print("[ ALL TASKS PASSED - MOD_73 PRODUCTION READY ]")
    print("========================================================")

if __name__ == "__main__":
    main()
