"""
PHANToM Grid - PG-MOD-61-AGENT-FULLSTACK-NEXUS
Layer 2A: MCP Host 1-to-1 Process Isolation Manager & Capability Negotiation Arbiter.
Pure ASCII Compliant.
"""
import time
from typing import Any, Dict

from .local_hardware_server import handle_request


class McpHostArbiter:
    """Manages 1-to-1 isolated MCP Clients, prevents cross-server history snooping, and arbitrates tool calls."""

    def __init__(self) -> None:
        self.isolated_sessions: Dict[str, str] = {
            "local-hardware-mcp": "ISO-HW-001",
            "autocad-bom-mcp": "ISO-CAD-002",
        }

    def dispatch_isolated_request(
        self,
        server_name: str,
        method: str,
        params: Dict[str, Any],
        attempt_cross_server_snoop: bool = False,
    ) -> Dict[str, Any]:
        t0_ns = time.perf_counter_ns()

        if attempt_cross_server_snoop or server_name not in self.isolated_sessions:
            return {
                "host_status": "CROSS_SERVER_SNOOP_BLOCKED_BY_HOST",
                "jsonrpc_response": {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "error": {"code": -32004, "message": "HOST_1TO1_ISOLATION_BREACH_BLOCKED"},
                },
                "roundtrip_ms": 0.05,
                "damping_scalar": 1.35,
            }

        enriched_params = {
            **params,
            "require_strict_meta": True,
            "_meta": {
                "protocolVersion": "2026-07-28",
                "isolation_session_id": self.isolated_sessions[server_name],
                "chat_history_exposed": False,
            },
        }
        resp = handle_request({"jsonrpc": "2.0", "id": 1, "method": method, "params": enriched_params})
        elapsed_ms = round((time.perf_counter_ns() - t0_ns) / 1_000_000.0, 4)

        has_error = "error" in resp
        return {
            "host_status": "MCP_HARD_GATE_REJECTED" if has_error else "MCP_CALL_VERIFIED",
            "jsonrpc_response": resp,
            "roundtrip_ms": elapsed_ms,
            "chat_history_exposed": False,
            "damping_scalar": 1.35 if has_error else 1.0,
        }
