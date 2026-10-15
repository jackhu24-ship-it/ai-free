# -*- coding: utf-8 -*-
import os

target_dir = r"G:\我的雲端硬碟\260803_opencode\03_研發專區\PHANTOM_GRID_Aria_Titan\04_功能模組庫_Level2_Modules\swarm_consensus"
os.makedirs(target_dir, exist_ok=True)
test_file = os.path.join(target_dir, "test_closure.py")

test_content = '''# -*- coding: utf-8 -*-
import sys
from runner import SwarmConsensusRunner, SwarmNodeState, CollectiveVRAMGuardException, ByzantineForkException

def run_tests():
    print("=" * 70)
    print("PHANToM Grid :: PG-MOD-07-SWARM STEP 3 ATOMIC CLOSURE BENCHMARK")
    print("=" * 70)
    runner = SwarmConsensusRunner(world_size=4)
    lats_good = {0: 1.2, 1: 1.5, 2: 1.8, 3: 2.1}
    base_latents = [1.0] * 64

    # [TEST 1] Nominal Ingress and Ping Check
    nodes_nom = [
        SwarmNodeState(0, 42.0, 0.04),
        SwarmNodeState(1, 43.1, 0.05),
        SwarmNodeState(2, 42.8, 0.04),
        SwarmNodeState(3, 43.5, 0.05),
    ]
    _, r1 = runner.process_swarm_step(lats_good, nodes_nom, base_latents)
    assert r1['status'] == 'PASS' and r1['damping'] == 1.0 and r1['zdr']
    print("[TEST 1] Nominal Swarm Ingress and Ping Check     : 100% PASS")

    # [TEST 2] 50GB Collective VRAM Meltdown Trip
    nodes_overload = [
        SwarmNodeState(0, 42.0, 0.04),
        SwarmNodeState(1, 51.5, 0.05),
        SwarmNodeState(2, 42.8, 0.04),
        SwarmNodeState(3, 43.5, 0.05),
    ]
    tripped = False
    try:
        runner.process_swarm_step(lats_good, nodes_overload, base_latents)
    except CollectiveVRAMGuardException:
        tripped = True
    assert tripped, "Failed: Collective VRAM 50GB meltdown was not triggered!"
    print("[TEST 2] 50GB Collective VRAM Meltdown Trip       : 100% PASS")

    # [TEST 3] Byzantine Fork Abort
    nodes_byz = [
        SwarmNodeState(0, 42.0, 0.04),
        SwarmNodeState(1, 43.1, 0.18),
        SwarmNodeState(2, 42.8, 0.04),
        SwarmNodeState(3, 43.5, 0.05),
    ]
    fork_aborted = False
    try:
        runner.process_swarm_step(lats_good, nodes_byz, base_latents)
    except ByzantineForkException:
        fork_aborted = True
    assert fork_aborted, "Failed: Byzantine fork was not caught!"
    print("[TEST 3] Byzantine Fork Abort and Damping Jump    : 100% PASS")

    # [TEST 4] Dist ZDR Purge and Solana DvP Seal
    nodes_damped = [
        SwarmNodeState(0, 43.0, 0.11),
        SwarmNodeState(1, 44.1, 0.12),
        SwarmNodeState(2, 43.8, 0.10),
        SwarmNodeState(3, 44.5, 0.11),
    ]
    _, r4 = runner.process_swarm_step(lats_good, nodes_damped, base_latents)
    assert r4['zdr'] is True
    assert r4['damping'] == 1.35
    assert r4['dvp_receipt'].startswith("SOL-DVP-0x")
    print(f"[TEST 4] Dist ZDR Purge and Solana DvP Seal       : 100% PASS (DvP: {r4['dvp_receipt']})")

    print("=" * 70)
    print("[ALL FOUR ATOMIC CLOSURE TESTS PASSED - PRODUCTION READY]")
    print("=" * 70)

if __name__ == '__main__':
    run_tests()
'''

with open(test_file, 'w', encoding='utf-8') as f:
    f.write(test_content)

print(f"\n✔ [SUCCESS] test_closure.py 已精準落盤至: {test_file}")
print("[*] 正在直接執行驗收...\n")

# 原地調用驗收
os.chdir(target_dir)
import test_closure
test_closure.run_tests()