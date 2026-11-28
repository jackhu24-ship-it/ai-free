"""
PHANToM Grid - Gate 1 Atomic Closure Test for APEX SS
Pure ASCII Compliant.
"""
import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from tests.run_test_task import run_two_gate_sandbox_verification

if __name__ == "__main__":
    run_two_gate_sandbox_verification()
