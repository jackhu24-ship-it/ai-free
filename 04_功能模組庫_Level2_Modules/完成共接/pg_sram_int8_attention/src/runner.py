# -*- coding: utf-8 -*-
"""
PHANToM GRID :: PG-MOD-SUB-SRAM-INT8
Level 2 Runner & Sovereign Entry Point
"""
from typing import Dict, Any
from .engine.sram_attention_engine import SramAttentionEngine

class PgSramInt8AttentionRunner:
    def __init__(self):
        self.engine = SramAttentionEngine()

    def execute(self, payload: Dict[str, Any] = None) -> Dict[str, Any]:
        if payload is None:
            payload = {
                "q_vec": [14, -8, 22, 10],
                "k_vec": [12, -6, 18, 9],
                "residual_e": 0.05
            }
        return self.engine.run_attention_cycle(payload)

if __name__ == "__main__":
    runner = PgSramInt8AttentionRunner()
    print("[✔] SRAM INT8 Execution Result:", runner.execute())
