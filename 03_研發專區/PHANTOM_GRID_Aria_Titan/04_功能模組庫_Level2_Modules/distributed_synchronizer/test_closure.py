# -*- coding: utf-8 -*-
"""
PG-MOD-11-DIST: Step 2 三大閉環整合驗收測試 (test_closure.py)
"""
import sys
import os
import gc
from pathlib import Path

if sys.stdout and hasattr(sys.stdout, 'encoding') and sys.stdout.encoding:
    if sys.stdout.encoding.lower() != 'utf-8':
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except Exception:
            pass

current_dir = Path(__file__).resolve().parent
if str(current_dir) not in sys.path:
    sys.path.insert(0, str(current_dir))

from distributed_spec import ClusterSyncState
from distributed_runner import DistributedClusterSynchronizerRunner


def run_closure_tests():
    print("=" * 65)
    print("⏱️ PG-MOD-11-DIST :: STEP 2 三大閉環整合驗收測試開始")
    print("=" * 65)

    runner = DistributedClusterSynchronizerRunner(node_id="node_master", total_cluster_nodes=3)

    # [閉環 1: 標稱共識與 PTP 同步]
    print("\n[*] 執行閉環 1: 標稱共識與 PTP 精確同步閉環...")
    res1 = runner.step(
        ptp_offset_ns=120.0,
        network_rtt_ms=0.65,
        new_logs=5,
        shm_mb=32.0,
        acked_nodes=2,
        heartbeat_elapsed_ms=45.0,
    )
    assert res1.phase1["healthy"] is True
    assert res1.phase3["state"] == "CONSENSUS_COMMITTED"
    assert res1.phase4["asil_d_intact"] is True
    print(f"  ✓ [PASS] PTP 偏移: {res1.phase1['ptp_offset_ns']}ns | 共識狀態: {res1.phase3['state']}")

    # [閉環 2: 1.25x 抖動阻尼與隊列壓縮]
    print("\n[*] 執行閉環 2: PTP 抖動 > 2000ns 阻尼補償與日誌強制壓縮...")
    res2 = runner.step(
        ptp_offset_ns=2450.0,
        network_rtt_ms=6.2,
        new_logs=140,
        shm_mb=142.0,
        acked_nodes=2,
        heartbeat_elapsed_ms=45.0,
    )
    assert res2.phase1["damping_active"] is True
    assert res2.phase1["damping_factor"] == 1.25
    assert res2.phase1["rtt_backpressure"] is True
    assert res2.phase2["log_queue_compacted"] is True
    print("  ✓ [PASS] 1.25x 卡爾曼時鐘阻尼注入成功，通訊背壓與日誌壓縮即時生效。")

    # [閉環 3: 心跳超時分區腦裂熔斷]
    print("\n[*] 執行閉環 3: 心跳超時 (> 150ms) 分區腦裂孤島隔離驗收...")
    res3 = runner.step(
        ptp_offset_ns=120.0,
        network_rtt_ms=0.8,
        new_logs=2,
        shm_mb=20.0,
        acked_nodes=1,
        heartbeat_elapsed_ms=180.0,
    )
    assert res3.phase3["state"] == "QUORUM_LOST_ISOLATED"
    assert res3.phase3["is_read_only"] is True
    assert res3.phase4["asil_d_intact"] is False
    print("  ✓ [PASS] 分區腦裂防禦生效，孤島節點切入 READ-ONLY 熔斷狀態。")

    # [閉環 4: ZDR 雙程物理銷毀覆寫]
    print("\n[*] 執行閉環 4: 節點隔離 ZDR 物理銷毀 (0xAA -> 0x00) 驗證...")
    zdr_res = runner.execute_partition_zdr_scrub()
    assert zdr_res["status"] == "ZDR_SCRUB_SUCCESS"
    assert zdr_res["shm_residual_bytes"] == 0
    print("  ✓ [PASS] 16MB 分布式共用記憶體 0xAA/0x00 物理覆寫完成，殘留量: 0.00 MB。")

    print("\n" + "=" * 65)
    print("🎉 PG-MOD-11-DIST :: 所有三大閉環驗收測試 100% 全部通過！")
    print("=" * 65)


if __name__ == "__main__":
    run_closure_tests()
