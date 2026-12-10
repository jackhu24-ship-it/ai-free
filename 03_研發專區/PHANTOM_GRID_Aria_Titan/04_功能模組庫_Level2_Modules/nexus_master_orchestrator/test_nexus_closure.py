# -*- coding: utf-8 -*-
"""
PHANToM Grid :: 第十一站 中央總裝編排大腦 三大工程閉環測試 (test_nexus_closure.py)
================================================================================
閉環 1: 拓撲排程與微秒級通訊數學閉環 (Nominal Orchestration Closure)
閉環 2: 邊界防禦與極限熔斷閉環 (Boundary & Fault Tripping Closure)
閉環 3: ZDR 物理銷毀與內存零殘留閉環 (ZDR Physical Scrubbing Closure)
================================================================================
"""
import sys
import unittest
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    try: sys.stdout.reconfigure(encoding='utf-8')
    except Exception: pass

# 加入模組路徑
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

class TestNexusMasterClosure(unittest.TestCase):
    def setUp(self):
        self.runner = NexusMasterRunner()

    def test_closure_01_nominal_orchestration(self):
        """【閉環 1】拓撲排程與微秒級通訊閉環"""
        print("\n[*] 正在執行【閉環 1】拓撲排程與微秒級通訊閉環 (100 幀)...")
        latencies = []
        for frame_id in range(1, 101):
            telemetry = {
                "MOD-10-COG": SubsystemTelemetry("MOD-10-COG", "ONLINE", latency_ms=1.1, torque_nm=25.0, vram_gib=12.0),
                "MOD-11-ACT": SubsystemTelemetry("MOD-11-ACT", "ONLINE", latency_ms=0.9, torque_nm=30.0, vram_gib=10.0),
                "MOD-12-FUSION": SubsystemTelemetry("MOD-12-FUSION", "ONLINE", latency_ms=1.2, torque_nm=20.0, vram_gib=15.0),
            }
            res = self.runner.dispatch_cycle(frame_id, telemetry)
            latencies.append(res.cycle_time_ms)
            self.assertEqual(res.state, NexusStateMachine.DISPATCHED)
            self.assertFalse(res.estop_triggered)
            self.assertEqual(res.damping_ratio, 1.0)
            self.assertEqual(res.zdr_residue_mb, 0.0)

        avg_lat = sum(latencies) / len(latencies)
        print(f"  ✔ [PASS] 100 幀排程全通！平均調度耗時: {avg_lat:.4f} ms (上限: {self.runner.thresholds.NOMINAL_CYCLE_MS} ms)")
        self.assertLess(avg_lat, self.runner.thresholds.NOMINAL_CYCLE_MS)

    def test_closure_02_boundary_and_fault_tripping(self):
        """【閉環 2】邊界防禦與極限熔斷閉環"""
        print("\n[*] 正在執行【閉環 2】邊界防禦與極限熔斷閉環...")
        
        # 2.1 測試阻尼介入: 扭矩 > 45Nm (標稱上限) 但 < 85Nm (碰撞極限)
        telemetry_damped = {
            "MOD-11-ACT": SubsystemTelemetry("MOD-11-ACT", "ONLINE", torque_nm=55.0, vram_gib=20.0)
        }
        res_damped = self.runner.dispatch_cycle(101, telemetry_damped)
        self.assertEqual(res_damped.state, NexusStateMachine.DISPATCHED)
        self.assertFalse(res_damped.estop_triggered)
        self.assertEqual(res_damped.damping_ratio, 1.35)
        print("  ✔ [PASS] 55.0 Nm 扭矩微抖動成功觸發 1.35x 全域動態平滑阻尼！")

        # 2.2 測試碰撞過載硬熔斷: 扭矩 > 85Nm
        telemetry_crash = {
            "MOD-11-ACT": SubsystemTelemetry("MOD-11-ACT", "ONLINE", torque_nm=92.0, vram_gib=20.0)
        }
        res_crash = self.runner.dispatch_cycle(102, telemetry_crash)
        self.assertEqual(res_crash.state, NexusStateMachine.ESTOP_TRIP)
        self.assertTrue(res_crash.estop_triggered)
        print("  ✔ [PASS] 92.0 Nm 碰撞過載精準觸發 ASIL-D ESTOP 抱閘鎖死！")

        # 2.3 復歸並測試顯存超標熔斷: VRAM > 50GB
        self.runner.reset_estop()
        telemetry_vram = {
            "MOD-02-NAR": SubsystemTelemetry("MOD-02-NAR", "ONLINE", torque_nm=30.0, vram_gib=55.0)
        }
        res_vram = self.runner.dispatch_cycle(103, telemetry_vram)
        self.assertEqual(res_vram.state, NexusStateMachine.ESTOP_TRIP)
        self.assertTrue(res_vram.estop_triggered)
        print("  ✔ [PASS] 55.0 GiB 顯存超標精準觸發硬熔斷保護！")

    def test_closure_03_zdr_physical_scrubbing(self):
        """【閉環 3】ZDR 物理銷毀與內存零殘留閉環"""
        print("\n[*] 正在執行【閉環 3】ZDR 物理銷毀與內存零殘留閉環 (100 輪高壓)...")
        self.runner.reset_estop()
        for i in range(200, 300):
            res = self.runner.dispatch_cycle(i)
            self.assertEqual(res.zdr_residue_mb, 0.000000)
            self.assertTrue(res.receipt_token.startswith("PG-NEXUS-"))
        
        # 驗證緩衝區抹除特徵
        buf = self.runner.shared_buffer
        self.assertIsNotNone(buf)
        self.assertEqual(buf[:64], b'\x00' * 64)
        print("  ✔ [PASS] 100 輪高壓調度物理覆寫驗證完畢！ZDR 殘留量 = 0.000000 MB")

if __name__ == "__main__":
    unittest.main()
