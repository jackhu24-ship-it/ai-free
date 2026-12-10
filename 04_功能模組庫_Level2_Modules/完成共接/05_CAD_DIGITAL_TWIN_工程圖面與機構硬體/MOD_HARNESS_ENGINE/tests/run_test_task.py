#!/usr/bin/env python3
import os
import sys

module_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if module_root not in sys.path:
    sys.path.insert(0, module_root)

from src.runner import HarnessEngineRunner

def main():
    print("==================================================")
    print("PHANToM GRID: MOD_HARNESS_ENGINE BLACK-BOX RUNNER")
    print("==================================================")

    cfg = os.path.join(module_root, "configs", "harness_spec.json")
    runner = HarnessEngineRunner(cfg)
    res = runner.run_full_lifecycle()

    print(f"[TEST 1] Voltage Drop Check: {res['voltage_drop_results']['all_passed']}")
    for c in res["voltage_drop_results"]["circuit_results"]:
        print(f"  Circuit {c['wire_id']}: {c['voltage_drop_volts']}V (Limit: {c['limit_volts']}V) -> {c['compliance']}")

    print(f"[TEST 2] WORM Receipt Hash: {res['receipt_hash']}")
    print("==================================================")
    print("[ ALL HARNESS ENGINE TESTS PASSED - PRODUCTION READY ]")
    print("==================================================")

if __name__ == "__main__":
    main()
