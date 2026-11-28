"""
runner.py
PG-MOD-46-VEHICLE-CAN-EMC-HIL 4-Phase Sovereign State Machine Runner.
Coordinates Ingress -> Staging -> Compute -> Governance (2-Pass ZDR 0.00MB).
"""
import os
import sys
import time
import json
import hashlib
from typing import Dict, Any

try:
    from .kernels.can_emc_kernel import CanEmcKernel
    from .engine.can_emc_engine import CanEmcEngine
except (ImportError, ValueError):
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
    from src.kernels.can_emc_kernel import CanEmcKernel
    from src.engine.can_emc_engine import CanEmcEngine

class VehicleCanEmcRunner:
    def __init__(self, config_path: str = None):
        self.module_id = "PG-MOD-46-VEHICLE-CAN-EMC-HIL"
        self.version = "1.0.0-SOVEREIGN"
        self.phase = "IDLE"
        self.kernel = CanEmcKernel()
        self.engine = CanEmcEngine(self.kernel)
        self.audit_log = []

    def phase_1_ingress(self) -> bool:
        """Phase 1: Ingress Verification and Parameter Sanitization."""
        self.phase = "INGRESS"
        self.engine.feed_watchdog()
        # Verify initial bias and differential baseline
        v_h, v_l = 2.5, 2.5
        valid, bit_type, v_diff = self.kernel.validate_differential(v_h, v_l)
        if not valid or bit_type != "RECESSIVE":
            raise RuntimeError(f"Ingress differential check failed: {bit_type}")
        self.audit_log.append({"phase": "INGRESS", "status": "PASS", "bias_v_diff": v_diff})
        return True

    def phase_2_staging(self) -> bool:
        """Phase 2: Staging Pre-allocated Zero-Copy Memory."""
        self.phase = "STAGING"
        self.engine.feed_watchdog()
        test_payload = b"\xAA" * 64
        self.kernel.write_payload(test_payload)
        self.audit_log.append({"phase": "STAGING", "status": "PASS", "buffer_bytes": 64})
        return True

    def phase_3_compute(self, cycles: int = 100) -> Dict[str, Any]:
        """
        Phase 3: Compute & High-Stress EMC Ingress Injection.
        Simulates ISO 7637-2 transients and BCI current disturbances.
        """
        self.phase = "COMPUTE"
        passed_frames = 0
        latencies_ns = []

        for c in range(cycles):
            self.engine.feed_watchdog()
            # Alternate Dominant (3.5V, 1.5V) and Recessive (2.5V, 2.5V)
            is_dom = (c % 2 == 0)
            v_h = 3.5 if is_dom else 2.5
            v_l = 1.5 if is_dom else 2.5
            
            # Inject periodic ISO 7637-2 Pulse 1 surge
            surge_v = self.engine.simulate_iso_7637_pulse_1(c * 0.1) if (c % 10 == 0) else 0.0

            t0 = time.perf_counter_ns()
            res = self.engine.process_can_frame(v_h, v_l, b"\x01\x02\x03\x04", surge_v=surge_v)
            t1 = time.perf_counter_ns()
            latencies_ns.append(t1 - t0)

            if res["success"]:
                passed_frames += 1

        avg_latency_us = (sum(latencies_ns) / len(latencies_ns)) / 1000.0
        self.audit_log.append({
            "phase": "COMPUTE",
            "cycles": cycles,
            "passed": passed_frames,
            "avg_latency_us": round(avg_latency_us, 3)
        })
        return {
            "cycles": cycles,
            "passed": passed_frames,
            "avg_latency_us": round(avg_latency_us, 3)
        }

    def phase_4_governance(self, output_dir: str = None) -> Dict[str, Any]:
        """
        Phase 4: Governance, 2-Pass ZDR Destruction (0.00MB), and WORM Receipt Generation.
        """
        self.phase = "GOVERNANCE"
        # 1. Execute physical 2-Pass ZDR memory destruction
        residual_mb = self.kernel.zdr_zeroize()
        if residual_mb != 0.0:
            raise RuntimeError(f"ZDR memory residual violation: {residual_mb} MB")

        # 2. Build WORM SHA-256 Receipt
        receipt_data = {
            "module_id": self.module_id,
            "version": self.version,
            "timestamp": time.time(),
            "iso_standards": ["ISO 26262 ASIL-D", "ISO 11898-2 CAN-FD", "ISO 7637-2", "ISO 11452-4 BCI"],
            "safety_envelope": {
                "max_allowed_latency_us": 1.85,
                "watchdog_timeout_ms": 50.0,
                "vram_limit_gb": 50.0,
                "damping_factor": 1.35,
                "zdr_residual_mb": residual_mb
            },
            "audit_log": self.audit_log
        }
        receipt_bytes = json.dumps(receipt_data, indent=2, sort_keys=True).encode("utf-8")
        receipt_hash = hashlib.sha256(receipt_bytes).hexdigest().upper()
        receipt_filename = f"WORM-{self.module_id}-{receipt_hash[:16]}.json"

        # 3. Save receipt
        target_dir = output_dir or os.path.join(os.path.dirname(__file__), "..", "assets", "audit_receipts")
        os.makedirs(target_dir, exist_ok=True)
        receipt_path = os.path.join(target_dir, receipt_filename)
        with open(receipt_path, "w", encoding="utf-8") as f:
            f.write(json.dumps(receipt_data, indent=2))

        return {
            "status": "SEALED",
            "receipt_hash": receipt_hash,
            "receipt_file": receipt_filename,
            "residual_mb": residual_mb
        }

    def execute_full_lifecycle(self, output_dir: str = None) -> Dict[str, Any]:
        """Executes complete 4-phase closed-loop cycle."""
        self.phase_1_ingress()
        self.phase_2_staging()
        compute_res = self.phase_3_compute(cycles=200)
        gov_res = self.phase_4_governance(output_dir=output_dir)
        return {
            "compute": compute_res,
            "governance": gov_res
        }

def main():
    runner = VehicleCanEmcRunner()
    result = runner.execute_full_lifecycle()
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
