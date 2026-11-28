# -*- coding: utf-8 -*-
"""
CLI Runner for PG-MOD-49
"""
from src.engine.diffusion_policy_engine import DiffusionPolicyEngine

class DiffusionPolicyRunner:
    def __init__(self):
        self.engine = DiffusionPolicyEngine()

    def run(self):
        cond = [0.12, 0.45, -0.23, 0.88]
        q = [0.0] * 12
        return self.engine.execute_lifecycle(cond, q)

if __name__ == "__main__":
    runner = DiffusionPolicyRunner()
    res = runner.run()
    print("[✔] PG-MOD-49 Execution Result:", res)
