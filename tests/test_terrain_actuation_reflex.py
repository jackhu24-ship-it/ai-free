# -*- coding: utf-8 -*-
"""
PHANToM Grid :: MOD-39 TERRAIN ✕ 車載致動與安全網關反射閉環單元測試
Gate-Before-Ship SOP Compliance (五大門禁 100% 驗收)
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MOD_DIR = ROOT / "04_功能模組庫_Level2_Modules" / "MOD_TERRAIN_FLORA_DYN"
for m in list(sys.modules.keys()):
    if m == "src" or m.startswith("src."):
        del sys.modules[m]
if str(MOD_DIR) not in sys.path:
    sys.path.insert(0, str(MOD_DIR))

from src.bridge.actuation_safety_reflex_bridge import (
    CAN_ID_ASIL_D_TERRAIN_INTERRUPT,
    CAN_ID_TERRAIN_TELEMETRY,
    CANFDPacket,
    SOMEIPHeader,
    TerrainActuationReflexBridge,
)


def test_nominal_terrain_telemetry():
    """[門禁 1/5] 常規地形 CAN-FD 遙測封包 (0x4F0) 與非接管驗證"""
    bridge = TerrainActuationReflexBridge(enable_telemetry_broadcast=False)
    cmd = bridge.process_terrain_dynamics(
        canopy_deflection_rad=0.25,
        ripple_amplitude_m=0.015,
        terrain_friction_mu=0.62,
    )

    assert cmd.is_emergency_interrupt is False
    assert cmd.is_pilot_override is False
    assert cmd.diff_lock_engaged is False
    assert cmd.damping_factor == 1.0
    assert cmd.status == "NOMINAL_TERRAIN_CLEARANCE"
    assert cmd.canfd_packet.arbitration_id == CAN_ID_TERRAIN_TELEMETRY
    assert len(cmd.canfd_packet.payload) == 64
    assert len(cmd.canfd_packet.pack()) == 80


def test_gale_canopy_deflection_interrupt():
    """[門禁 2/5] 樹冠強風彎折超限 (>45 deg) ASIL-D 硬體中斷與懸吊抬升驗證"""
    bridge = TerrainActuationReflexBridge(enable_telemetry_broadcast=False)
    cmd = bridge.process_terrain_dynamics(
        canopy_deflection_rad=0.88,  # > 0.7854 rad
        ripple_amplitude_m=0.04,
        terrain_friction_mu=0.50,
    )

    assert cmd.is_emergency_interrupt is True
    assert cmd.is_pilot_override is True
    assert cmd.diff_lock_engaged is True
    assert cmd.suspension_lift_mm == 50.0
    assert cmd.damping_factor == 1.35
    assert "CRITICAL_CANOPY_GALE" in cmd.status
    assert cmd.canfd_packet.arbitration_id == CAN_ID_ASIL_D_TERRAIN_INTERRUPT


def test_mud_traction_loss_crawl_speed():
    """[門禁 3/5] 泥濘土壤打滑 (mu < 0.18) 差速鎖死鎖與蠕行限速接管驗證"""
    bridge = TerrainActuationReflexBridge(enable_telemetry_broadcast=False)
    cmd = bridge.process_terrain_dynamics(
        canopy_deflection_rad=0.30,
        ripple_amplitude_m=0.02,
        terrain_friction_mu=0.12,  # 泥濘打滑
    )

    assert cmd.is_emergency_interrupt is True
    assert cmd.diff_lock_engaged is True
    assert cmd.crawl_speed_limit_kmh <= 15.0
    assert cmd.canfd_packet.arbitration_id == CAN_ID_ASIL_D_TERRAIN_INTERRUPT


def test_someip_terrain_service_header():
    """[門禁 4/5] SOME-IP 以太網 Service ID 0x0039 與通知類型驗證"""
    bridge = TerrainActuationReflexBridge(enable_telemetry_broadcast=False)
    cmd = bridge.process_terrain_dynamics(
        canopy_deflection_rad=0.20,
        ripple_amplitude_m=0.01,
        terrain_friction_mu=0.68,
    )

    header = SOMEIPHeader.unpack(cmd.someip_packet[:16])
    assert header.service_id == 0x0039
    assert header.method_id == 0x0001
    assert header.client_id == 0x0100


def test_zdr_and_audit_hash():
    """[門禁 5/5] 2-Pass ZDR 清零與 SHA-256 不可篡改收執驗證"""
    bridge = TerrainActuationReflexBridge(enable_telemetry_broadcast=False)
    cmd = bridge.process_terrain_dynamics(
        canopy_deflection_rad=0.82,
        ripple_amplitude_m=0.03,
        terrain_friction_mu=0.15,
    )

    assert len(cmd.audit_hash) == 64
    unpacked_can = CANFDPacket.unpack(cmd.canfd_packet.pack())
    assert unpacked_can.arbitration_id == cmd.canfd_packet.arbitration_id
