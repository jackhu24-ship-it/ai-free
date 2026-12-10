# -*- coding: utf-8 -*-
"""Phase 1 & 2: IEEE 802.3af/at/bt PoE Signature, Cable Length, 120W Budget & VLAN Isolation Arbitrator."""

from __future__ import annotations

import math
from typing import Any, Dict, List

POE_TOTAL_BUDGET_W = 120.0
POE_WARN_BUDGET_W = 96.0  # 80% of 120W
RIGID_DAMPING = 1.35


class PoESafetyError(ValueError):
    pass


class PoETopologyArbitrator:
    def classify_standard(self, requested_w: float) -> str:
        if requested_w <= 15.4:
            return "802.3af"
        if requested_w <= 30.0:
            return "802.3at"
        if requested_w <= 90.0:
            return "802.3bt"
        raise PoESafetyError(f"Requested PoE power {requested_w:.1f}W exceeds IEEE 802.3bt 90.0W port limit")

    def audit_and_allocate(self, ports: List[Dict[str, Any]], force_damp: bool = False) -> Dict[str, Any]:
        if not ports:
            raise PoESafetyError("Empty PoE port topology")

        allocated_ports: List[Dict[str, Any]] = []
        rate_degraded_count = 0

        for p in ports:
            port_id = str(p.get("port_id", "P1"))
            pd_kohm = float(p.get("pd_kohm", 25.0))
            cable_m = float(p.get("cable_m", 30.0))
            req_w = float(p.get("requested_w", 15.4))
            vlan = str(p.get("vlan", "CAMERA_VLAN_20"))
            bridge_host = bool(p.get("bridge_to_host_internet", False))
            priority = int(p.get("priority", 2))  # 1=critical, 2=normal, 3=low

            if not (math.isfinite(pd_kohm) and math.isfinite(cable_m) and math.isfinite(req_w)):
                raise PoESafetyError(f"NaN/Inf telemetry on port {port_id}")

            # Gate A: 25kOhm IEEE 802.3 PD signature detection [23.75, 26.25] kOhm
            if not (23.75 <= pd_kohm <= 26.25):
                raise PoESafetyError(f"Port {port_id} invalid PD signature {pd_kohm:.2f} kOhm (non-PoE device protected)")

            # Gate B: Cable length <= 100m & >85m rate-degradation guard
            if cable_m <= 0.0 or cable_m > 100.0:
                raise PoESafetyError(f"Port {port_id} cable length {cable_m:.1f}m exceeds 100.0m Ethernet/PoE limit")
            link_mbps = 100 if cable_m > 85.0 else 1000
            if link_mbps == 100:
                rate_degraded_count += 1

            # Gate C: Camera VLAN vs Host/Internet VLAN strict isolation
            if "CAMERA" in vlan.upper() and bridge_host:
                raise PoESafetyError(f"VLAN isolation violation on {port_id}: Camera VLAN cannot bridge to Host/Internet")

            std = self.classify_standard(req_w)
            # Cable DC loop voltage drop estimate (54V PSE, ~0.188 Ohm/m loop for Cat5e)
            current_a = req_w / 54.0
            v_drop = current_a * (0.188 * cable_m)

            allocated_ports.append({
                "port_id": port_id,
                "standard": std,
                "requested_w": req_w,
                "allocated_w": req_w,
                "cable_m": cable_m,
                "link_mbps": link_mbps,
                "v_drop_v": round(v_drop, 3),
                "priority": priority,
                "vlan": vlan,
            })

        total_w = sum(x["allocated_w"] for x in allocated_ports)
        budget_damped = False

        # Gate D: >=96W (80%) or hysteresis damping -> prune low-priority ports by 1.35x
        if total_w >= POE_WARN_BUDGET_W or force_damp:
            budget_damped = True
            for x in sorted(allocated_ports, key=lambda item: item["priority"], reverse=True):
                if x["priority"] >= 2:
                    x["allocated_w"] = round(x["allocated_w"] / RIGID_DAMPING, 2)
            total_w = round(sum(x["allocated_w"] for x in allocated_ports), 2)

        if total_w > POE_TOTAL_BUDGET_W:
            raise PoESafetyError(f"PoE power budget meltdown: {total_w:.2f}W > {POE_TOTAL_BUDGET_W:.1f}W after shedding")

        return {
            "port_count": len(allocated_ports),
            "total_allocated_w": round(total_w, 2),
            "budget_utilization_pct": round((total_w / POE_TOTAL_BUDGET_W) * 100.0, 2),
            "budget_damped": budget_damped,
            "rate_degraded_ports": rate_degraded_count,
            "ports": allocated_ports,
        }
