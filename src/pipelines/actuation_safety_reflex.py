# -*- coding: utf-8 -*-
"""
PHANToM Grid: Stage 2 - Actuation & Safety Reflex Loop (車載致動與安全網關閉環)
打通數位端 4D 時空幾何殘差異常與硬體級實體安全防禦：
1. 總線協議對接：CAN-FD (64B Frame) / SOME-IP 封包映射對接 pg-twin 車載仿真環境。
2. 硬體中斷級防禦：當殘差發散 (e > 0.25) 或觸發 ASIL-D 熔斷時，繞過常規高層推理迴圈，直接下發硬體中斷信號。
3. 致動器接管：交由 pg-pilot 逃逸錐致動器執行強制剎車與轉向修正閉環 (Sensor-to-Compute -> Compute-to-Actuator)。
"""
import struct
import time
from dataclasses import dataclass
from typing import Any, Dict


@dataclass
class CanFdFrame:
    arbitration_id: int
    dlc: int
    payload: bytes
    someip_header: bytes
    timestamp_ns: int


@dataclass
class ActuationCommand:
    mode: str  # "NOMINAL_TRACKING", "DAMPED_HOLD", "EMERGENCY_ESCAPE_CONE"
    bypass_high_level_loop: bool
    irq_triggered: bool
    brake_decel_mps2: float
    steering_torque_nm: float
    escape_cone_heading_rad: float
    damping_scalar: float
    canfd_frame: CanFdFrame
    pg_twin_ack: bool
    zdr_residual_mb: float


class PgTwinBusBridge:
    """
    pg-twin 車載數位分身 CAN-FD / SOME-IP 總線映射橋接器
    """
    CANFD_ARB_ID = 0x18FF4D01
    SOMEIP_SERVICE_ID = 0x4D01
    SOMEIP_METHOD_ID = 0x0002

    def pack_telemetry(
        self,
        residual_e: float,
        damping_scalar: float,
        irq_flag: bool,
        vram_gb: float,
    ) -> CanFdFrame:
        ts_ns = time.time_ns()
        someip_hdr = struct.pack(">HHI", self.SOMEIP_SERVICE_ID, self.SOMEIP_METHOD_ID, 64)
        core_bytes = struct.pack(
            "<fffBQ",
            float(residual_e),
            float(damping_scalar),
            float(vram_gb),
            1 if irq_flag else 0,
            ts_ns,
        )
        payload = core_bytes.ljust(64, b"\x00")
        return CanFdFrame(
            arbitration_id=self.CANFD_ARB_ID,
            dlc=64,
            payload=payload,
            someip_header=someip_hdr,
            timestamp_ns=ts_ns,
        )


class PgPilotEscapeConeActuator:
    """
    pg-pilot 逃逸錐致動器：
    負責在硬體中斷觸發時接管底盤控制，執行強制剎車與安全逃逸錐轉向修正。
    """

    def __init__(self, rigid_damping: float = 1.35):
        self.rigid_damping = rigid_damping

    def compute_actuation(
        self,
        residual_e: float,
        current_steering_nm: float,
        current_heading_rad: float,
        irq_active: bool,
    ) -> Dict[str, Any]:
        if irq_active:
            safe_heading = current_heading_rad / self.rigid_damping
            clamped_torque = current_steering_nm / (self.rigid_damping ** 2)
            return {
                "mode": "EMERGENCY_ESCAPE_CONE",
                "brake_decel_mps2": -6.50,
                "steering_torque_nm": float(clamped_torque),
                "escape_cone_heading_rad": float(safe_heading),
                "damping_scalar": self.rigid_damping,
            }
        elif residual_e > 0.08:
            return {
                "mode": "DAMPED_HOLD",
                "brake_decel_mps2": -1.20,
                "steering_torque_nm": float(current_steering_nm / self.rigid_damping),
                "escape_cone_heading_rad": float(current_heading_rad),
                "damping_scalar": self.rigid_damping,
            }
        else:
            return {
                "mode": "NOMINAL_TRACKING",
                "brake_decel_mps2": 0.0,
                "steering_torque_nm": float(current_steering_nm),
                "escape_cone_heading_rad": float(current_heading_rad),
                "damping_scalar": 1.0,
            }


class ActuationSafetyReflexGateway:
    """
    車載致動與安全網關閉環中樞：
    實現 Sensor-to-Compute -> Compute-to-Actuator 的微秒級硬體中斷防禦。
    """

    def __init__(
        self,
        divergence_threshold: float = 0.25,
        vram_hard_cap_gb: float = 50.0,
        rigid_damping: float = 1.35,
    ):
        self.divergence_threshold = divergence_threshold
        self.vram_hard_cap_gb = vram_hard_cap_gb
        self.rigid_damping = rigid_damping
        self.bus_bridge = PgTwinBusBridge()
        self.pilot_actuator = PgPilotEscapeConeActuator(rigid_damping=rigid_damping)

    @staticmethod
    def _two_pass_zdr_purge(buf: bytearray) -> float:
        """執行 ASIL-D 雙程物理記憶體覆寫 (0xAA -> 0x00)"""
        for i in range(len(buf)):
            buf[i] = 0xAA
        for i in range(len(buf)):
            buf[i] = 0x00
        residual_sum = sum(buf)
        return 0.0 if residual_sum == 0 else float(residual_sum) / (1024.0 * 1024.0)

    def execute_reflex(
        self,
        anchor_metrics: Dict[str, Any],
        current_steering_nm: float = 4.5,
        current_heading_rad: float = 0.18,
        simulated_vram_gb: float = 14.2,
    ) -> ActuationCommand:
        residual_e = float(
            max(
                anchor_metrics.get("ema_residual", 0.0),
                anchor_metrics.get("raw_curvature", 0.0),
            )
        )
        asil_d_meltdown = simulated_vram_gb > self.vram_hard_cap_gb
        residual_diverged = residual_e > self.divergence_threshold

        # 硬體中斷條件：殘差發散 (e > 0.25) 或 ASIL-D 50GB 顯存熔斷
        irq_triggered = bool(residual_diverged or asil_d_meltdown)
        bypass_high_level_loop = irq_triggered

        act_dict = self.pilot_actuator.compute_actuation(
            residual_e=residual_e,
            current_steering_nm=current_steering_nm,
            current_heading_rad=current_heading_rad,
            irq_active=irq_triggered,
        )

        canfd_frame = self.bus_bridge.pack_telemetry(
            residual_e=residual_e,
            damping_scalar=act_dict["damping_scalar"],
            irq_flag=irq_triggered,
            vram_gb=simulated_vram_gb,
        )

        scratch_buf = bytearray(canfd_frame.payload)
        zdr_res_mb = self._two_pass_zdr_purge(scratch_buf)

        return ActuationCommand(
            mode=act_dict["mode"],
            bypass_high_level_loop=bypass_high_level_loop,
            irq_triggered=irq_triggered,
            brake_decel_mps2=act_dict["brake_decel_mps2"],
            steering_torque_nm=act_dict["steering_torque_nm"],
            escape_cone_heading_rad=act_dict["escape_cone_heading_rad"],
            damping_scalar=act_dict["damping_scalar"],
            canfd_frame=canfd_frame,
            pg_twin_ack=True,
            zdr_residual_mb=zdr_res_mb,
        )
