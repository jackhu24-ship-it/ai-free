"""
PHANToM Grid - PG-MOD-59-INDUSTRIAL-AGENT-CAD-HAL-NEXUS
Pillar 2: MCP 2026-07-28 Stateless Industrial Hardware-in-the-Loop (HIL) & Safety Envelope Gateway.
Pure ASCII Compliant.
"""
from typing import Any, Dict


class McpIndustrialHalGateway:
    """Enforces MCP 2026-07-28 stateless _meta rules and clamps physical torque (<=85Nm) and voltage (<=48V)."""

    MAX_TORQUE_NM = 85.0
    MAX_VOLTAGE_V = 48.0
    DEPRECATED_METHODS = {"sampling/createMessage", "roots/list"}

    def execute_hal_command(self, task_id: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        mcp_method = str(payload.get("mcp_method", "tools/call"))
        has_stateless_meta = bool(payload.get("mcp_stateless_meta", True))
        req_torque = float(payload.get("requested_torque_nm", 42.0))
        req_voltage = float(payload.get("requested_voltage_v", 24.0))

        if mcp_method in self.DEPRECATED_METHODS or not has_stateless_meta:
            return {
                "hal_status": "MCP_DEPRECATED_OR_STATEFUL_REJECTED",
                "jsonrpc_error_code": -32001,
                "mcp_method": mcp_method,
                "clamped_torque_nm": 0.0,
                "clamped_voltage_v": 0.0,
                "envelope_clamped": True,
                "damping_scalar": 1.35,
            }

        torque_clamped = req_torque > self.MAX_TORQUE_NM
        voltage_clamped = req_voltage > self.MAX_VOLTAGE_V
        safe_torque = min(max(0.0, req_torque), self.MAX_TORQUE_NM)
        safe_voltage = min(max(0.0, req_voltage), self.MAX_VOLTAGE_V)

        return {
            "hal_status": "HAL_ENVELOPE_CLAMPED_SAFE" if (torque_clamped or voltage_clamped) else "HAL_ACTUATION_NOMINAL",
            "jsonrpc_error_code": 0,
            "mcp_method": mcp_method,
            "clamped_torque_nm": round(safe_torque, 2),
            "clamped_voltage_v": round(safe_voltage, 2),
            "envelope_clamped": torque_clamped or voltage_clamped,
            "damping_scalar": 1.35 if (torque_clamped or voltage_clamped) else 1.0,
        }
