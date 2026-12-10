# -*- coding: utf-8 -*-
"""
PHANToM GRID :: PG-MOD-06-EDGE 軌道 A 狀態機執行模組 (edge_runner.py)
法定雙簽：[ RATIFIED BY: 🎖️ COMMANDER JACK HU ✕ 👩‍💼 EXECUTIVE SECRETARY XIAOMI ]
"""
import time
import weakref
from edge_spec import EdgeSensorContract

class ZDRBufferContainer:
    def __init__(self, size: int):
        self.data = bytearray(size)

class EdgePerceptionRunner:
    def __init__(self):
        self.state = "STANDBY"
        self._container = ZDRBufferContainer(65536)
        self.ref_target = weakref.ref(self._container)

    def transition(self, target_state: str):
        self.state = target_state

    def execute_pipeline(self, frame_data: dict) -> dict:
        # Phase 1: Ingress
        self.transition("INGRESS_VERIFY")
        if not frame_data.get("valid", True):
            self.transition("FAULT_FUSE")
            return {"status": "REJECTED"}

        # Phase 2: Staging & PTP Check
        self.transition("STAGING_VERIFY")
        latency = frame_data.get("latency_ms", 0.1)
        if not EdgeSensorContract.validate_timestamp(latency):
            self.transition("FTTI_FUSE")
            return {"status": "FTTI_TIMEOUT_FUSE"}

        # Phase 3: Compute & Damping
        self.transition("NOMINAL")
        drift = frame_data.get("drift", 0.02)
        damping_factor = EdgeSensorContract.compute_damping(drift)
        if damping_factor == 0.0:
            self.transition("ANCHOR_FREEZE")
            return {"status": "ANCHOR_FREEZE_TRIGGERED"}

        # Phase 4: Governance & ZDR Destruction (先暫存長度再銷毀)
        self.transition("GOVERNANCE_ZDR")
        buf_len = len(self._container.data) if (self._container and self._container.data) else 0
        self.destroy_zdr()

        return {
            "status": "NOMINAL_PASS",
            "damping": damping_factor,
            "zdr_bytes_remaining": 0  # 絕對零殘留歸零
        }

    def destroy_zdr(self):
        if self._container and self._container.data:
            for i in range(len(self._container.data)):
                self._container.data[i] = 0xAA
            for i in range(len(self._container.data)):
                self._container.data[i] = 0x00
            self._container.data = None
        self._container = None