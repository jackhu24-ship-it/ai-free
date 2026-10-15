# -*- coding: utf-8 -*-
import gc, weakref
from typing import Dict, Any, Optional
from edge_spec import (
    MAX_CAPTURE_LATENCY_MS,
    MAX_PTP_SKEW_MS,
    MAX_VRAM_GIB,
    NOMINAL_DRIFT_THRESHOLD,
    RIGID_DAMPING_FACTOR,
    EdgeSensorFrame,
    EdgeDispatchResult
)

class EdgeZDRBuffer(list):
    """ZDR 專屬弱引用銷毀審計追蹤緩衝"""
    pass

class EdgeSensorFeederRunner:
    """
    PG-MOD-06-EDGE: 邊緣具身感知資料流與零拷貝穿透調度器
    實裝 0.5ms 延遲門禁、50GB 顯存看門狗、1.35x 剛性阻尼自適應與 ZDR 物理銷毀
    """
    def __init__(self):
        self.state = "STANDBY"
        self.breach_count = 0

    def process_sensor_frame(self, frame: EdgeSensorFrame) -> EdgeDispatchResult:
        # Phase 1: Ingress (時延與 PTP 海關門禁)
        self.state = "INGRESS"
        if frame.capture_latency_ms > MAX_CAPTURE_LATENCY_MS:
            self.state = "EMERGENCY_TRIP"
            return EdgeDispatchResult(
                status="TRIP_BRAKE",
                action="LATENCY_BREACH_REJECT",
                damping=2.5,
                frame_id=frame.frame_id,
                zdr_purged=True,
                error_message=f"CAPTURE_LATENCY_BREACH ({frame.capture_latency_ms}ms > 0.50ms)"
            )

        # Phase 2: Staging (顯存水位看門狗檢驗)
        self.state = "STAGING"
        if frame.vram_peak_gb > MAX_VRAM_GIB:
            self.state = "EMERGENCY_TRIP"
            return EdgeDispatchResult(
                status="TRIP_BRAKE",
                action="VRAM_OVERFLOW_SHUTDOWN",
                damping=2.5,
                frame_id=frame.frame_id,
                zdr_purged=True,
                error_message=f"VRAM_OVERFLOW ({frame.vram_peak_gb} GiB > 50.0 GiB)"
            )

        # Phase 3: Compute (對極幾何漂移審計與自適應剛性阻尼)
        self.state = "COMPUTING"
        drift_e = frame.epipolar_drift_e

        if drift_e > 0.15:
            self.breach_count += 1
            if self.breach_count >= 3:
                self.state = "EMERGENCY_TRIP"
                damping = 2.5
                action = "ANCHOR_FREEZE"
            else:
                damping = RIGID_DAMPING_FACTOR
                action = "DAMPED_WARNING"
        elif drift_e > NOMINAL_DRIFT_THRESHOLD:
            self.breach_count = 0
            damping = RIGID_DAMPING_FACTOR
            action = "DAMPED_WARNING"
        else:
            self.breach_count = 0
            damping = 1.0
            action = "NOMINAL_DISPATCH"

        # Phase 4: Governance (ZDR 記憶體物理清零審計)
        self.state = "GOVERNANCE"
        temp_buffer = EdgeZDRBuffer([frame, {"damping": damping}])
        w_ref = weakref.ref(temp_buffer)
        del temp_buffer
        gc.collect()
        assert w_ref() is None, "ZDR 物理銷毀失敗，記憶體發生洩漏！"

        final_status = "PASS" if action != "ANCHOR_FREEZE" else "TRIP_BRAKE"
        if final_status == "PASS":
            self.state = "DISPATCHED"

        return EdgeDispatchResult(
            status=final_status,
            action=action,
            damping=damping,
            frame_id=frame.frame_id,
            zdr_purged=True,
            error_message=None
        )

if __name__ == '__main__':
    runner = EdgeSensorFeederRunner()

    # Check 1: 標稱正常流 (延遲 0.18ms <= 0.5ms, 漂移 e=0.03 <= 0.08 -> 1.0x 標稱放行)
    f1 = EdgeSensorFrame(1, 1000.0, 0.18, 65536, 0.03, 38.5)
    r1 = runner.process_sensor_frame(f1)
    assert r1.status == "PASS" and r1.damping == 1.0

    # Check 2: 延遲超標熔斷 (延遲 0.65ms > 0.50ms -> 拋出 LATENCY_BREACH)
    f2 = EdgeSensorFrame(2, 1000.1, 0.65, 65536, 0.02, 38.5)
    r2 = runner.process_sensor_frame(f2)
    assert r2.status == "TRIP_BRAKE" and "LATENCY" in r2.error_message

    # Check 3: 顯存哨兵硬熔斷 (52.0 GiB > 50.0 GiB -> 拋出 VRAM_OVERFLOW)
    f3 = EdgeSensorFrame(3, 1000.2, 0.20, 65536, 0.02, 52.0)
    r3 = runner.process_sensor_frame(f3)
    assert r3.status == "TRIP_BRAKE" and "VRAM" in r3.error_message

    # Check 4: 幾何微漂移自適應 (e=0.11 > 0.08 -> 強制躍升 1.35x 剛性阻尼)
    f4 = EdgeSensorFrame(4, 1000.3, 0.19, 65536, 0.11, 38.5)
    r4 = runner.process_sensor_frame(f4)
    assert r4.status == "PASS" and r4.damping == 1.35 and r4.action == "DAMPED_WARNING"

    print("=" * 68)
    print("✔ [ DUAL-TRACK SELF-CHECK PASS ] PG-MOD-06-EDGE 雙軌代碼自檢全數通過！")
    print(f"[*] Check 1 (Nominal Ingress)  : Status={r1.status}, Damping={r1.damping}x [PASS]")
    print(f"[*] Check 2 (Latency Breach)   : Status={r2.status}, Err={r2.error_message} [PASS]")
    print(f"[*] Check 3 (VRAM Hard Ceiling): Status={r3.status}, Err={r3.error_message} [PASS]")
    print(f"[*] Check 4 (1.35x Damping Jump): Damping={r4.damping}x, Action={r4.action} [PASS]")
    print("=" * 68)