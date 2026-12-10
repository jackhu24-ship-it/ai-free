"""
Unit Tests for PG-MOD-55 Autonomous Commerce Node Engine.
Verifies 4-Layer BOM calculation, WORM Smart Contract settlement, and 2-Pass ZDR.
Strictly Pure ASCII Compliant.
"""

import sys
from pathlib import Path

import pytest

# Add src directory to sys.path
_mod_src = (
    Path(__file__).resolve().parent.parent
    / "04_功能模組庫_Level2_Modules"
    / "autonomous_commerce_node"
    / "src"
)
if str(_mod_src) not in sys.path:
    sys.path.insert(0, str(_mod_src))

from autonomous_commerce_node_engine import (  # noqa: E402
    AutonomousCommerceNodeEngine,
    InvalidOrderPayloadError,
    VramBreakerTrippedError,
)


def test_4layer_bom_calculation():
    engine = AutonomousCommerceNodeEngine(current_vram_gb=4.5)
    payload = {
        "order_id": "ORD-TEST-001",
        "material": "AL6061",
        "material_qty": 4.0,  # 4.0 * 8.50 = 34.00
        "machining_operation": "5_AXIS_CNC",
        "machining_hours": 2.0,  # 2.0 * 45.00 = 90.00
        "cots_part": "M4_TITANIUM_BOLT",
        "cots_qty": 10,  # 10 * 0.95 = 9.50
        "quality_tier": "ASIL-D",  # 45.00
    }
    quote = engine.calculate_4layer_bom(payload)
    assert quote["order_id"] == "ORD-TEST-001"
    assert quote["layer_1_material_usd"] == 34.00
    assert quote["layer_2_machining_usd"] == 90.00
    assert quote["layer_3_cots_usd"] == 9.50
    assert quote["layer_4_quality_usd"] == 45.00
    assert quote["total_bom_cost_usd"] == 178.50
    assert "calculation_latency_us" in quote


def test_contract_settlement_worm_seal():
    engine = AutonomousCommerceNodeEngine(current_vram_gb=4.5)
    quote = {
        "order_id": "ORD-SETTLE-002",
        "total_bom_cost_usd": 150.00,
    }

    # Verify missing fields trigger error
    with pytest.raises(InvalidOrderPayloadError):
        engine.execute_contract_settlement(quote, "", "0xHASH")

    # Valid execution
    contract = engine.execute_contract_settlement(
        quote, "SWARM-BOT-BETA-3", "0xESCROW_PROOF_TOKEN_123"
    )
    assert contract["order_id"] == "ORD-SETTLE-002"
    assert contract["client_bot_id"] == "SWARM-BOT-BETA-3"
    assert contract["settlement_status"] == "LOCKED_ESCROW_CONFIRMED"
    assert contract["worm_contract_receipt"].startswith("WORM-MOD55-CTR-")
    assert len(engine.contracts) == 1


def test_vram_breaker_protection():
    engine = AutonomousCommerceNodeEngine(current_vram_gb=4.5)
    with pytest.raises(VramBreakerTrippedError):
        engine.verify_vram_safety(50.5)


def test_2pass_zdr_purging():
    engine = AutonomousCommerceNodeEngine(current_vram_gb=4.5)
    scratch_buf = bytearray(b"COMMERCE_BLUEPRINT_CONFIDENTIAL" * 30)
    receipt = engine.execute_2pass_zdr(scratch_buf)

    assert receipt["status"] == "PURGED"
    assert receipt["residual_bytes"] == 0
    assert receipt["residual_mb"] == 0.00
    assert receipt["passes_completed"] == 2
    assert receipt["worm_receipt"].startswith("WORM-MOD55-ZDR-")

    for b in scratch_buf:
        assert b == 0x00
