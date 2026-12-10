# -*- coding: utf-8 -*-
"""
PHANToM GRID :: SPEC_13_Nexus_Master_Orchestrator
Step 3: 三大閉環自動化整合驗收測試 (test_nexus_closure.py)
"""

import sys
import os
import time

# 確保當前目錄可正確載入模組
sys.path.insert(0, os.path.dirname(__file__))

from nexus_spec import NexusState, BusChannel, NexusPacket, NexusCeilings
from nexus_runner import NexusMasterOrchestrator

def test_closure_1_nominal_dual_stream():
    """閉環一：標稱全速雙流穿透與延遲門禁驗收"""
    orch = NexusMasterOrchestrator()
    orch.cold_start()

    packet = NexusPacket(
        frame_id=101,
        channel=BusChannel.CAN_FD,
        payload_size=64,
        timestamp_ns=time.time_ns(),
        data_hash="CAN_FD_NOMINAL_HASH",
        geodesic_residual=0.03, # 正常平滑 (e <= 0.08)
        ptp_skew_ms=0.8,        # 時鐘同步正常 (<= 1.0ms)
        allocated_vram_gb=28.5  # 顯存安全 (<= 45GB)
    )

    telem = orch.execute_cycle(packet)
    assert telem.state == NexusState.ZDR_GOVERNANCE, f"狀態異常: {telem.state}"
    assert telem.current_damping == 1.0, f"標稱阻尼異常: {telem.current_damping}"
    assert telem.cross_bus_latency_ms <= orch.ceilings.MAX_FTTI_LATENCY_MS, "穿透嚴重逾時"
    assert telem.e_stop_active is False, "誤觸發 E-STOP"
    assert telem.zdr_residual_mb == 0.00, f"記憶體殘留超標: {telem.zdr_residual_mb}"
    print("[*] 閉環一 (標稱雙流穿透與延遲門禁) : PASS [✔]")

def test_closure_2_damping_self_healing():
    """閉環二：測地曲率超標 1.35x 剛性幾何阻尼自癒狀態機驗收"""
    orch = NexusMasterOrchestrator()
    orch.cold_start()

    # 注入測地曲率突波 0.12 (介於 0.08 ~ 0.15)
    packet_jitter = NexusPacket(
        frame_id=201,
        channel=BusChannel.SOME_IP,
        payload_size=128,
        timestamp_ns=time.time_ns(),
        data_hash="SOME_IP_JITTER_HASH",
        geodesic_residual=0.12,
        ptp_skew_ms=1.2,
        allocated_vram_gb=32.0
    )

    telem = orch.execute_cycle(packet_jitter)
    assert telem.current_damping == 1.35, f"未成功注入 1.35x 剛性阻尼: {telem.current_damping}"
    assert telem.e_stop_active is False, "阻尼階段不應直接抱閘"

    # 下一幀幾何收斂平滑回 e=0.04
    packet_healed = NexusPacket(
        frame_id=202,
        channel=BusChannel.SOME_IP,
        payload_size=128,
        timestamp_ns=time.time_ns(),
        data_hash="SOME_IP_HEALED_HASH",
        geodesic_residual=0.04,
        ptp_skew_ms=0.6,
        allocated_vram_gb=30.0
    )

    telem_healed = orch.execute_cycle(packet_healed)
    assert telem_healed.current_damping == 1.0, "阻尼未能自癒復位"
    print("[*] 閉環二 (幾何突波 1.35x 阻尼自癒) : PASS [✔]")

def test_closure_3_emergency_trip_and_zdr():
    """閉環三：顯存超標 / 時鐘失步 ASIL-D 硬熔斷抱閘與 ZDR 零殘留銷毀"""
    orch = NexusMasterOrchestrator()
    orch.cold_start()

    # 模擬顯存溢出至 52GB (超過 50GB 熔斷線)
    packet_meltdown = NexusPacket(
        frame_id=301,
        channel=BusChannel.CAN_FD,
        payload_size=64,
        timestamp_ns=time.time_ns(),
        data_hash="VRAM_MELTDOWN_HASH",
        geodesic_residual=0.02,
        ptp_skew_ms=0.5,
        allocated_vram_gb=52.0 # 觸發硬熔斷
    )

    telem = orch.execute_cycle(packet_meltdown)
    assert telem.state == NexusState.EMERGENCY_TRIPPED, f"未切入熔斷狀態: {telem.state}"
    assert telem.e_stop_active is True, "E-STOP 電子抱閘未啟動"
    assert telem.zdr_residual_mb == 0.00, f"熔斷清場後記憶體殘留超標: {telem.zdr_residual_mb}"
    assert telem.worm_hash != "", "未簽發 WORM 審計指紋"
    print("[*] 閉環三 (FTTI 熔斷 / E-STOP / ZDR) : PASS [✔]")

if __name__ == "__main__":
    print("=" * 80)
    print("🛡️ PG-NEXUS-CORE (SPEC_13) :: Step 3 三大閉環自動化整合驗證啟動")
    print("=" * 80)
    test_closure_1_nominal_dual_stream()
    test_closure_2_damping_self_healing()
    test_closure_3_emergency_trip_and_zdr()
    print("=" * 80)
    print("✔ [ ALL 3 CLOSURES 100% PASS ] 泰坦中樞大腦三大閉環全部合格，無死角通關！")
    print("=" * 80)