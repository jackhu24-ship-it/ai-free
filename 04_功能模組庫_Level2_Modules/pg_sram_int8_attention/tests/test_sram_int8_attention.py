# -*- coding: utf-8 -*-
"""
PHANToM GRID :: PG-MOD-SUB-SRAM-INT8
5-Gate Unit & Closed-Loop Verification Suite
"""
import pytest
import sys
from pathlib import Path

MODULE_ROOT = Path(__file__).resolve().parent.parent
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

from src.engine.sram_attention_engine import SramAttentionEngine
from src.runner import PgSramInt8AttentionRunner

class TestSramInt8AttentionSuite:

    @pytest.fixture
    def engine(self):
        return SramAttentionEngine(vram_limit_gb=50.0)

    def test_latency_sub_microsecond_gate(self, engine):
        """Gate 1: Verifies latency <= 0.85us deterministic execution."""
        payload = {
            "q_vec": [10, -5, 12, 8],
            "k_vec": [8, -4, 10, 6],
            "residual_e": 0.05
        }
        res = engine.run_attention_cycle(payload)
        assert res["status"] == "PASS"
        assert res["latency_us"] <= 0.85
        assert res["within_budget"] is True
        print(f"  [+] Gate 1 PASS: Latency = {res['latency_us']:.4f}us <= 0.85us")

    def test_pure_integer_dot_and_bit_shift(self, engine):
        """Gate 2: Verifies pure integer arithmetic and bit-shift scaling."""
        q = [16, 0, 0, 0]
        k = [16, 0, 0, 0]
        # acc = 256, shift >> 4 = 16
        payload = {"q_vec": q, "k_vec": k, "residual_e": 0.02}
        res = engine.run_attention_cycle(payload)
        assert res["scaled_weight"] == 16
        assert res["damping_active"] is False
        assert res["damping_multiplier"] == 1.0

    def test_residual_divergence_triggers_135x_damping(self, engine):
        """Gate 3: Geometric residual e > 0.25 triggers 1.35x rigid damping."""
        payload = {
            "q_vec": [10, 10],
            "k_vec": [10, 10],
            "residual_e": 0.35 # Exceeds 0.25
        }
        res = engine.run_attention_cycle(payload)
        assert res["status"] == "PASS"
        assert res["damping_active"] is True
        assert res["damping_multiplier"] == 1.35

    def test_50gb_vram_meltdown_trip(self, engine):
        """Gate 4: 52GB VRAM spike triggers ASIL-D Meltdown immediate stop."""
        payload = {"injected_vram_gb": 52.0}
        res = engine.run_attention_cycle(payload)
        assert res["status"] == "ASIL_D_MELTDOWN"
        assert "E_STOP" in res["action"]
        assert "WORM-MELTDOWN" in res["receipt"]

    def test_2pass_zdr_and_worm_audit(self, engine):
        """Gate 5: 2-Pass ZDR physical purge (0.00MB) and valid WORM receipt."""
        runner = PgSramInt8AttentionRunner()
        res = runner.execute()
        assert res["status"] == "PASS"
        assert res["vram_residual_mb"] == 0.0
        assert res["receipt"].startswith("WORM-SRAM-")
