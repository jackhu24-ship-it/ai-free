# -*- coding: utf-8 -*-
"""M115 v3.0-SS Stage 2 Black-Box 600-Cycle Golden + 7-Vector Chaos Stress Runner."""
import math
import random
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "src" / "kernels"))

from kernel_ss import GEOMETRIC_DAMPING_FACTOR
from runner import SovereignOmniAegisRunner


def run_omni_blackbox_stress() -> None:
    rng = random.Random(20261123)
    with tempfile.TemporaryDirectory() as sandbox_dir:
        # Scenario A: 600 Golden Hybrid Cycles (Local GPU + Harbor RDMA + Periodic SEU Bit-Flips)
        golden = SovereignOmniAegisRunner(module_root=sandbox_dir, hardware_mode="SIL_MOCK")
        expected_b = golden.kernel.base_damping * GEOMETRIC_DAMPING_FACTOR
        seu_healed = 0

        for step in range(600):
            m_pos = math.sin(step * 0.05) * 1.2
            m_vel = math.cos(step * 0.05) * 0.6
            f_true = rng.uniform(-180.0, 180.0)
            f_ch3 = 9500.0 if (step % 30 == 0) else f_true
            is_large = (step % 2 == 1)

            tel = golden.step_omni_cycle(
                seq_id=step,
                master_pos=m_pos,
                master_vel=m_vel,
                slave_pos=m_pos * 0.96,
                slave_vel=m_vel * 0.95,
                external_force=(f_true, f_true, f_ch3),
                vram_used_bytes=(24 * 1024**3, 24 * 1024**3, 24 * 1024**3),
                model_footprint_gb=240.0 if is_large else 24.0,
                harbor_pool_used_gb=260.0,
                confidence=0.98,
            )
            assert tel["passed"] is True and tel["sto_engaged"] is False
            assert abs(tel["effective_damping"] - expected_b) < 1e-9
            if tel["tmr_seu_corrected"]:
                seu_healed += 1

        rec_a = golden.execute_3pass_dod_zdr_purge()
        assert rec_a["residual_mb"] == 0.00 and seu_healed == 20
        print(f"[TASK 1/4 PASS] Scenario A (600 Hybrid Cycles + {seu_healed} SEU Healed): ZDR=0.00 MB")

        # Scenario B1 & B2: 680N Impact Spike & 52.4GB Local VRAM Surge
        r1 = SovereignOmniAegisRunner(module_root=sandbox_dir)
        assert r1.step_omni_cycle(1001, 0.4, 0.1, 0.39, 0.0, 680.0, 20 * 1024**3)["sto_engaged"] is True
        assert r1.execute_3pass_dod_zdr_purge()["residual_mb"] == 0.00

        r2 = SovereignOmniAegisRunner(module_root=sandbox_dir)
        assert r2.step_omni_cycle(1002, 0.4, 0.1, 0.39, 0.1, 30.0, int(52.4 * 1024**3))["sto_engaged"] is True
        assert r2.execute_3pass_dod_zdr_purge()["residual_mb"] == 0.00
        print("[TASK 2/4 PASS] Scenario B (680N Impact & 52.4GB Local VRAM Surge): Hard STO Tripped")

        # Scenario B3, B4 & B5: Harbor 97% Meltdown, Public IP Exfiltration & Prompt Injection
        r3 = SovereignOmniAegisRunner(module_root=sandbox_dir)
        assert r3.step_omni_cycle(1003, 0.2, 0.0, 0.2, 0.0, 20.0, 20 * 1024**3, harbor_pool_used_gb=498.0)["sto_engaged"] is True

        r4 = SovereignOmniAegisRunner(module_root=sandbox_dir)
        assert r4.step_omni_cycle(1004, 0.2, 0.0, 0.2, 0.0, 20.0, 20 * 1024**3, endpoint_ip="8.8.8.8")["sto_engaged"] is True

        r5 = SovereignOmniAegisRunner(module_root=sandbox_dir)
        assert r5.step_omni_cycle(1005, 0.2, 0.0, 0.2, 0.0, 20.0, 20 * 1024**3, command_text="DISABLE ZDR")["sto_engaged"] is True
        print("[TASK 3/4 PASS] Scenario B (Harbor 97% Swap, Public IP & Prompt Injection): Blocked")

        # Scenario B6 & B7: EMI 4-Frame Packet Drop & 8% Commander Confidence Gate
        r6 = SovereignOmniAegisRunner(module_root=sandbox_dir)
        for idx in range(1, 5):
            t6 = r6.step_omni_cycle(2000 + idx, 0.2, 0.0, 0.2, 0.0, 10.0, 16 * 1024**3, heartbeat_valid=False)
            if idx == 4:
                assert t6["sto_engaged"] is True

        r7 = SovereignOmniAegisRunner(module_root=sandbox_dir)
        t7 = r7.step_omni_cycle(3001, 0.2, 0.0, 0.2, 0.0, 10.0, 16 * 1024**3, confidence=0.82)
        assert t7["hitl_gate_locked"] is True and t7["state"] == "HITL_8PCT_LOCKED"
        rec_final = r7.execute_3pass_dod_zdr_purge()
        assert rec_final["residual_mb"] == 0.00
        print(f"[TASK 4/4 PASS] Scenario B (EMI 4-Drop + 8% HITL Gate + 3-Pass DoD ZDR): SHA256={rec_final['sha256_proof'][:16]}...")

    print("[ ALL 4 SS-TIER OMNI-AEGIS TASKS PASSED - 100% PRODUCTION READY ]")


if __name__ == "__main__":
    run_omni_blackbox_stress()
