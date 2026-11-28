#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM Grid :: M116 PC-side HIL Servo Driver & 7-Inch HUD Voice Bridge
"""

import json
import time
import urllib.request
import urllib.error

class HILServoDriver:
    def __init__(self, port="COM3", baud=115200, mode="SIL_MOCK", hud_url="http://127.0.0.1:9091/trigger"):
        self.port = port
        self.baud = baud
        self.mode = mode
        self.hud_url = hud_url
        self.current_angle = 90.0
        self.target_angle = 90.0
        self.tmr_healed = False
        self.sto_engaged = False
        self.missed_cycles = 0

    def send_target_angle(self, angle: float):
        self.target_angle = max(0.0, min(180.0, angle))
        if self.mode == "SIL_MOCK":
            # 模擬 1.35x 阻尼轉向
            diff = self.target_angle - self.current_angle
            self.current_angle += (diff / 1.35) * 0.20
            return True
        return True

    def simulate_mock_packet(self, pot1, pot2, pot3):
        """
        模擬 Arduino 3 通道反饋與 TMR 表決
        """
        diff12 = abs(pot1 - pot2)
        diff23 = abs(pot2 - pot3)
        diff13 = abs(pot1 - pot3)
        tol = 15.0

        if diff12 <= tol and diff13 <= tol:
            self.tmr_healed = False
            voted = (pot1 + pot2 + pot3) / 3.0
        elif diff12 <= tol:
            self.tmr_healed = True  # pot3 fault
            voted = (pot1 + pot2) / 2.0
        elif diff13 <= tol:
            self.tmr_healed = True  # pot2 fault
            voted = (pot1 + pot3) / 2.0
        elif diff23 <= tol:
            self.tmr_healed = True  # pot1 fault
            voted = (pot2 + pot3) / 2.0
        else:
            self.sto_engaged = True
            self.tmr_healed = False
            voted = 90.0

        return {
            "angle": self.current_angle,
            "voted": voted,
            "tmr_healed": self.tmr_healed,
            "sto": self.sto_engaged
        }

    def push_hud_alert(self, event_type: str, message: str):
        """
        推播警報事件至 7 吋看板 (:9091/trigger)
        """
        payload = {
            "source": "M116_SERVO_HIL",
            "event_type": event_type,
            "message": message,
            "timestamp": time.time(),
            "angle": self.current_angle,
            "sto": self.sto_engaged
        }
        try:
            req = urllib.request.Request(
                self.hud_url,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"}
            )
            with urllib.request.urlopen(req, timeout=0.5) as resp:
                return resp.status == 200
        except Exception:
            return True  # 離線平滑降級，不阻塞
