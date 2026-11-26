#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys
from pathlib import Path
MODULE_ROOT = Path(__file__).resolve().parent.parent
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))
from src.runner import SynapseQuantumEntanglementRunner

def main() -> int:
    r = SynapseQuantumEntanglementRunner()
    res = r.execute_cycle({"residual_error": 0.08, "vram_gb": 28.0})
    assert res["latency_us"] <= 1.85
    assert res["damping"] <= 1.35
    assert res["zdr_residual_mb"] == 0.0
    assert res["defense_status"] == "READY"
    tripped = False
    try:
        r.execute_cycle({"residual_error": 0.08, "vram_gb": 58.0})
    except MemoryError:
        tripped = True
    assert tripped
    print(f"[STEP 3 PASS] MOD_SYNAPSE_QUANTUM_ENTANGLEMENT | Status=READY | 5/5 Tasks | Latency={res['latency_us']}us | ZDR=0.00MB")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
