# -*- coding: utf-8 -*-
"""
PHANToM Grid :: MOD-01 4D STGCA 車載致動與安全網關反射閉環測試
Gate-Before-Ship SOP Compliance (五大門禁 100% 驗收)
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MOD_DIR = ROOT / "04_功能模組庫_Level2_Modules" / "4d_spatiotemporal_anchor"
if str(MOD_DIR) not in sys.path:
    sys.path.insert(0, str(MOD_DIR))

from actuation_safety_reflex_bridge import (
    CAN_ID_STGCA_TELEMETRY,
    MAX_EMERGENCY_DECEL_M_S2,
    ActuationSafetyReflexGateway,
    CANFDPacket,
)


def test_canfd_telemetry_encoding_64b():
    """[門禁 1/5] CAN-FD 64B 封包封裝與解包測試"""
    gateway = ActuationSafetyReflexGateway(enable_telemetry=False)
    pkt = gateway.encode_canfd_telemetry(residual=0.045, curvature=0.012, damping=1.0)

    assert pkt.arbitration_id == CAN_ID_STGCA_TELEMETRY
    assert pkt.dlc == 64
    assert len(pkt.payload) == 64

    packed = pkt.pack()
    assert len(packed) == 80  # 4B ID + 4B DLC + 8B Timestamp + 64B Payload
    unpacked = CANFDPacket.unpack(packed)
    assert unpacked.arbitration_id == CAN_ID_STGCA_TELEMETRY
    assert unpacked.dlc == 64


def test_someip_notification_service():
    """[門禁 2/5] SOME-IP 以太網服務封包映射測試"""
    gateway = ActuationSafetyReflexGateway(enable_telemetry=False)
    normal_bytes = gateway.encode_someip_notification(residual=0.045, is_emergency=False)
    emergency_bytes = gateway.encode_someip_notification(residual=0.428, is_emergency=True)

    assert len(normal_bytes) >= 16 + 9
    assert len(emergency_bytes) >= 16 + 9


def test_normal_cruise_follow_no_interrupt():
    """[門禁 3/5] 常規工況 (e <= 0.25) 零中斷與車道巡航隨行"""
    gateway = ActuationSafetyReflexGateway(enable_telemetry=False)
    res = gateway.evaluate_reflex_loop(residual=0.045, ego_speed_mps=25.0, obstacle_dist_m=60.0)

    assert res.status == "PASS"
    assert res.is_divergent is False
    assert res.hardware_interrupt_fired is False
    assert res.actuator_cmd.action == "CRUISE_FOLLOW"
    assert res.actuator_cmd.target_accel_m_s2 == 0.0
    assert res.actuator_cmd.hard_brake_engaged is False
    assert res.pg_twin_synced is True


def test_divergent_residual_emergency_hard_brake():
    """[門禁 4/5] 殘差發散 (e > 0.25 且近距) 觸發 ASIL-D 硬體中斷與 -9.8 m/s² 強制緊急制動"""
    gateway = ActuationSafetyReflexGateway(enable_telemetry=False)
    res = gateway.evaluate_reflex_loop(residual=0.428, ego_speed_mps=25.0, obstacle_dist_m=10.0)

    assert res.status == "PASS"
    assert res.is_divergent is True
    assert res.hardware_interrupt_fired is True
    assert res.actuator_cmd.action == "EMERGENCY_HARD_BRAKE"
    assert res.actuator_cmd.target_accel_m_s2 == MAX_EMERGENCY_DECEL_M_S2
    assert res.actuator_cmd.hard_brake_engaged is True
    assert res.actuator_cmd.interrupt_latency_us < 5000.0  # 硬即時微秒級中斷


def test_lateral_escape_and_zdr_audit():
    """[門禁 5/5] 殘差發散 (有避障裕度) 側向轉向修正接管 ✕ 2-Pass ZDR (0.00MB) 清零"""
    gateway = ActuationSafetyReflexGateway(enable_telemetry=False)
    # 距離較遠 (40m) 但幾何殘差發散 ➔ 側向避障
    res = gateway.evaluate_reflex_loop(residual=0.350, ego_speed_mps=20.0, obstacle_dist_m=40.0)

    assert res.status == "PASS"
    assert res.is_divergent is True
    assert res.hardware_interrupt_fired is True
    assert res.actuator_cmd.action == "LATERAL_ESCAPE"
    assert res.actuator_cmd.target_steer_deg == 12.5
    assert res.actuator_cmd.hard_brake_engaged is False

    # ZDR 物理清零與 SHA-256 存證
    assert res.zdr_residual_mb == 0.00
    assert res.worm_receipt.startswith("WORM-ACTUATOR-")
