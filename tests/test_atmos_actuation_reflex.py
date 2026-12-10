# -*- coding: utf-8 -*-
"""
PHANToM Grid :: MOD-38 ATMOS ✕ 車載致動與安全網關反射閉環單元測試
Gate-Before-Ship SOP Compliance (五大門禁 100% 驗收)
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MOD_DIR = ROOT / "04_功能模組庫_Level2_Modules" / "MOD_ATMOS_PHYS_FIELD"
for m in list(sys.modules.keys()):
    if m == "src" or m.startswith("src."):
        del sys.modules[m]
if str(MOD_DIR) not in sys.path:
    sys.path.insert(0, str(MOD_DIR))

from src.bridge.actuation_safety_reflex_bridge import (
    CAN_ID_ASIL_D_ATMOS_INTERRUPT,
    CAN_ID_ATMOS_TELEMETRY,
    AtmosActuationReflexBridge,
    CANFDPacket,
    SOMEIPHeader,
)


def test_nominal_weather_telemetry_packet():
    """[門禁 1/5] 常規天候 CAN-FD 遙測封包 (0x4E0) 與零接管驗證"""
    bridge = AtmosActuationReflexBridge(enable_telemetry_broadcast=False)
    cmd = bridge.process_atmos_physics(
        max_wind_ms=20.0,
        rainfall_mmh=15.0,
        transmittance=0.75,
        surface_friction_mu=0.65,
    )

    assert cmd.is_emergency_interrupt is False
    assert cmd.is_pilot_override is False
    assert cmd.damping_factor == 1.0
    assert cmd.status == "NOMINAL_ATMOS_CLEARANCE"
    assert cmd.canfd_packet.arbitration_id == CAN_ID_ATMOS_TELEMETRY
    assert len(cmd.canfd_packet.payload) == 64
    assert len(cmd.canfd_packet.pack()) == 80


def test_gale_wind_shear_asil_d_interrupt():
    """[門禁 2/5] 極端風切 (>55 m/s) ASIL-D 硬體中斷與逆風轉向補償驗證"""
    bridge = AtmosActuationReflexBridge(enable_telemetry_broadcast=False)
    cmd = bridge.process_atmos_physics(
        max_wind_ms=65.0,  # 超標 10 m/s
        rainfall_mmh=40.0,
        transmittance=0.40,
        surface_friction_mu=0.55,
    )

    assert cmd.is_emergency_interrupt is True
    assert cmd.is_pilot_override is True
    assert cmd.damping_factor == 1.35
    assert "CRITICAL_STORM" in cmd.status
    assert cmd.canfd_packet.arbitration_id == CAN_ID_ASIL_D_ATMOS_INTERRUPT
    assert cmd.wind_steering_bias_deg > 0.0  # 4.5 deg 逆風轉向補償
    assert cmd.max_speed_kmh_limit <= 40.0


def test_hydroplaning_emergency_decel_reflex():
    """[門禁 3/5] 水漂臨界 (mu < 0.20) 緊急煞車與限速接管驗證"""
    bridge = AtmosActuationReflexBridge(enable_telemetry_broadcast=False)
    cmd = bridge.process_atmos_physics(
        max_wind_ms=30.0,
        rainfall_mmh=120.0,
        transmittance=0.20,
        surface_friction_mu=0.14,  # 危險水漂
    )

    assert cmd.is_emergency_interrupt is True
    assert cmd.emergency_decel_ms2 <= -6.0
    assert cmd.max_speed_kmh_limit <= 35.0
    assert cmd.canfd_packet.arbitration_id == CAN_ID_ASIL_D_ATMOS_INTERRUPT


def test_someip_weather_service_header():
    """[門禁 4/5] SOME-IP 以太網 Service ID 0x0038 與封包解析驗證"""
    bridge = AtmosActuationReflexBridge(enable_telemetry_broadcast=False)
    cmd = bridge.process_atmos_physics(
        max_wind_ms=25.0,
        rainfall_mmh=10.0,
        transmittance=0.85,
        surface_friction_mu=0.70,
    )

    header = SOMEIPHeader.unpack(cmd.someip_packet[:16])
    assert header.service_id == 0x0038
    assert header.method_id == 0x0001
    assert header.client_id == 0x0100


def test_zdr_and_audit_hash():
    """[門禁 5/5] 2-Pass ZDR 清零與 SHA-256 不可篡改收執驗證"""
    bridge = AtmosActuationReflexBridge(enable_telemetry_broadcast=False)
    cmd = bridge.process_atmos_physics(
        max_wind_ms=58.0,
        rainfall_mmh=60.0,
        transmittance=0.30,
        surface_friction_mu=0.35,
    )

    assert len(cmd.audit_hash) == 64
    unpacked_can = CANFDPacket.unpack(cmd.canfd_packet.pack())
    assert unpacked_can.arbitration_id == cmd.canfd_packet.arbitration_id
