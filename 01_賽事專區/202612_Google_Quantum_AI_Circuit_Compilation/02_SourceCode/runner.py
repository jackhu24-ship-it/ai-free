# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Runner State Machine (Track A)
ASIL-D Finite State Machine Driver for Fault-Tolerant Circuit Compilation.
Author: Office 3 (Commander Xiaoma ✕ Pioneer Xiaokai) ✕ Office 1 (Pioneer Xiaoke)
Supervised by: Solo Architect Commander Jack Hu ✕ Commander Xiaomi
"""
import os
import sys
import argparse
import json
import time

try:
    from quantum_circuit_compiler_core import QuantumCircuitCompilerCore
except ImportError:
    from .quantum_circuit_compiler_core import QuantumCircuitCompilerCore

class RunnerStateMachine:
    def __init__(self, vram_limit_gb: float = 50.0):
        self.state = "STANDBY"
        self.vram_limit_gb = vram_limit_gb
        self.core = QuantumCircuitCompilerCore(vram_limit_gb=self.vram_limit_gb)
        self.log_telemetry = []

    def set_state(self, new_state: str):
        self.state = new_state
        entry = f"[{time.strftime('%Y-%m-%dT%H:%M:%SZ')}] [FSM STATE] -> {self.state}"
        self.log_telemetry.append(entry)
        print(entry)

    def run(self, circuits_dir: str, output_dir: str, chaos_mode: bool = False):
        try:
            self.set_state("INGEST")
            os.makedirs(output_dir, exist_ok=True)

            circuits_to_process = []
            if os.path.exists(circuits_dir) and os.path.isdir(circuits_dir):
                for fname in os.listdir(circuits_dir):
                    if fname.endswith(".qasm"):
                        circuits_to_process.append(os.path.join(circuits_dir, fname))

            # If no input files exist, prepare a default benchmark suite
            if not circuits_to_process:
                mock_input_path = os.path.join(output_dir, "sample_benchmark.qasm")
                sample_qasm = (
                    "OPENQASM 3.0;\n"
                    "include \"stdgates.inc\";\n"
                    "qubit[4] q;\n"
                    "h q[0];\n"
                    "t q[0];\n"
                    "t q[0];\n"
                    "s q[0];\n"
                    "cx q[0], q[1];\n"
                    "cx q[0], q[1];\n"
                    "t q[2];\n"
                    "tdg q[2];\n"
                )
                with open(mock_input_path, "w", encoding="utf-8") as f:
                    f.write(sample_qasm)
                circuits_to_process.append(mock_input_path)

            self.set_state("OPTIMIZING")
            results = []

            for circuit_path in circuits_to_process:
                c_name = os.path.basename(circuit_path)
                with open(circuit_path, "r", encoding="utf-8") as f:
                    content = f.read()

                comp_res = self.core.compile_circuit(content)

                self.set_state("EQUIVALENCE_CHECK")
                equiv_pass = self.core.verify_equivalence(content, comp_res["optimized_qasm"])

                self.set_state("FUSE_CHECK")
                if chaos_mode and "overflow" in c_name:
                    # Injected chaos test
                    self.core.check_vram_guard(additional_gb=60.0)

                opt_filename = f"opt_{c_name}"
                opt_filepath = os.path.join(output_dir, opt_filename)
                with open(opt_filepath, "w", encoding="utf-8") as f:
                    f.write(comp_res["optimized_qasm"])

                results.append({
                    "circuit": c_name,
                    "compiled_file": opt_filename,
                    "initial_t_count": comp_res["initial_t_count"],
                    "final_t_count": comp_res["final_t_count"],
                    "t_reduction_ratio": comp_res["t_reduction_ratio"],
                    "formal_equivalence_verified": equiv_pass
                })

            self.set_state("WRITE_SUBMISSION")
            cert_path = os.path.join(output_dir, "verification_log.json")
            with open(cert_path, "w", encoding="utf-8") as f:
                json.dump({
                    "tournament": "Google Quantum AI - Verifiable Quantum Circuit Compilation",
                    "status": "COMPILATION_AND_VERIFICATION_COMPLETE",
                    "total_circuits": len(results),
                    "all_equivalent": all(r["formal_equivalence_verified"] for r in results),
                    "results": results
                }, f, indent=2)

            self.set_state("ZDR_PURGE")
            residual_mb = self.core.zdr_cleanup()
            assert residual_mb == 0.00, f"ZDR residual violation: {residual_mb} MB"

            self.set_state("SUCCESS")
            return {
                "status": "SUCCESS",
                "output_dir": output_dir,
                "residual_mb": residual_mb,
                "circuits_compiled": len(results)
            }

        except MemoryError as me:
            self.set_state("CIRCUIT_BREAKER")
            print(f"[CIRCUIT BREAKER] {str(me)}")
            self.core.zdr_cleanup()
            raise me
        except Exception as e:
            self.set_state("ERROR")
            self.core.zdr_cleanup()
            raise e

def main():
    parser = argparse.ArgumentParser(description="PHANToM GRID Quantum Circuit Compilation Runner")
    parser.add_argument("--circuits-dir", type=str, default="circuits", help="Input circuits directory")
    parser.add_argument("--output-dir", type=str, default="compiled_circuits", help="Output compiled directory")
    parser.add_argument("--vram-limit-gb", type=float, default=50.0, help="VRAM hardware fuse limit in GB")
    parser.add_argument("--chaos-mode", action="store_true", help="Enable chaos stress mode")
    args = parser.parse_args()

    runner = RunnerStateMachine(vram_limit_gb=args.vram_limit_gb)
    res = runner.run(circuits_dir=args.circuits_dir, output_dir=args.output_dir, chaos_mode=args.chaos_mode)
    print(f"[RUNNER SUMMARY] {json.dumps(res, indent=2)}")

if __name__ == "__main__":
    main()