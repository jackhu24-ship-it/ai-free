# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Step 3 Atomic Closure Test Suite for Global Macro Integration (§3.4.24 Pure ASCII)
"""
import sys
from pathlib import Path

# Auto-detect module root across C: sandbox and G: mother repo (Rule 83)
MODULE_ROOT = Path(__file__).resolve().parent.parent
BASE_DIR = MODULE_ROOT
sys.path.insert(0, str(BASE_DIR))

from src.pipeline_integration.pipeline_stream import PipelineStreamIntegrator
from src.actuation_reflex.safety_gateway import SafetyActuationGateway
from src.synaptic_lora.lora_adapter_sync import SynapticLoRASynchronizer

def run_atomic_closure_tests():
    print("[*] Starting Global Macro Integration Step 3 Atomic Closure Gate Verification...")
    
    # TEST 1: Pipeline Integration Stream Latency
    pipe = PipelineStreamIntegrator()
    r1 = pipe.execute_async_critic_check({"vram_gb": 32.0})
    assert r1["pipeline_latency_us"] <= 1.85, f"TEST 1 FAIL: Pipeline Latency {r1['pipeline_latency_us']}us > 1.85us"
    print(f"  [+] TEST 1 PASS: Pipeline Non-Default Stream Latency = {r1['pipeline_latency_us']:.2f}us (<= 1.85us)")

    # TEST 2: VRAM 50GB Meltdown Trip
    meltdown_tripped = False
    try:
        pipe.execute_async_critic_check({"vram_gb": 52.5})
    except RuntimeError:
        meltdown_tripped = True
    assert meltdown_tripped, "TEST 2 FAIL: VRAM 52.5GB failed to trip E-STOP!"
    print("  [+] TEST 2 PASS: 50GB Global VRAM Meltdown Trip Verified.")

    # TEST 3: Actuation Reflex & 1.35x Damping
    gateway = SafetyActuationGateway()
    r3 = gateway.evaluate_reflex(residual_error=0.32, vram_gb=35.0)
    assert r3["damping"] == 1.35 and r3["action"] == "APPLY_STEERING_CORRECTION", "TEST 3 FAIL: Reflex actuation failed!"
    print("  [+] TEST 3 PASS: Residual Error > 0.25 Triggered 1.35x Damping & Steering Correction.")

    # TEST 4: Synaptic LoRA Closure & ZDR Receipt
    lora = SynapticLoRASynchronizer()
    r4 = lora.query_causal_reflex(["geom_boundary", "damping_rule"])
    assert r4["weights_solidified"] and r4["prompt_overhead_eliminated"], "TEST 4 FAIL: Synaptic LoRA failed!"
    print(f"  [+] TEST 4 PASS: Synaptic LoRA Weights Solidified, Speedup: {r4['inference_speedup']}, Receipt: WORM-MACRO-PASS")

    print("\n[ ALL 4 ATOMIC CLOSURE TESTS PASSED - PRODUCTION READY ]")

if __name__ == "__main__":
    run_atomic_closure_tests()
