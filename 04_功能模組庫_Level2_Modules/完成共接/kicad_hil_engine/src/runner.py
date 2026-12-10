"""
PHANToM Grid - PG-MOD-28-KICAD: Track A Outer Runner State Machine
Orchestrates Phase 1 to Phase 4, managing Damping Arbitrations and ZDR purges.
"""
import hashlib
from pathlib import Path
import sys

# Support direct and relative imports
try:
    from .engine.kicad_hil_operator import KiCadHILOperator
except ImportError:
    try:
        from engine.kicad_hil_operator import KiCadHILOperator
    except ImportError:
        from src.engine.kicad_hil_operator import KiCadHILOperator


class KiCadHILRunner:
    def __init__(self, spec_path: str = None):
        if spec_path is None:
            spec_path = str(Path(__file__).resolve().parent.parent / "configs" / "pcb_spec.json")
        self.operator = KiCadHILOperator(spec_path=spec_path)
        self.damping_factor = 1.0

    def run_pipeline(self, congestion_level: float = 0.5):
        # Phase 1: Ingress
        # Phase 2: Staging
        # Phase 3: Compute
        routing_result = self.operator.execute_routing_and_drc()
        if congestion_level > 0.8:
            self.damping_factor = 1.35
        else:
            self.damping_factor = 1.0

        latency_us = self.operator.benchmark_hil_can_loopback()

        # Phase 4: Governance & WORM Signature
        receipt = f"WORM-KICAD-{hashlib.sha256(str(latency_us).encode()).hexdigest()[:16].upper()}"
        return {
            "routing": routing_result,
            "latency_us": latency_us,
            "damping": self.damping_factor,
            "receipt": receipt
        }
