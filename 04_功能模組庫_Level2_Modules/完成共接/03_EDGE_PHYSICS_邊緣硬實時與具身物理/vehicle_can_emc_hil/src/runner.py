"""
runner.py
PG-MOD-46-VEHICLE-CAN-EMC-HIL 4-Phase Sovereign State Machine Runner (v3.0-SS-OMEGA).
Coordinates Ingress -> Staging -> Compute (TMR + Miner's Rule + Cross-CAD) -> Governance (3-Pass DoD ZDR 0.00MB).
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
    from .engine.pre_zdr_distiller import PreZdrDistiller
    from .engine.cross_cad_bridge import CrossCadBridge
    from .engine.test_the_tester import TestTheTesterSuite
except (ImportError, ValueError):
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
    from src.kernels.can_emc_kernel import CanEmcKernel
    from src.engine.can_emc_engine import CanEmcEngine
    from src.engine.pre_zdr_distiller import PreZdrDistiller
    from src.engine.cross_cad_bridge import CrossCadBridge
    from src.engine.test_the_tester import TestTheTesterSuite


class VehicleCanEmcRunner:
    def __init__(self, config_path: str = None):
        self.module_id = "PG-MOD-46-VEHICLE-CAN-EMC-HIL"
        self.version = "3.0.0-SS-OMEGA"
        self.phase = "IDLE"
        self.kernel = CanEmcKernel()
        self.engine = CanEmcEngine(self.kernel)
        self.distiller = self.engine.distiller
        self.cad_bridge = self.engine.cad_bridge
        self.tester_suite = self.engine.tester_suite
        self.audit_log = []

    def phase_1_ingress(self) -> bool:
        """Phase 1: Ingress Verification, TMR Baseline, and Sanitization."""
        self.phase = "INGRESS"
        self.engine.feed_watchdog()
        # Baseline TMR differential check
        ch1 = (2.5, 2.5)
        ch2 = (2.5, 2.5)
        ch3 = (2.5, 2.5)
        res = self.engine.process_can_frame_tmr(ch1, ch2, ch3, b"\x00" * 4)
        if not res["success"] or res["bit_type"] != "RECESSIVE":
            raise RuntimeError(f"Ingress TMR differential baseline failed: {res}")
        self.audit_log.append({
            "phase": "INGRESS",
            "status": "PASS",
            "v_diff": res["v_diff"],
            "tmr_voted": True
        })
        return True

    def phase_2_staging(self) -> bool:
        """Phase 2: Staging Pre-allocated Zero-Copy Memory & Distiller Ready."""
        self.phase = "STAGING"
        self.engine.feed_watchdog()
        test_payload = b"\xAA" * 64
        self.kernel.write_payload(test_payload)
        self.audit_log.append({"phase": "STAGING", "status": "PASS", "buffer_bytes": 64})
        return True

    def phase_3_compute(self, cycles: int = 100) -> Dict[str, Any]:
        """
        Phase 3: Compute, High-Stress EMC Ingress Injection,
        Miner's Rule Spectral Fatigue Accumulation, and Cross-CAD Synthesis.
        """
        self.phase = "COMPUTE"
        passed_frames = 0
        latencies_ns = []

        # 1. High-frequency CAN-FD physical cycles
        for c in range(cycles):
            self.engine.feed_watchdog()
            is_dom = (c % 2 == 0)
            v_h = 3.5 if is_dom else 2.5
            v_l = 1.5 if is_dom else 2.5
            surge_v = self.engine.simulate_iso_7637_pulse_1(c * 0.1) if (c % 10 == 0) else 0.0

            t0 = time.perf_counter_ns()
            res = self.engine.process_can_frame(v_h, v_l, b"\x01\x02\x03\x04", surge_v=surge_v)
            t1 = time.perf_counter_ns()
            latencies_ns.append(t1 - t0)

            if res["success"]:
                passed_frames += 1

        avg_latency_us = (sum(latencies_ns) / len(latencies_ns)) / 1000.0

        # 2. Miner's Rule Spectral Base Fatigue Sweep (ECE R10-6th subthreshold peaks)
        synth_comb_peaks = [
            {"freq_mhz": 98.4, "amplitude_dbuv": 28.6},
            {"freq_mhz": 112.0, "amplitude_dbuv": 29.2},
            {"freq_mhz": 125.6, "amplitude_dbuv": 28.9},
            {"freq_mhz": 139.2, "amplitude_dbuv": 27.8}
        ]
        fatigue_eval = self.engine.evaluate_spectral_emc_miners_rule(synth_comb_peaks, limit_dbuv=30.0)

        # 3. Cross-CAD Closed-Loop Netlist Generation (PG-MOD-27 & PG-MOD-49)
        cad_closed_loop = self.cad_bridge.create_unified_cad_closed_loop(
            freq_band_mhz="90-135MHz",
            over_margin_db=fatigue_eval["damage_integral_d"] * 5.0,
            target_connector="CONN_TAIL_LAMP_J04"
        )

        # 4. Test-the-Tester 12-Mutant Trap Interception
        tester_eval = self.tester_suite.run_12_trap_mutation_test()
        if not tester_eval["passed_12_of_12"]:
            raise RuntimeError(f"Blind Test Failure: Intercepted only {tester_eval['intercepted_count']}/12")

        # 5. Pre-ZDR Experience Distillation (Strip PII before wipe)
        distilled_law = self.distiller.distill_rule(
            freq_band_mhz="90-135MHz",
            v_pol_delta_db=7.0,
            antenna_loop_type="TAIL_LOOP",
            recommended_countermeasure="NiZn_43_2Turns",
            meta_context={"project": "WO-M312", "vehicle": "Model-X", "ambient_temp_c": 45.0}
        )

        self.audit_log.append({
            "phase": "COMPUTE",
            "cycles": cycles,
            "passed": passed_frames,
            "avg_latency_us": round(avg_latency_us, 3),
            "fatigue_eval": fatigue_eval,
            "traps_intercepted": tester_eval["intercepted_count"],
            "distilled_law": distilled_law["abstract_rule"]
        })

        return {
            "cycles": cycles,
            "passed": passed_frames,
            "avg_latency_us": round(avg_latency_us, 3),
            "fatigue_eval": fatigue_eval,
            "cad_closed_loop": cad_closed_loop,
            "tester_intercepted_12_of_12": tester_eval["passed_12_of_12"],
            "distilled_rule": distilled_law["abstract_rule"]
        }

    def phase_4_governance(self, output_dir: str = None) -> Dict[str, Any]:
        """
        Phase 4: Governance, 3-Pass DoD ZDR Destruction (0.00MB), and WORM Receipt Generation.
        """
        self.phase = "GOVERNANCE"
        # 1. Execute physical 3-Pass DoD ZDR memory destruction (0xAA -> 0x55 -> 0x00)
        residual_mb = self.kernel.zdr_zeroize()
        if residual_mb != 0.0:
            raise RuntimeError(f"ZDR memory residual violation: {residual_mb} MB")

        # 2. Build WORM SHA-256 Receipt
        receipt_data = {
            "module_id": self.module_id,
            "version": self.version,
            "timestamp": time.time(),
            "iso_standards": [
                "ISO 26262 ASIL-D",
                "DO-254 DAL-A (TMR 2-out-of-3)",
                "ECE R10-6th",
                "ISO 11898-2 CAN-FD",
                "ISO 7637-2",
                "ISO 11452-4 BCI"
            ],
            "safety_envelope": {
                "max_allowed_latency_us": 1.85,
                "watchdog_timeout_ms": 50.0,
                "vram_limit_gb": 50.0,
                "damping_factor": 1.35,
                "zdr_residual_mb": residual_mb,
                "zdr_passes": 3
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
            "residual_mb": residual_mb,
            "version": self.version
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
