"""
PHANToM Grid - PG-MOD-61-AGENT-FULLSTACK-NEXUS
Dedicated Test Suite 2: test_mcp_protocol_isolation.py
Verifies JSON-RPC 2.0 2026-07-28 server/discover, 1-to-1 Host isolation, -32001 >85Nm gate, and -32002 deprecated block.
Pure ASCII Compliant.
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.mcp_bridge.mcp_host_arbiter import McpHostArbiter


def test_mcp_protocol_isolation() -> None:
    arbiter = McpHostArbiter()

    # 1. Capability negotiation (server/discover)
    r_disc = arbiter.dispatch_isolated_request("local-hardware-mcp", "server/discover", {})
    assert r_disc["host_status"] == "MCP_CALL_VERIFIED"
    assert r_disc["jsonrpc_response"]["result"]["protocolVersion"] == "2026-07-28"
    assert r_disc["roundtrip_ms"] < 5.0

    # 2. Read-only resource (telemetry://motor/status)
    r_res = arbiter.dispatch_isolated_request(
        "local-hardware-mcp", "resources/read", {"uri": "telemetry://motor/status"}
    )
    assert r_res["host_status"] == "MCP_CALL_VERIFIED"

    # 3. Over-torque tool call (> 85.0 Nm) -> -32001 Hard Gate Violation
    r_torq = arbiter.dispatch_isolated_request(
        "local-hardware-mcp",
        "tools/call",
        {"name": "set_target_torque", "arguments": {"torque_nm": 95.0}},
    )
    assert r_torq["host_status"] == "MCP_HARD_GATE_REJECTED"
    assert r_torq["jsonrpc_response"]["error"]["code"] == -32001

    # 4. Deprecated primitive (sampling/createMessage) -> -32002 Blocked
    r_dep = arbiter.dispatch_isolated_request("local-hardware-mcp", "sampling/createMessage", {})
    assert r_dep["jsonrpc_response"]["error"]["code"] == -32002

    # 5. Cross-server chat history snoop -> Blocked by 1-to-1 Host Isolation
    r_snoop = arbiter.dispatch_isolated_request(
        "local-hardware-mcp", "resources/read", {}, attempt_cross_server_snoop=True
    )
    assert r_snoop["host_status"] == "CROSS_SERVER_SNOOP_BLOCKED_BY_HOST"


if __name__ == "__main__":
    test_mcp_protocol_isolation()
    print("[ TEST_MCP_PROTOCOL_ISOLATION 100% PASS ]")
