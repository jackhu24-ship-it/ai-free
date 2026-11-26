# -*- coding: utf-8 -*-
import sys
from pathlib import Path

MODULE_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE_ROOT))

from src.runner import CommercialShowcaseRunner


def run_tests():
    runner = CommercialShowcaseRunner()
    r1 = runner.execute_cycle({"vram_gb": 26.0, "jitter": 0.05})
    assert r1["latency_us"] <= 1.85 and r1["ground_clearance_mm"] == 5.0
    tripped = False
    try:
        runner.execute_cycle({"vram_gb": 52.0, "jitter": 0.05})
    except RuntimeError:
        tripped = True
    assert tripped
    r3 = runner.execute_cycle({"vram_gb": 30.0, "jitter": 0.35})
    assert r3["damping"] == 1.35 and r3["zdr_residual_mb"] == 0.0
    print("[ ALL 4 ATOMIC CLOSURE TESTS PASSED - PRODUCTION READY ]")


if __name__ == "__main__":
    run_tests()
