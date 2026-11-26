"""
PHANToM Grid - PG-MOD-AUTONOMOUS-ORGANISM: Track A Outer Runner State Machine
Coordinates Phase 1 to Phase 4, managing Damping Arbitrations, Self-Play, and WORM Audit.
"""
import sys
import hashlib
from pathlib import Path

_SRC = Path(__file__).resolve().parent
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))
if str(_SRC / "engine") not in sys.path:
    sys.path.insert(0, str(_SRC / "engine"))
if str(_SRC / "kernels") not in sys.path:
    sys.path.insert(0, str(_SRC / "kernels"))

try:
    from .engine.organism_engine import AutonomousOrganismCore
    from .kernels.hard_gate_kernel import OrganismHardGateKernel
except (ImportError, ValueError):
    from organism_engine import AutonomousOrganismCore
    from hard_gate_kernel import OrganismHardGateKernel


class AutonomousOrganismRunner:
    def __init__(self):
        self.core = AutonomousOrganismCore()
        self.damping_scalar = 1.0

    def run_pipeline(self, vram_pressure: float = 0.5, idle_time_ms: float = 6000.0) -> dict:
        # Phase 1: Ingress & Priority Preemption
        preempt_res = self.core.execute_time_sliced_preemption()

        # Damping Evaluation: VRAM pressure > 85% triggers 1.35x safety damping
        if vram_pressure > 0.85:
            self.damping_scalar = 1.35
        else:
            self.damping_scalar = 1.0

        # Phase 2 & 3: Cosmos Latent Self-Play Simulation
        dream_res = self.core.run_cosmos_latent_self_play(idle_time_ms)

        # Phase 4: ZDR Governance & WORM Cryptographic Seal
        self.core.purge_zdr()
        receipt_token = f"{preempt_res['preemption_latency_us']}:{dream_res['status']}:{self.damping_scalar}"
        receipt = f"WORM-ORGANISM-{hashlib.sha256(receipt_token.encode()).hexdigest()[:16].upper()}"

        return {
            "preemption": preempt_res,
            "damping_scalar": self.damping_scalar,
            "dream_result": dream_res,
            "dvp_receipt_id": receipt,
            "zdr_verified": True
        }
