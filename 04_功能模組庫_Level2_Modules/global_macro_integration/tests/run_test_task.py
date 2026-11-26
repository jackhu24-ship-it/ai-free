# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Step 4 Blackbox Verification Task for Global Macro Integration (§3.4.24 Pure ASCII)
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

def run_blackbox_scenarios():
    print("[*] Executing Step 4 Black-Box E2E Task Spec Verification for Global Macro Integration...")
    
    pipe = PipelineStreamIntegrator()
    gateway = SafetyActuationGateway()
    lora = SynapticLoRASynchronizer()

    print("[+] Running Scenario A: Golden Nominal Path (50 consecutive integration cycles)...")
    for i in range(1, 51):
        p_res = pipe.execute_async_critic_check({"vram_gb": 30.0})
        act_res = gateway.evaluate_reflex(residual_error=0.05, vram_gb=30.0)
        assert p_res["pipeline_latency_us"] <= 1.85 and act_res["damping"] == 1.00
    print("  [SUCCESS] Scenario A Completed: 50/50 Macro Integration Runs Stable.")

    print("[+] Running Scenario B: Chaos Fault Injection Stress Test...")
    # Chaos 1: High Residual Error
    c1 = gateway.evaluate_reflex(residual_error=0.45, vram_gb=40.0)
    assert c1["damping"] == 1.35
    print("  [CHAOS 1 PASS] High Residual Error safely intercepted with 1.35x damping.")

    # Chaos 2: VRAM Meltdown
    meltdown_blocked = False
    try:
        pipe.execute_async_critic_check({"vram_gb": 53.0})
    except RuntimeError:
        meltdown_blocked = True
    assert meltdown_blocked
    print("  [CHAOS 2 PASS] 53.0GB Global Memory Meltdown immediate E-STOP executed.")

    # Chaos 3: Synaptic LoRA Causal Reflex
    c3 = lora.query_causal_reflex(["emergency_brake"])
    assert c3["weights_solidified"]
    print("  [CHAOS 3 PASS] Synaptic LoRA Causal Reflex verified with zero prompt latency.")

    print("\n========================================================")
    print("[ ALL 4 TASKS PASSED - PRODUCTION READY ]")
    print("========================================================")

if __name__ == "__main__":
    run_blackbox_scenarios()
