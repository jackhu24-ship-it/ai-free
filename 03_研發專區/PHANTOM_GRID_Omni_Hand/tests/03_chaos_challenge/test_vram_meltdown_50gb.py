# -*- coding: utf-8 -*-
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "08_Audit_and_Safety"))
from vram_memory_circuit_breaker import VRAMMemoryCircuitBreaker, MeltdownException

def test_vram_circuit_breaker():
    breaker = VRAMMemoryCircuitBreaker(limit_gb=50.0)
    assert breaker.verify_resource_headroom(42.5) is True
    
    try:
        breaker.verify_resource_headroom(52.8)
        raise AssertionError("50GB 熔斷未生效！")
    except MeltdownException:
        pass
