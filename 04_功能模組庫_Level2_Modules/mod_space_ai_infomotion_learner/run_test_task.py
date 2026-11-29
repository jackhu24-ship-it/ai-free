"""
PHANToM Grid :: MOD_SPACE_AI_INFOMOTION_LEARNER_V3_SS
run_test_task.py
一鍵黑盒 9 大門禁自動化測試驗收腳本
"""

import sys
import subprocess
import os

def main():
    print("=" * 70)
    print("🚀 PHANToM Grid :: MOD_SPACE_AI_INFOMOTION_LEARNER_V3_SS (PG-MOD-82)")
    print("   Gate 1~9 Full-Dimension Blackbox Acceptance Testing (v3.0-SS-ULTIMATE)")
    print("=" * 70)

    module_dir = os.path.dirname(os.path.abspath(__file__))
    test_file = os.path.join(module_dir, "tests", "test_space_ai_infomotion_v3.py")

    cmd = [sys.executable, "-m", "pytest", test_file, "-v", "-s"]
    res = subprocess.run(cmd, cwd=module_dir)

    if res.returncode == 0:
        print("\n" + "=" * 70)
        print("🏆 [SUCCESS] ALL 9 GATES PASSED (100% GREEN)!")
        print("   ASIL-D FMEDA Passed | DO-254 DAL-A TMR Passed | ZDR 0.00MB Passed")
        print("=" * 70)
        sys.exit(0)
    else:
        print("\n" + "=" * 70)
        print("❌ [FAILURE] Blackbox Acceptance Gates Failed!")
        print("=" * 70)
        sys.exit(res.returncode)

if __name__ == "__main__":
    main()
