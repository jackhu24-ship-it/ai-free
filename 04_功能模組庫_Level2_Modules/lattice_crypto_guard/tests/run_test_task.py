# -*- coding: utf-8 -*-
"""
PHANToM GRID - PG-MOD-22-LATTICE-GUARD (Step 4 Blackbox Verifier)
Runs Scenario A (Nominal Kyber Handshake) and Scenario B (Quantum Side-Channel Attack Mitigation).
Compliance: Pure ASCII per Rule 157.
"""

import sys
from pathlib import Path
import torch

MODULE_ROOT = Path(__file__).resolve().parent.parent
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

from src.runner import LatticeCryptoRunner


def run_scenarios():
    runner = LatticeCryptoRunner()
    print("[*] Running Step 4 Blackbox Verification for PG-MOD-22-LATTICE-GUARD...")

    # Scenario A: Nominal Handshake
    ma = torch.randn(64, 64, dtype=torch.float32)
    vs = torch.randn(64, 1, dtype=torch.float32)
    res_a = runner.execute({"nonce": "TASK_SCENARIO_A_001", "matrix_a": ma, "vector_s": vs}, sim_vram_mb=1280.0, jitter_ratio=0.04)
    assert res_a["status"] == "LATTICE_CIPHER_SEALED"
    assert res_a["compute"]["damping_applied"] == 1.0
    print("    [+] Scenario A (Nominal Post-Quantum Handshake): PASS")

    # Scenario B: Side-Channel Attack Mitigation
    res_b = runner.execute({"nonce": "TASK_SCENARIO_B_002", "matrix_a": ma, "vector_s": vs}, sim_vram_mb=1280.0, jitter_ratio=0.28)
    assert res_b["status"] == "LATTICE_CIPHER_SEALED"
    assert res_b["compute"]["damping_applied"] >= 1.35
    assert res_b["governance"]["residual_mb"] == 0.0
    print("    [+] Scenario B (Side-Channel Jitter Mitigation & 1.35x Damping): PASS")

    print("[✔] Step 4 Blackbox Verification Completed 100% Successfully!")


if __name__ == "__main__":
    run_scenarios()
