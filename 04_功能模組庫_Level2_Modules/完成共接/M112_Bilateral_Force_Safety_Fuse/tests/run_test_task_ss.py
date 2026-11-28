# -*- coding: utf-8 -*-
"""M112 v2.0-SS Stage 2 Black-Box Dual-Scenario Chaos Stress Runner."""
import math
import random
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "src" / "kernels"))
from kernel_ss import GEOMETRIC_DAMPING_FACTOR
from runner import M112SafetyFuseRunnerSS


def run_ss_blackbox_stress() -> None:
    rng = random.Random(20261122)
    with tempfile.TemporaryDirectory() as sandbox_dir:
        golden = M112SafetyFuseRunnerSS(module_root=sandbox_dir, hardware_mode="SIL_MOCK")
        expected_b = golden.kernel.base_damping * GEOMETRIC_DAMPING_FACTOR
        seu_healed_count = 0

        for step in range(500):
            m_pos = math.sin(step * 0.05) * 1.2
            m_vel = math.cos(step * 0.05) * 0.6
            f_true = rng.uniform(-180.0, 180.0)
            f_ch3 = 8888.0 if (step % 25 == 0) else f_true
            vram_val = int(rng.uniform(12.0, 49.5) * (1024**3))

            tel = golden.step_control_cycle(
                seq_id=step,
                master_pos=m_pos,
                master_vel=m_vel,
                slave_pos=m_pos * 0.96,
                slave_vel=m_vel * 0.95,
                external_force=(f_true, f_true, f_ch3),
                vram_used_bytes=(vram_val, vram_val, vram_val),
                heartbeat_valid=True,
            )
            assert tel["sto_engaged"] is False
            assert abs(tel["effective_damping"] - expected_b) < 1e-9
            if tel["tmr_seu_corrected"]:
                seu_healed_count += 1

        rec_a = golden.execute_3pass_dod_zdr_purge()
        assert rec_a["residual_mb"] == 0.00 and seu_healed_count == 20
        print(f"[TASK 1/4 PASS] Scenario A (500 Golden Cycles + {seu_healed_count} SEU Healed): ZDR=0.00 MB")

        r_imp = M112SafetyFuseRunnerSS(module_root=sandbox_dir)
        t_imp = r_imp.step_control_cycle(1001, 0.4, 0.1, 0.39, 0.0, 680.0, 20 * (1024**3))
        assert t_imp["state"] == "HARD_FUSE_TRIP" and t_imp["sto_engaged"] is True
        assert r_imp.execute_3pass_dod_zdr_purge()["residual_mb"] == 0.00

        r_vram = M112SafetyFuseRunnerSS(module_root=sandbox_dir)
        t_vram = r_vram.step_control_cycle(1002, 0.4, 0.1, 0.39, 0.1, 30.0, int(52.4 * (1024**3)))
        assert t_vram["state"] == "HARD_FUSE_TRIP" and t_vram["sto_engaged"] is True
        assert r_vram.execute_3pass_dod_zdr_purge()["residual_mb"] == 0.00
        print("[TASK 2/4 PASS] Scenario B (680N Impact & 52.4GB VRAM Surge): Hard STO Tripped")

        r_emi = M112SafetyFuseRunnerSS(module_root=sandbox_dir)
        for drop_idx in range(1, 5):
            t_emi = r_emi.step_control_cycle(2000 + drop_idx, 0.2, 0.05, 0.2, 0.05, 15.0, 16 * (1024**3), False)
            if drop_idx == 4:
                assert t_emi["state"] == "HARD_FUSE_TRIP" and t_emi["sto_engaged"] is True
        assert r_emi.execute_3pass_dod_zdr_purge()["residual_mb"] == 0.00

        r_nan = M112SafetyFuseRunnerSS(module_root=sandbox_dir)
        t_nan = r_nan.step_control_cycle(3001, float("nan"), 0.0, 0.1, 0.0, 10.0, 16 * (1024**3))
        assert t_nan["state"] == "HARD_FUSE_TRIP" and t_nan["sto_engaged"] is True
        rec_final = r_nan.execute_3pass_dod_zdr_purge()
        assert rec_final["residual_mb"] == 0.00
        print("[TASK 3/4 PASS] Scenario B (EMI 4-Frame Drop & Formal Invariant NaN Guard): STO Tripped")
        print(f"[TASK 4/4 PASS] 3-Pass DoD ZDR (0xAA->0x55->0x00) Residue: 0.00 MB | SHA256={rec_final['sha256_proof'][:16]}...")

    print("[ ALL 4 SS-TIER TASKS PASSED - PRODUCTION READY ]")


if __name__ == "__main__":
    run_ss_blackbox_stress()
