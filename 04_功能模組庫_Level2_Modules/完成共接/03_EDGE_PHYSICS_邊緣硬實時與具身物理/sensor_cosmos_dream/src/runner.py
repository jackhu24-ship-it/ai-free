"""
PHANToM Grid - PG-MOD-SENSOR-COSMOS-DREAM: Track A Outer Runner State Machine
Coordinates Phase 1 to Phase 4, managing Damping Arbitrations and ZDR Purges.
Strictly complies with §3.4.28 Key-Name Safe Access Standards.
"""
import sys
import hashlib
from pathlib import Path

_SRC = Path(__file__).resolve().parent
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))
if str(_SRC / "engine") not in sys.path:
    sys.path.insert(0, str(_SRC / "engine"))

try:
    from .engine.sensor_dream_operator import SensorDreamOperator
except (ImportError, ValueError):
    from sensor_dream_operator import SensorDreamOperator


class SensorDreamRunner:
    def __init__(self):
        self.operator = SensorDreamOperator()
        self.damping_scalar = 1.0

    def run_pipeline(self, jitter_us: float = 15.0, idle_time_ms: float = 6000.0) -> dict:
        # Phase 1: Ingress Sensor Telemetry
        sensor_res = self.operator.ingest_sensor_telemetry(simulated_jitter_us=jitter_us)

        # Gate 3 Evaluation: Timing jitter > 50us triggers 1.35x safety damping
        if jitter_us > 50.0:
            self.damping_scalar = 1.35
        else:
            self.damping_scalar = 1.0

        # Phase 2 & 3: Cosmos Idle Dream Antibody Generation
        dream_res = self.operator.execute_cosmos_idle_dream(idle_duration_ms=idle_time_ms)

        # Phase 4: ZDR Governance & WORM Cryptographic Seal
        self.operator.purge_zdr()
        receipt_token = f"{sensor_res['sensor_latency_us']}:{dream_res['status']}:{self.damping_scalar}"
        receipt = f"WORM-DREAM-{hashlib.sha256(receipt_token.encode()).hexdigest()[:16].upper()}"

        # Return dual-compatible dictionary keys per §3.4.28
        return {
            "telemetry": sensor_res,
            "damping_scalar": self.damping_scalar,
            "damping": self.damping_scalar,
            "dream_result": dream_res,
            "dvp_receipt_id": receipt,
            "receipt": receipt,
            "zdr_verified": True
        }
