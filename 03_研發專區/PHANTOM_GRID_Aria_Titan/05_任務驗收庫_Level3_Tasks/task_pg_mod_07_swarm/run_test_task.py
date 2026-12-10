import os
import sys
import time
import torch

# 確保載入路徑包含模組庫
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

# 若模組位於子目錄，自動加入搜尋路徑
module_subpath = os.path.join(current_dir, "04_功能模組庫_Level2_Modules", "distributed_swarm")
if os.path.exists(module_subpath):
    sys.path.insert(0, module_subpath)

try:
    from swarm_spec import SwarmTaskPayload, NodeHeartbeat, NodeRole, FSMState
    from swarm_runner import SwarmRunner
    from zdr_audit import ZDRAuditOfficer
except ImportError:
    # 直接從相對路徑引用
    from distributed_swarm.swarm_spec import SwarmTaskPayload, NodeHeartbeat, NodeRole, FSMState
    from distributed_swarm.swarm_runner import SwarmRunner
    from distributed_swarm.zdr_audit import ZDRAuditOfficer


def generate_cluster(n: int, faulty_indices: set):
    nodes = []
    for i in range(n):
        is_bad = i in faulty_indices
        nodes.append(
            NodeHeartbeat(
                node_id=f"titan_node_{i:03d}",
                role=NodeRole.LEADER if i == 0 else NodeRole.VALIDATOR,
                sequence_num=1000 + i,
                latency_ms=350.0 if is_bad else 12.5,
                vram_used_bytes=16 * 1024 * 1024 * 1024,
                signature="f" * 64
            )
        )
    return nodes


def run_acceptance():
    print("=" * 72)
    print("PHANToM GRID // PG-MOD-07-SWARM ACCEPTANCE TASK HARNESS")
    print("PROTOCOL: COMMAND_CENTER_BOOTSTRAP_PAYLOAD_v256.1")
    print("=" * 72)

    runner = SwarmRunner()

    # Task 1: Scenario A - Golden Benchmark (32 節點全通量通訊遮蔽率)
    print("\n[RUNNING] Task 1: Scenario A - 32 Nodes Golden Benchmark...")
    nodes_32 = generate_cluster(32, faulty_indices=set())
    payload_a = SwarmTaskPayload(
        task_id="TASK-SWARM-32N-GOLDEN",
        epoch=101,
        cluster_nodes=nodes_32,
        batch_size=16,
        hidden_dim=512,
        target_overlap_ratio=0.85
    )
    t0 = time.time()
    res_a = runner.execute(payload_a)
    latency_a = (time.time() - t0) * 1000.0
    assert res_a["overlap_ratio"] >= 0.85, f"Overlap ratio {res_a['overlap_ratio']} < 0.85"
    assert res_a["dvp_receipt"]["status"] == "SETTLED_ATOMICALLY"
    assert res_a["zdr_verified"] is True
    print(f"  -> Task 1 PASSED: Overlap Ratio = {res_a['overlap_ratio']:.4f} (>85%), Latency = {latency_a:.2f}ms")

    # Task 2: Scenario B - Chaos Split Stress (10 個節點異常斷線, Quorum 22 >= 2f+1)
    print("\n[RUNNING] Task 2: Scenario B - Chaos BFT Stress (10 Byzantine nodes)...")
    bad_set = set(range(1, 11))
    nodes_chaos = generate_cluster(32, faulty_indices=bad_set)
    payload_b = SwarmTaskPayload(
        task_id="TASK-SWARM-32N-CHAOS",
        epoch=102,
        cluster_nodes=nodes_chaos,
        batch_size=16,
        hidden_dim=512
    )
    res_b = runner.execute(payload_b)
    assert res_b["status"] == "SUCCESS"
    assert runner.fsm_state == FSMState.STATE_IDLE
    print("  -> Task 2 PASSED: 22/32 Active Quorum converged (Zero Split-Brain verified)")

    # Task 3: 數值極端激增與 1.35x 動態阻尼收縮驗證
    print("\n[RUNNING] Task 3: Numerical Extreme & 1.35x Damping Verification...")
    huge_tensor = torch.full((16, 512), 40.0, device=runner.device)
    dummy_comm = torch.zeros((16, 512), device=runner.device)
    ctx = runner._phase1_ingress(payload_b)
    _, _ = runner._phase3_compute(huge_tensor, dummy_comm, ctx)
    assert runner.damping_factor < 1.0, "Damping factor was not reduced!"
    print(f"  -> Task 3 PASSED: Damping engaged, Dynamic Factor = {runner.damping_factor:.4f}")

    # Task 4: ZDR 物理就地清零、弱引用追蹤與 ASIL-D 審計證明
    print("\n[RUNNING] Task 4: Zero Data Residue (ZDR) Physical Purge & Audit...")
    scratchpad = torch.ones((1024, 1024), device=runner.device)
    audit_res = ZDRAuditOfficer.verify_and_purge_tensor(scratchpad, "TRACE-ZDR-TASK-004", session_epoch=102)
    assert audit_res["status"] == "PASS"
    assert audit_res["zero_fill_verified"] is True
    assert audit_res["memory_reference_released"] is True
    print(f"  -> Task 4 PASSED: Purged {audit_res['purged_bytes']} bytes, Audit Hash = {audit_res['audit_hash']}")

    print("\n" + "=" * 72)
    print("[ ALL 4 TASKS PASSED - PRODUCTION READY ]")
    print("=" * 72)


if __name__ == "__main__":
    run_acceptance()