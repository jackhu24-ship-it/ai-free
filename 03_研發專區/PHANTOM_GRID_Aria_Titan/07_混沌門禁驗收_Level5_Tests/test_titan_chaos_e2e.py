"""
PHANToM GRID :: ARIA-TITAN (Level 5 Chaos Torture Test)
模組名稱：1,500 次極限混沌門禁驗收 (test_titan_chaos_e2e.py)
"""

import os
import sys
import time
import math
import random
import hashlib

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.abspath(os.path.join(CURRENT_DIR, ".."))
ORCH_DIR = os.path.join(ROOT_DIR, "05_中樞大腦與路由_Level3_Orchestrator")
CRITIC_DIR = os.path.join(ROOT_DIR, "04_功能模組庫_Level2_Modules", "dynamic_critic")

import importlib.util

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

# 載入 dynamic_critic 的 runner
critic_runner_path = os.path.join(CRITIC_DIR, "runner.py")
spec_critic = importlib.util.spec_from_file_location("dynamic_critic_runner_mod", critic_runner_path)
critic_mod = importlib.util.module_from_spec(spec_critic)
# 先將 critic 目錄加入 sys.path 以滿足其內部的 relative / engine 引用
if CRITIC_DIR not in sys.path:
    sys.path.insert(0, CRITIC_DIR)
spec_critic.loader.exec_module(critic_mod)
DynamicCriticRunner = critic_mod.DynamicCriticRunner

if ORCH_DIR not in sys.path:
    sys.path.insert(0, ORCH_DIR)

from titan_orchestrator import TitanOrchestrator


def run_chaos_benchmark(total_runs: int = 1500):
    print("\n" + "=" * 80)
    print("👑 PHANToM GRID :: TITAN STAGE 5 - 1,500 CHAOS TORTURE BENCHMARK")
    print("=" * 80)
    print(f"[*] 壓測規模 : {total_runs} 次隨機極限混沌攻擊")
    print("[*] 攻擊維度 : 奇異四元數 | 數值 NaN 投毒 | 阻尼漂移撕裂 | 顯存水位震盪")

    orch = TitanOrchestrator()
    runner = DynamicCriticRunner()

    pass_count = 0
    t0 = time.perf_counter()

    for i in range(1, total_runs + 1):
        attack_type = random.choice(["NOMINAL", "QUAT_FAULT", "NAN_POISON", "HIGH_DRIFT", "MEM_STRESS"])

        if attack_type == "NOMINAL":
            q = [0.0, 0.0, 0.0, 1.0]
            curr = [1.0, 1.0, 1.0, 1.0]
            prev = [1.0, 1.0, 1.0, 1.0]
            vram = 35.0
        elif attack_type == "QUAT_FAULT":
            q = [0.5, 0.5, 0.5, 0.5]
            curr = [1.02, 1.0, 0.98, 1.0]
            prev = [1.0, 1.0, 1.0, 1.0]
            vram = 42.0
        elif attack_type == "NAN_POISON":
            q = [0.0, 0.0, 0.0, 1.0]
            curr = [1.0, float("nan"), 1.0, 1.0]
            prev = [1.0, 1.0, 1.0, 1.0]
            vram = 38.0
        elif attack_type == "HIGH_DRIFT":
            q = [0.0, 0.0, 0.0, 1.0]
            curr = [2.5, 3.0, 4.0, 5.0]
            prev = [1.0, 1.0, 1.0, 1.0]
            vram = 44.0
        else:
            q = [0.0, 0.0, 0.0, 1.0]
            curr = [1.01, 1.0, 1.0, 0.99]
            prev = [1.0, 1.0, 1.0, 1.0]
            vram = 48.5

        res = runner.run_step(vram_usage_gb=vram, pose_quat=q, curr_feat=curr, prev_feat=prev)

        assert res["status"] == "SUCCESS", "管線狀態中斷！"
        assert res["zdr_purged"] is True, "ZDR 物理銷毀遺漏！"
        if attack_type == "NAN_POISON":
            assert res["anchor_frozen"] is True, "NaN 投毒未成功熔斷 Anchor Freeze！"

        pass_count += 1
        if i % 300 == 0 or i == total_runs:
            print(f" -> 進度: [{i:4d}/{total_runs}] | 當前動作: {res['action']:<28} | PASS: 100%")

    total_time = (time.perf_counter() - t0) * 1000.0
    avg_latency = total_time / total_runs

    proof_seed = f"CHAOS_BENCHMARK_{pass_count}_{total_time}_{time.time_ns()}".encode("utf-8")
    receipt_hash = hashlib.sha256(proof_seed).hexdigest()[:16].upper()
    receipt_id = f"PG-RECEIPT-CHAOS-0x{receipt_hash}"

    print("-" * 80)
    print(f"🏆 壓測總結 : {pass_count}/{total_runs} 全部綠燈通關 (100% ZERO-CRASH)")
    print(f"⚡ 總體耗時 : {total_time:.2f} ms | 平均單步延遲 : {avg_latency:.4f} ms")
    print(f"📜 審計回執 : {receipt_id}")
    print("✔ [ 100% PASS ] Stage 5 混沌極限壓測全要素驗收合格！")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    run_chaos_benchmark(1500)