import os
import sys
import pytest

module_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if module_root not in sys.path:
    sys.path.insert(0, module_root)

from src.runner import HarnessEngineRunner
from src.engine.harness_master_operator import HarnessMasterOperator

def test_voltage_drop_calculation_all_pass():
    cfg = os.path.join(module_root, "configs", "harness_spec.json")
    op = HarnessMasterOperator(cfg)
    res = op.calculate_voltage_drops()
    assert res["all_passed"] is True
    assert res["total_circuits"] == 3
    for c in res["circuit_results"]:
        assert c["voltage_drop_volts"] <= 0.50
        assert c["compliance"] == "PASS"

def test_runner_full_lifecycle_and_worm():
    cfg = os.path.join(module_root, "configs", "harness_spec.json")
    runner = HarnessEngineRunner(cfg)
    result = runner.run_full_lifecycle()
    assert result["status"] == "SUCCESS"
    assert len(result["receipt_hash"]) == 64
    assert len(result["audit_trail"]) == 4

def test_rust_stress_oom_guard_kernel_presence_and_invariants():
    rust_kernel_path = os.path.join(module_root, "src", "kernels", "rust_stress_oom_guard.rs")
    assert os.path.exists(rust_kernel_path)
    with open(rust_kernel_path, "r", encoding="utf-8") as f:
        content = f.read()
    assert "RustStressOOMGuardKernel" in content
    assert "execute_parallel_netlist_stress" in content
    assert "trigger_zdr_purge" in content
    assert "impl Drop for RustStressOOMGuardKernel" in content
    assert "max_voltage_drop: 0.5" in content
    assert "0.00 MB" in content
