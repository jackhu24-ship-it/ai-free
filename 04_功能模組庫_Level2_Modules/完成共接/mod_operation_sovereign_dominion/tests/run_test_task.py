#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Step 4 Blackbox E2E & Chaos Test Runner for MOD_OPERATION_SOVEREIGN_DOMINION."""
import json
import sys
from pathlib import Path

MODULE_ROOT = Path(__file__).resolve().parent.parent
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

from src.runner import OperationSovereignDominionRunner


def run_blackbox() -> None:
    runner = OperationSovereignDominionRunner()
    last_res = None
    for i in range(50):
        last_res = runner.execute_cycle({"residual_error": 0.04 + (i % 5) * 0.02, "vram_gb": 24.0})
        assert last_res["status"] == "PASS"
        assert last_res["zdr_residual_mb"] == 0.0

    for bad_vram in [45.0, 52.0]:
        caught = False
        try:
            runner.execute_cycle({"residual_error": 0.1, "vram_gb": bad_vram})
        except MemoryError:
            caught = True
        assert caught

    receipt_dir = MODULE_ROOT / "assets" / "audit_receipts"
    receipt_dir.mkdir(parents=True, exist_ok=True)
    receipt_file = receipt_dir / f"{last_res['worm_receipt']}.json"
    receipt_file.write_text(json.dumps(last_res, indent=2), encoding="utf-8")
    print(f"[STEP 4 PASS] MOD_OPERATION_SOVEREIGN_DOMINION | 50/50 PASS | Receipt={last_res['worm_receipt']}")
    print(last_res["verification_output"])


if __name__ == "__main__":
    run_blackbox()
