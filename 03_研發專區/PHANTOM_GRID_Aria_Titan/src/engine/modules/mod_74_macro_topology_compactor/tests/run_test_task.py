"""
PHANToM Grid - MOD_74_MACRO_TOPOLOGY_COMPACTOR: run_test_task
黑盒端到端任務驗收腳本
"""
import sys
from pathlib import Path

MODULE_ROOT = Path(__file__).resolve().parent.parent
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

from src.runner import CompactorRunner
from src.engine.topology_compressor import TopologyCompressor

def main():
    print("[*] Executing Step 4 Black-Box E2E Task Verification for MOD_74_MACRO_TOPOLOGY_COMPACTOR...")
    runner = CompactorRunner(project_name="Aria_Titan_E2E_Macro", max_visible_nodes=4)
    compressor = TopologyCompressor()

    raw_modules = [
        "packet_input_stream", "sensor_ingress_layer",
        "triton_kernel_gemm", "state_engine_core", "zdr_memory_scrub",
        "action_output_sink", "dashboard_render_egress"
    ]

    # 1. Nominal flow
    assert runner._phase1_ingress(raw_modules), "Ingress failed"
    clustered = compressor.cluster_raw_architecture(raw_modules)
    runner._phase2_staging(clustered)
    mermaid = runner._phase3_compute()
    receipt = runner._phase4_governance()
    assert receipt["status"] == "PRODUCTION_READY", "Governance failed"
    print(f"  [SUCCESS] Nominal Verification: {receipt['receipt_id']}")
    print(f"  [SUCCESS] Generated Macro Mermaid:\n{mermaid}")

    # 2. Overload folding check
    runner2 = CompactorRunner(project_name="Overload_Test", max_visible_nodes=4)
    overflow = {f"Service_{i}": [f"op_{i}"] for i in range(10)}
    runner2._phase1_ingress(["test"])
    runner2._phase2_staging(overflow)
    runner2._phase3_compute()
    assert len(runner2.compressed_graph) <= 4, "Folding failed"
    print(f"  [SUCCESS] Overload folding successfully folded to {len(runner2.compressed_graph)} macro blocks.")

    print("\n========================================================")
    print("[ ALL TASKS PASSED - MOD_74 PRODUCTION READY ]")
    print("========================================================")

if __name__ == "__main__":
    main()
