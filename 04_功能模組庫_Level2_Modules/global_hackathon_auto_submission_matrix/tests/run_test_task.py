"""
run_test_task.py
Black-Box Continuous Chaos & Multi-Target Injection Test for PG-MOD-47-AUTO-SUBMISSION-MATRIX.
"""
import sys
import os
import time

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.engine.submission_engine import SubmissionDispatchEngine

def run_chaos_submission_test(cycles: int = 200) -> None:
    print(f"=== Starting Black-Box Tournament Submission Chaos Testing ({cycles} cycles) ===")
    engine = SubmissionDispatchEngine()

    total_submitted = 0
    clean_passed = 0
    injected_intercepted = 0

    for c in range(cycles):
        # 70% clean packages, 30% poisoned packages
        is_poisoned = (c % 3 == 0)
        
        if is_poisoned:
            pkg = {
                "title": f"Poisoned Project {c} 這是中文測試",
                "tagline": "Real-time edge physics with leaked $20,000 prize reference.",
                "description": "Standard code with key sk-1234567890abcdefghijklmnopqrstuvwxyz1234 embedded.",
                "repo_readme": "Poisoned readme",
                "pitch_script": "Poisoned script"
            }
        else:
            pkg = {
                "title": f"Sovereign Autonomous Project {c}",
                "tagline": "Real-time deterministic edge agent swarm with zero residual memory.",
                "description": "Industrial-grade autonomous system achieving microsecond latency and ASIL-D safety.",
                "repo_readme": "Standard 10 Drawers with full Hollywood demo video and technical documentation.",
                "pitch_script": "Welcome to PHANToM Grid. Invisibility is the ultimate weapon."
            }

        audit = engine.audit_submission_package(pkg)
        total_submitted += 1

        if is_poisoned:
            assert audit["passed"] is False, f"Poisoned package {c} slipped through customs!"
            injected_intercepted += 1
        else:
            assert audit["passed"] is True, f"Clean package {c} falsely rejected!"
            dispatch = engine.dispatch_devpost_submission(pkg)
            assert dispatch["http_code"] == 201
            clean_passed += 1

    print(f"Total Cycles: {total_submitted} | Clean Passed: {clean_passed} | Poisoned Intercepted: {injected_intercepted} (100% Interception Rate)")
    print("=== Black-Box Tournament Submission Chaos Test PASSED 100% ===")

if __name__ == "__main__":
    run_chaos_submission_test(cycles=200)
