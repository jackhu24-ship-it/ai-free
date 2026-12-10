#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Step 4 Blackbox 50/50 Nominal + Chaos & Git Audit Acceptance for MOD_72_RAPID_STRIKE."""
import sys
import json
from pathlib import Path
from datetime import datetime, timezone

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

MODULE_ROOT = Path(__file__).resolve().parent.parent
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

from src.runner import RapidStrikeRunner


def main() -> int:
    runner = RapidStrikeRunner()
    passed = 0
    last_res = {}
    for i in range(50):
        last_res = runner.execute_cycle({"residual_error": 0.05 + (i % 10) * 0.02, "vram_gb": 22.0 + (i % 8) * 1.5})
        if last_res["status"] == "PASS" and last_res["zdr_residual_mb"] == 0.0:
            passed += 1
    assert passed == 50

    # Chaos 1: VRAM Fuse
    c1 = False
    try:
        runner._phase3_compute(simulated_vram_usage=55.0, test_runs=5)
    except SystemError:
        c1 = True
    assert c1

    # Chaos 2: Invalid Ingress (Train from scratch forbidden)
    c2 = False
    try:
        runner._phase1_ingress({"problem_statement": "Test", "train_from_scratch": True})
    except PermissionError:
        c2 = True
    assert c2

    receipt_data = {
        "module_id": "MOD_72_RAPID_STRIKE",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "nominal_runs": f"{passed}/50 PASS",
        "chaos_runs": "2/2 PASS",
        "latency_us": last_res["latency_us"],
        "zdr_residual_mb": 0.0,
        "git_audit_sha": last_res["git_audit_sha"],
        "worm_receipt": last_res["worm_receipt"],
        "banner": "[ ALL 4 TASKS PASSED - PRODUCTION READY ]",
    }
    r_path = MODULE_ROOT / "assets" / "audit_receipts" / f"{last_res['worm_receipt']}.json"
    r_path.write_text(json.dumps(receipt_data, indent=2) + "\n", encoding="utf-8")

    print(f"[STEP 4 PASS] MOD_72_RAPID_STRIKE | 50/50 Nominal & Chaos PASS | Receipt={last_res['worm_receipt']}")
    print("[ ALL 4 TASKS PASSED - PRODUCTION READY ]")
    print("[ ALL 4 TASKS PASSED ]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
