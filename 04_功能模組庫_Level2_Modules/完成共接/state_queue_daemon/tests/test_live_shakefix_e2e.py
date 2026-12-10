"""
PHANToM Grid - Zero-Mock Live Multi-AI ShakeFix Autonomous Relay Verification.
Runs REAL local Ollama models (phantom-coder:latest -> phantom-reviewer:latest)
across SQLite WAL Event Bus with deterministic Side-by-Side subprocess testing,
keep_alive=0 VRAM eviction, and 2-Pass ZDR 0.00MB zeroization.
Pure ASCII Compliant per Section 3.4.24.
"""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.live_shakefix_pipeline import LiveShakeFixOrchestrator


BUGGY_CODE = """def clamp_torque_nm(torque_nm: float) -> float:
    # BUG: missing 85.0 Nm upper safety ceiling
    if torque_nm < 0.0:
        return 0.0
    return torque_nm
"""

TEST_CODE = """from target_mod import clamp_torque_nm

assert clamp_torque_nm(40.0) == 40.0
assert clamp_torque_nm(-5.0) == 0.0
assert clamp_torque_nm(120.0) == 85.0, f"Expected 85.0, got {clamp_torque_nm(120.0)}"
print("ALL_TORQUE_TESTS_PASSED")
"""


def run_live_shakefix_e2e() -> None:
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = os.path.join(tmpdir, "live_shakefix.db")
        orch = LiveShakeFixOrchestrator(
            db_path=db_path,
            coder_model="phantom-coder:latest",
            reviewer_model="phantom-reviewer:latest",
        )
        orch.submit_bug_issue(
            task_id="LIVE-SHAKEFIX-001",
            buggy_code=BUGGY_CODE,
            test_code=TEST_CODE,
            issue_desc="clamp_torque_nm must cap any input above 85.0 Nm to 85.0 Nm.",
        )

        # Zero human touches: daemon automatically relays Stage 1 -> 2 -> 3 -> 4
        steps = orch.run_until_idle(max_ticks=10)
        print(f"AUTONOMOUS_RELAY_STEPS_EXECUTED={steps}")
        for entry in orch.trace_log:
            print(json.dumps(entry, ensure_ascii=True))

        assert steps == 4, f"Expected 4 autonomous relay stages, got {steps}"
        assert orch.trace_log[0]["reproduced_bug"] is True
        assert orch.trace_log[2]["before_pass"] is False
        assert orch.trace_log[2]["after_pass"] is True
        assert orch.trace_log[3]["decision"] == "AUTO_MERGED_AND_SEALED"
        assert orch.trace_log[3]["zdr_residual_mb"] == 0.00
        print("[ LIVE ZERO-MOCK MULTI-AI SHAKEFIX RELAY 100% PASS - 0 HUMAN TOUCHES ]")


if __name__ == "__main__":
    run_live_shakefix_e2e()
