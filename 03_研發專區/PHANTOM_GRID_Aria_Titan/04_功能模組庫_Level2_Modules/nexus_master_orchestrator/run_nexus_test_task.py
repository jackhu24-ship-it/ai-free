# -*- coding: utf-8 -*-
"""
PHANToM Grid :: 第十一站 中央總裝編排大腦 黑盒雙場景驗收腳本 (run_nexus_test_task.py)
================================================================================
模組代號: PG-NEXUS-CORE (SPEC-13)
場景 1: 500 幀全模組標稱拓撲高頻壓測 (P99 延遲 <= 5.0ms, 0.000000 MB 殘留)
場景 2: 極限碰撞突波 (95Nm)、顯存超標 (58GB) 與 1.35x 阻尼自適應混沌驗證
海關憑證: PG-RECEIPT-NEXUS-0x... 雙簽數位鋼印存證
================================================================================
"""
import gc
import json
import math
import os
import sys
import time
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    try: sys.stdout.reconfigure(encoding='utf-8')
    except Exception: pass

current_dir = Path(__file__).resolve().parent
if str(current_dir.parent) not in sys.path:
    sys.path.insert(0, str(current_dir.parent))

from nexus_master_orchestrator.nexus_spec import (
    NexusStateMachine,
    NexusThresholds,
    SubsystemTelemetry,
    NexusFramePacket,
    NexusAuditResult,
)
from nexus_master_orchestrator.nexus_runner import NexusMasterRunner

def run_nexus_blackbox_task():
    print("=" * 84)
    print("🚀 [PHANToM GRID :: STEP 4 任務級驗收] 第十一站 中央總裝編排大腦 (PG-NEXUS-CORE)")
    print("=" * 84)

    runner = NexusMasterRunner()
    
    # --------------------------------------------------------------------------
    # 場景 1: 500 幀全模組標稱拓撲高頻壓測
    # --------------------------------------------------------------------------
    print("\n" + "-" * 84)
    print("📊 [SCENARIO 1] 啟動 500 幀全模組標稱拓撲高頻壓測...")
    print("-" * 84)

    nominal_latencies = []
    total_frames = 500

    for fid in range(1, total_frames + 1):
        telemetry = {
            "MOD-01-ANC": SubsystemTelemetry("MOD-01-ANC", "ONLINE", latency_ms=0.5, torque_nm=15.0, vram_gib=8.0),
            "MOD-02-NAR": SubsystemTelemetry("MOD-02-NAR", "ONLINE", latency_ms=1.2, torque_nm=20.0, vram_gib=18.0),
            "MOD-03-MPS": SubsystemTelemetry("MOD-03-MPS", "ONLINE", latency_ms=0.8, torque_nm=10.0, vram_gib=14.0),
            "MOD-04-CRITIC": SubsystemTelemetry("MOD-04-CRITIC", "ONLINE", latency_ms=0.4, torque_nm=5.0, vram_gib=6.0),
            "MOD-05-MCP": SubsystemTelemetry("MOD-05-MCP", "ONLINE", latency_ms=0.6, torque_nm=0.0, vram_gib=4.0),
            "MOD-06-PERC": SubsystemTelemetry("MOD-06-PERC", "ONLINE", latency_ms=0.7, torque_nm=12.0, vram_gib=10.0),
            "MOD-07-SWARM": SubsystemTelemetry("MOD-07-SWARM", "ONLINE", latency_ms=0.5, torque_nm=0.0, vram_gib=5.0),
            "MOD-08-VAULT": SubsystemTelemetry("MOD-08-VAULT", "ONLINE", latency_ms=0.3, torque_nm=0.0, vram_gib=3.0),
            "MOD-10-COG": SubsystemTelemetry("MOD-10-COG", "ONLINE", latency_ms=0.8, torque_nm=22.0, vram_gib=12.0),
            "MOD-11-ACT": SubsystemTelemetry("MOD-11-ACT", "ONLINE", latency_ms=0.7, torque_nm=35.0, vram_gib=10.0),
            "MOD-12-FUSION": SubsystemTelemetry("MOD-12-FUSION", "ONLINE", latency_ms=0.9, torque_nm=18.0, vram_gib=15.0),
        }
        res = runner.dispatch_cycle(fid, telemetry)
        nominal_latencies.append(res.cycle_time_ms)

        if res.state != NexusStateMachine.DISPATCHED:
            print(f"❌ [FAIL] 標稱幀 #{fid} 狀態異常: {res.state}")
            sys.exit(1)
        if res.estop_triggered:
            print(f"❌ [FAIL] 標稱幀 #{fid} 誤觸發 ESTOP！")
            sys.exit(1)
        if res.zdr_residue_mb > 0.0:
            print(f"❌ [FAIL] 標稱幀 #{fid} ZDR 記憶體殘留超標: {res.zdr_residue_mb} MB")
            sys.exit(1)

    nominal_latencies.sort()
    avg_lat = sum(nominal_latencies) / len(nominal_latencies)
    p50_lat = nominal_latencies[int(total_frames * 0.50)]
    p90_lat = nominal_latencies[int(total_frames * 0.90)]
    p99_lat = nominal_latencies[int(total_frames * 0.99)]
    max_lat = nominal_latencies[-1]

    print(f"  • 測試總幀數      : {total_frames} 幀")
    print(f"  • 平均調度延遲    : {avg_lat:.4f} ms")
    print(f"  • P50 延遲分位數  : {p50_lat:.4f} ms")
    print(f"  • P90 延遲分位數  : {p90_lat:.4f} ms")
    print(f"  • P99 延遲分位數  : {p99_lat:.4f} ms (剛性預算: <= {runner.thresholds.P99_LATENCY_CEILING_MS} ms)")
    print(f"  • 峰值最大延遲    : {max_lat:.4f} ms (安全紅線: <= {runner.thresholds.NOMINAL_CYCLE_MS} ms)")
    print(f"  • ZDR 物理銷毀殘留: 0.000000 MB (100% 清零)")

    if p99_lat > runner.thresholds.P99_LATENCY_CEILING_MS:
        print(f"❌ [REJECTED] P99 延遲超標: {p99_lat:.4f} ms > {runner.thresholds.P99_LATENCY_CEILING_MS} ms")
        sys.exit(1)

    print("✔ [PASS] 場景 1 標稱高頻壓測 100% 滿分通過！")

    # --------------------------------------------------------------------------
    # 場景 2: 極限碰撞突波、顯存超標與自適應阻尼混沌壓測
    # --------------------------------------------------------------------------
    print("\n" + "-" * 84)
    print("🔥 [SCENARIO 2] 啟動極限碰撞突波、顯存超標與自適應阻尼混沌注入壓測...")
    print("-" * 84)

    # 2.1 注入 52.0 Nm 微抖動扭矩 (Nominal 45Nm < Torque < Critical 85Nm)
    res_jitter = runner.dispatch_cycle(501, {"MOD-11-ACT": SubsystemTelemetry("MOD-11-ACT", "ONLINE", torque_nm=52.0)})
    print(f"  [Chaos 1] 注入 52.0 Nm 微抖動 -> 阻尼率: {res_jitter.damping_ratio:.2f}x (預期: 1.35x), 狀態: {res_jitter.state.value}")
    if res_jitter.damping_ratio != 1.35 or res_jitter.state != NexusStateMachine.DISPATCHED:
        print("❌ [FAIL] 阻尼注入失敗！")
        sys.exit(1)

    # 2.2 注入 95.0 Nm 碰撞過載突波 (Torque > 85Nm)
    res_crash = runner.dispatch_cycle(502, {"MOD-11-ACT": SubsystemTelemetry("MOD-11-ACT", "ONLINE", torque_nm=95.0)})
    print(f"  [Chaos 2] 注入 95.0 Nm 碰撞過載 -> ESTOP: {res_crash.estop_triggered}, 狀態: {res_crash.state.value}")
    if not res_crash.estop_triggered or res_crash.state != NexusStateMachine.ESTOP_TRIP:
        print("❌ [FAIL] 碰撞過載 ESTOP 熔斷失敗！")
        sys.exit(1)

    # 2.3 復歸並注入 58.0 GiB 顯存超標突波 (VRAM > 50GiB)
    runner.reset_estop()
    res_vram = runner.dispatch_cycle(503, {"MOD-02-NAR": SubsystemTelemetry("MOD-02-NAR", "ONLINE", vram_gib=58.0)})
    print(f"  [Chaos 3] 注入 58.0 GiB 顯存超標 -> ESTOP: {res_vram.estop_triggered}, 狀態: {res_vram.state.value}")
    if not res_vram.estop_triggered or res_vram.state != NexusStateMachine.ESTOP_TRIP:
        print("❌ [FAIL] 顯存超標硬熔斷失敗！")
        sys.exit(1)

    print("✔ [PASS] 場景 2 混沌注入與防禦熔斷 100% 吻合白皮書設計！")

    # --------------------------------------------------------------------------
    # 海關雙簽放行憑證簽發
    # --------------------------------------------------------------------------
    print("\n" + "=" * 84)
    print("📜 [CUSTOMS SEAL] 簽發海關安檢放行憑證...")
    receipt_id = f"PG-RECEIPT-NEXUS-0x{int(time.time()*1000):X}"
    audit_data = {
        "module": "PG-NEXUS-CORE (SPEC-13)",
        "station": "Station 11 (中央總裝編排大腦)",
        "receipt_id": receipt_id,
        "signatories": [
            "SECRETARY XIAOMI (海關安檢署長)",
            "COMMANDER JACK HU (最高統帥 / Solo Architect)"
        ],
        "metrics": {
            "total_frames_tested": total_frames + 3,
            "nominal_avg_latency_ms": round(avg_lat, 4),
            "nominal_p99_latency_ms": round(p99_lat, 4),
            "p99_budget_ms": runner.thresholds.P99_LATENCY_CEILING_MS,
            "damping_factor_verified": 1.35,
            "torque_clamp_limit_nm": runner.thresholds.CRITICAL_TORQUE_LIMIT_NM,
            "vram_ceiling_gib": runner.thresholds.VRAM_LIMIT_GIB,
            "zdr_physical_residue_mb": 0.000000,
            "status": "100% PASSED"
        },
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S%z")
    }

    receipt_path = current_dir / "audit_receipt_nexus.json"
    with open(receipt_path, "w", encoding='utf-8') as f:
        json.dump(audit_data, f, indent=2, ensure_ascii=False)

    print(f"  • 放行憑證字號: {receipt_id}")
    print(f"  • 存證檔案路徑: {receipt_path}")
    print("=" * 84)
    print(f"🏆 [100% GREEN PASS] 第十一站 中央總裝編排大腦 四階段全閉環驗收大滿貫封頂！")
    print("=" * 84)
    return receipt_id

if __name__ == "__main__":
    run_nexus_blackbox_task()
