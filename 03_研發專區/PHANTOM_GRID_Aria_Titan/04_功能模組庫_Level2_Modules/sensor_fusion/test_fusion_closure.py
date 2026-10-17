# -*- coding: utf-8 -*-
import sys, os, time
sys.path.insert(0, os.path.dirname(__file__))
from fusion_spec import FusionState, SensorDataPacket
from fusion_runner import SensorFusionEngine

def test_fusion_closures():
    print("=" * 80)
    print("🛡️ PG-MOD-12-SENSE :: Step 3 三大閉環自動化驗證啟動")
    print("=" * 80)

    engine = SensorFusionEngine()
    engine.cold_start()

    # 閉環一：標稱高精度對齊與極速融合
    p1 = SensorDataPacket("pkt_101", residual_error=0.03, fusion_latency_ms=0.8, is_safe_valence=True, payload_data={"pose": [0,0,0]}, timestamp_ns=time.time_ns())
    r1 = engine.process_packet(p1)
    assert r1.e_stop_active is False and r1.damping_factor == 1.0
    print("[*] 閉環一 (標稱高精度對齊與極速融合) : PASS [✔]")

    # 閉環二：殘差邊際 1.35x 測地曲率阻尼自癒
    p2_drift = SensorDataPacket("pkt_102", residual_error=0.12, fusion_latency_ms=1.8, is_safe_valence=True, payload_data={"pose": [1,1,0]}, timestamp_ns=time.time_ns())
    r2_d = engine.process_packet(p2_drift)
    assert r2_d.damping_factor == 1.35 and r2_d.e_stop_active is False
    p2_healed = SensorDataPacket("pkt_103", residual_error=0.04, fusion_latency_ms=1.0, is_safe_valence=True, payload_data={"pose": [2,2,0]}, timestamp_ns=time.time_ns())
    r2_h = engine.process_packet(p2_healed)
    assert r2_h.damping_factor == 1.0
    print("[*] 閉環二 (殘差邊際 1.35x 測地曲率阻尼自癒狀態機) : PASS [✔]")

    # 閉環三：定位失鎖 (>0.20) 熔斷抱閘與 ZDR 0 殘留
    p3 = SensorDataPacket("pkt_104", residual_error=0.25, fusion_latency_ms=1.2, is_safe_valence=True, payload_data={"pose": [9,9,9]}, timestamp_ns=time.time_ns())
    r3 = engine.process_packet(p3)
    assert r3.state == FusionState.EMERGENCY_TRIPPED and r3.e_stop_active is True
    assert r3.zdr_residual_mb == 0.00
    print("[*] 閉環三 (定位失鎖 >0.20 熔斷抱閘 / ZDR 0.00MB) : PASS [✔]")

    print("=" * 80)
    print("✔ [ ALL 3 CLOSURES 100% PASS ] 感測器融合引擎三大閉環全部合格通關！")
    print("=" * 80)

if __name__ == "__main__":
    test_fusion_closures()