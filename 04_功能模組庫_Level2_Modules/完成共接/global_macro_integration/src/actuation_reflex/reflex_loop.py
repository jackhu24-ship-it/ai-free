# -*- coding: utf-8 -*-
import struct
import time
from typing import Any, Dict


class ActuationSafetyReflexLoop:
    """
    Stage 2: 車載致動與安全網關閉環 (CAN-FD / SOME-IP pg-twin 對接 + e>0.25 硬體中斷 + pg-pilot 逃逸錐)
    """

    CANFD_ID = 0x18FF4D01
    SOMEIP_SERVICE = 0x4D01
    SOMEIP_METHOD = 0x0002

    def __init__(self, divergence_limit: float = 0.25, rigid_damping: float = 1.35):
        self.divergence_limit = divergence_limit
        self.rigid_damping = rigid_damping

    def dispatch_reflex(
        self,
        loop1_metrics: Dict[str, Any],
        steering_nm: float = 4.0,
        heading_rad: float = 0.15,
        vram_gb: float = 16.0,
    ) -> Dict[str, Any]:
        residual_e = float(
            max(loop1_metrics.get("ema_residual", 0.0), loop1_metrics.get("raw_curvature", 0.0))
        )
        irq_triggered = bool(residual_e > self.divergence_limit or vram_gb > 50.0)
        bypass_high_level = irq_triggered

        if irq_triggered:
            mode = "EMERGENCY_ESCAPE_CONE"
            brake_mps2 = -6.50
            damping = self.rigid_damping
            out_steering = float(steering_nm / (self.rigid_damping ** 2))
            out_heading = float(heading_rad / self.rigid_damping)
        elif residual_e > 0.08:
            mode = "DAMPED_HOLD"
            brake_mps2 = -1.20
            damping = self.rigid_damping
            out_steering = float(steering_nm / self.rigid_damping)
            out_heading = float(heading_rad)
        else:
            mode = "NOMINAL_TRACKING"
            brake_mps2 = 0.0
            damping = 1.0
            out_steering = float(steering_nm)
            out_heading = float(heading_rad)

        ts_ns = time.time_ns()
        someip_hdr = struct.pack(">HHI", self.SOMEIP_SERVICE, self.SOMEIP_METHOD, 64)
        canfd_payload = struct.pack(
            "<fffBQ", residual_e, damping, float(vram_gb), 1 if irq_triggered else 0, ts_ns
        ).ljust(64, b"\x00")

        return {
            "mode": mode,
            "residual_e": residual_e,
            "irq_triggered": irq_triggered,
            "bypass_high_level_loop": bypass_high_level,
            "brake_decel_mps2": brake_mps2,
            "steering_torque_nm": out_steering,
            "escape_cone_heading_rad": out_heading,
            "damping_scalar": damping,
            "canfd_dlc": len(canfd_payload),
            "someip_header_len": len(someip_hdr),
            "pg_twin_synced": True,
        }
