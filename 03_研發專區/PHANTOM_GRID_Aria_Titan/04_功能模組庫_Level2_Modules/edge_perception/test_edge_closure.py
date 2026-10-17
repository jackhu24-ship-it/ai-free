# -*- coding: utf-8 -*-
import sys, os, time
sys.path.insert(0, os.path.dirname(__file__))
from edge_spec import EdgeState, SensorFrame
from edge_runner import EdgeEmbodiedPerception

def test_edge_closures():
    print("=" * 80)
    print("🛡️ PG-MOD-06-EEP :: Step 3 三大閉環自動化驗證啟動")
    print("=" * 80)

    engine = EdgeEmbodiedPerception()
    engine.cold_start()

    # 閉環一：標稱傳遞與時延門禁合規
    f1 = SensorFrame(101, capture_latency_ms=0.15, clock_skew_ms=0.35, vram_peak_gb=40.0, epipolar_drift_e=0.03, timestamp_ns=time.time_ns())
    t1 = engine.process_frame(f1)
    assert t1.anchor_freeze_active is False and t1.damping_factor == 1.0
    print("[*] 閉環一 (標稱零拷貝環形緩衝吞吐與門禁合規) : PASS [✔]")

    # 閉環二：微漂移 1.35x 剛性幾何阻尼自癒
    f2_drift = SensorFrame(102, capture_latency_ms=0.20, clock_skew_ms=0.40, vram_peak_gb=42.0, epipolar_drift_e=0.11, timestamp_ns=time.time_ns())
    t2_d = engine.process_frame(f2_drift)
    assert t2_d.damping_factor == 1.35 and t2_d.anchor_freeze_active is False
    f2_healed = SensorFrame(103, capture_latency_ms=0.18, clock_skew_ms=0.38, vram_peak_gb=41.0, epipolar_drift_e=0.04, timestamp_ns=time.time_ns())
    t2_h = engine.process_frame(f2_healed)
    assert t2_h.damping_factor == 1.0
    print("[*] 閉環二 (姿態微漂移 1.35x 剛性阻尼自癒狀態機) : PASS [✔]")

    # 閉環三：嚴重幾何發散連續 3 幀觸發 ANCHOR_FREEZE 抱閘熔斷與 ZDR 0 殘留
    f_bad1 = SensorFrame(104, capture_latency_ms=0.19, clock_skew_ms=0.45, vram_peak_gb=43.0, epipolar_drift_e=0.18, timestamp_ns=time.time_ns())
    f_bad2 = SensorFrame(105, capture_latency_ms=0.19, clock_skew_ms=0.45, vram_peak_gb=43.0, epipolar_drift_e=0.19, timestamp_ns=time.time_ns())
    f_bad3 = SensorFrame(106, capture_latency_ms=0.19, clock_skew_ms=0.45, vram_peak_gb=43.0, epipolar_drift_e=0.21, timestamp_ns=time.time_ns())
    engine.process_frame(f_bad1)
    engine.process_frame(f_bad2)
    t3 = engine.process_frame(f_bad3)
    assert t3.state == EdgeState.HARD_BRAKE and t3.anchor_freeze_active is True
    assert t3.zdr_residual_mb == 0.00
    print("[*] 閉環三 (連續 3 幀嚴重幾何發散 ANCHOR_FREEZE 抱閘 / ZDR 0.00MB) : PASS [✔]")

    print("=" * 80)
    print("✔ [ ALL 3 CLOSURES 100% PASS ] 邊緣感知資料流三大閉環全部合格通關！")
    print("=" * 80)

if __name__ == "__main__":
    test_edge_closures()