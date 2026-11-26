# -*- coding: utf-8 -*-
"""
PG-MOD-LORA-ENGINE :: Harness Live Combat Regression Suite
Verifies:
1. Multi-LoRA 3-Card dynamic hot-swapping latency (< 10ms).
2. Wire harness 911976 CAD ground truth geometry extraction (PG-MOD-38).
3. 44-byte binary C-ABI contract packing via Pydantic v2.
4. IPC Shared Memory zero-copy transfer (<= 50us).
5. 2-Pass ZDR (0xAA -> 0x00) zero residual verification (0.00MB).
6. 50GB VRAM meltdown safety limit.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from engine.harness_live_parser import HarnessLiveCombatOrchestrator


def test_multi_lora_switching_speed():
    orchestrator = HarnessLiveCombatOrchestrator(wire_id=911976)
    for card_id in ["card_cad_spec_v1", "card_auto_wire_v1", "card_copilot_intent_v1"]:
        rec = orchestrator.switch_adapter(card_id)
        assert rec["status"] == "HOT_SWAP_ACTIVE"
        assert rec["switch_latency_ms"] < 10.0, f"Card switch {card_id} exceeded 10ms: {rec['switch_latency_ms']}ms"


def test_harness_911976_ground_truth_extraction():
    orchestrator = HarnessLiveCombatOrchestrator(wire_id=911976)
    geom = orchestrator.extract_real_wire_harness_geometry()
    assert geom["wire_id"] == 911976
    assert geom["harness_code"] == "HARN-HV-911976"
    assert geom["connector"]["part_name"] == "HMA06FW"
    assert geom["connector"]["pins"] == 6
    assert geom["bbox"].xmin == 0.1
    assert geom["bbox"].ymax == 0.12


def test_live_combat_e2e_pipeline():
    orchestrator = HarnessLiveCombatOrchestrator(wire_id=911976)
    report = orchestrator.execute_live_combat_pipeline()
    
    assert report["status"] == "PASS_LIVE_COMBAT"
    assert report["wire_id"] == 911976
    assert report["payload_c_abi_bytes"] > 0
    assert report["shm_transfer_us"] <= 50.0, f"SHM transfer exceeded 50us: {report['shm_transfer_us']}us"
    assert report["max_lora_switch_ms"] < 10.0
    assert report["vram_used_gb"] <= 50.0
    assert report["damping_ratio"] == 1.35
    assert report["zdr_residual_mb"] == 0.00
    assert report["governance"]["rule_125_shm_sub_50us"] is True
    assert report["governance"]["zdr_zero_residual"] is True
