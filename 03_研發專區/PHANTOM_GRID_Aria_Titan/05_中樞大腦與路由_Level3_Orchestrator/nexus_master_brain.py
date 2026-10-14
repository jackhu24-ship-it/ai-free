# -*- coding: utf-8 -*-
import sys, os, time
from typing import Dict, Any

mod_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "04_功能模組庫_Level2_Modules"))
if mod_path not in sys.path:
    sys.path.insert(0, mod_path)

from chaos_fault_injector import ChaosFaultInjectorRunner
from rust_sram_bridge import RustSRAMBridgeRunner
from flight_recorder_audit import FlightRecorderAuditRunner

class NexusMasterBrain:
    def __init__(self):
        self.chaos_guard = ChaosFaultInjectorRunner(max_skew_ms=5.0, max_steer_deg=45.0, nominal_crc=0xB8A2)
        self.rust_bridge = RustSRAMBridgeRunner()
        self.blackbox = FlightRecorderAuditRunner(capacity=256)
        self.state = "STANDBY"

    def dispatch_cycle(self, frame_id: int, ts_can: float, ts_eth: float, steer_cmd: float, crc_val: int, quat_raw: list) -> Dict[str, Any]:
        self.state = "INGRESS"
        guard_res = self.chaos_guard.process_telemetry_frame(frame_id, ts_can, ts_eth, steer_cmd, crc_val)
        if guard_res["status"] == "TRIP_BRAKE":
            self.state = "EMERGENCY_TRIP"
            self.blackbox.record_frame(frame_id, f"FAULT_{guard_res['fault']}", is_fault=True)
            return {"status": "TRIP_BRAKE", "stage": "CONSTRAINTS", "brain_state": self.state, "detail": guard_res}

        self.state = "COMPUTING"
        rust_res = self.rust_bridge.compute_quaternion_transform(quat_raw)
        if rust_res["status"] == "TRIP_BRAKE":
            self.state = "EMERGENCY_TRIP"
            self.blackbox.record_frame(frame_id, f"FAULT_{rust_res['fault']}", is_fault=True)
            return {"status": "TRIP_BRAKE", "stage": "COMPUTE", "brain_state": self.state, "detail": rust_res}

        self.state = "GOVERNANCE"
        record_res = self.blackbox.record_frame(frame_id, f"QUAT_NORM_{rust_res['normalized_quat']}", is_fault=False)

        self.state = "DISPATCHED"
        return {
            "status": "PASS",
            "frame_id": frame_id,
            "brain_state": self.state,
            "skew_ms": guard_res["skew_ms"],
            "quat_out": rust_res["normalized_quat"],
            "blackbox_len": record_res["buffer_len"],
            "safe_state": False
        }

if __name__ == '__main__':
    brain = NexusMasterBrain()
    print("=" * 70)
    print("🧠 [ PHANToM GRID :: NEXUS MASTER BRAIN ] 中央總裝調度自檢啟動...")
    print("=" * 70)

    res_nominal = brain.dispatch_cycle(1, 1000.0, 1002.0, 12.5, 0xB8A2, [1.0, 1.0, 1.0, 1.0])
    assert res_nominal["status"] == "PASS" and res_nominal["brain_state"] == "DISPATCHED"
    print(f"[*] 循環 1 (標稱排程) : 狀態={res_nominal['brain_state']}, 時鐘差={res_nominal['skew_ms']}ms, 黑匣長度={res_nominal['blackbox_len']}")

    res_fault = brain.dispatch_cycle(2, 1000.0, 1008.0, 10.0, 0xB8A2, [1.0, 0.0, 0.0, 0.0])
    assert res_fault["status"] == "TRIP_BRAKE" and res_fault["brain_state"] == "EMERGENCY_TRIP"
    print(f"[*] 循環 2 (時鐘超標) : 狀態={res_fault['brain_state']}, 攔截階段={res_fault['stage']}, 故障={res_fault['detail']['fault']}")

    tamper_check = brain.blackbox.record_frame(3, "post_crash_data", is_fault=False)
    assert tamper_check["status"] == "DENIED"
    print(f"[*] 循環 3 (黑匣封存) : 狀態={tamper_check['status']}, 防篡改阻斷生效！")

    print("=" * 70)
    print("✔ [ 100% E2E PASS ] 中央總裝編排大腦 (SPEC_13) 串接 17/18/19 驗收全勝！")
    print("=" * 70)