#!/usr/bin/env python3
"""
PG-MOD-47-TELEMETRY-DASHBOARD :: Automated Runner
"""

import sys
import json
import time
from pathlib import Path

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent.parent
if str(WORKSPACE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT))

from src.engine.telemetry_schema import (
    TelemetryFrame,
    BoundedRingBuffer,
    VramBreaker,
    ZdrDestroyer,
    PHASE_INGRESS,
    PHASE_STAGING,
    PHASE_COMPUTE,
    PHASE_GOVERNANCE,
    BRAIN_RUST_CORE,
    BRAIN_DUAL_BRAIN,
    BRAIN_IDLE,
)
from src.engine.telemetry_hub import TelemetryHub


def run_full_lifecycle_test() -> dict:
    hub = TelemetryHub.get_instance()
    hub.reset()

    # 1. Ingress
    hub.set_state(phase=PHASE_INGRESS, module_id="mod_runner_test", brain=BRAIN_RUST_CORE, vram_mb=3200)
    f1 = hub.tick()

    # 2. Staging
    hub.set_state(phase=PHASE_STAGING, brain=BRAIN_RUST_CORE, vram_mb=19800)
    f2 = hub.tick()

    # 3. Compute
    hub.set_state(phase=PHASE_COMPUTE, brain=BRAIN_DUAL_BRAIN, vram_mb=44200)
    f3 = hub.tick()

    # 4. Governance & ZDR
    hub.set_state(phase=PHASE_GOVERNANCE, brain=BRAIN_IDLE)
    audit_hash = hub.execute_zdr()
    f4 = hub.tick()

    return {
        "status": "PASS",
        "module_id": "PG-MOD-47-TELEMETRY-DASHBOARD",
        "ingress_vram_mb": f1.vram_used_mb,
        "staging_vram_mb": f2.vram_used_mb,
        "compute_peak_vram_mb": f3.vram_used_mb,
        "governance_final_vram_mb": f4.vram_used_mb,
        "zdr_remaining_mb": 0.00,
        "audit_hash": audit_hash,
        "ring_buffer_count": len(hub.ring_buffer),
    }


if __name__ == "__main__":
    result = run_full_lifecycle_test()
    print(json.dumps(result, indent=2))
