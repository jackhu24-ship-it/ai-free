"""
Pytest Suite for Step 3: FastMCP / MCP 2026 Sovereign Server & Tools.
Validates:
1. Standard MCP Protocol 2026-07-28 Manifest & Tool Discovery.
2. Tool 1: Spec-First 4-Charts & 1-Table Blueprint Generator (0% CJK).
3. Tool 2: 50GB VRAM Breaker & 20Hz Telemetry Guard.
4. Tool 3: AutoCAD Ground-Truth Harness & 4-Layer BOM Costing.
5. Tool 4: 2-Pass ZDR Memory Purge (0.00MB) & WORM Receipt.
Pure ASCII compliant. Line length <= 100 characters.
"""

from src.mcp_servers.phantom_sovereign_mcp_server import PhantomSovereignMCPServer


def test_mcp_manifest_schema():
    server = PhantomSovereignMCPServer()
    manifest = server.get_manifest()
    assert manifest["name"] == "phantom-sovereign-mcp"
    assert manifest["protocol_version"] == "2026-07-28"
    assert len(manifest["tools"]) == 4
    tool_names = [t["name"] for t in manifest["tools"]]
    assert "phantom_spec_first_generate" in tool_names
    assert "phantom_vram_guard_status" in tool_names
    assert "phantom_cad_harness_bom" in tool_names
    assert "phantom_zdr_vault_purge" in tool_names


def test_tool_spec_first_generate():
    server = PhantomSovereignMCPServer()
    res = server.tool_spec_first_generate(
        title="Automotive Inverter Controller",
        domain="PowerElectronics",
        node_count=4,
    )
    assert res["status"] == "SPEC_FIRST_GENERATED"
    assert "01_system_topology" in res["charts"]
    assert "02_lifecycle_sequence" in res["charts"]
    assert "03_state_transition" in res["charts"]
    assert "04_safety_boundaries" in res["charts"]
    assert res["cjk_leak_ratio"] == 0.0


def test_tool_vram_guard_status_normal_and_overload():
    server = PhantomSovereignMCPServer()
    # Nominal case
    res_nom = server.tool_vram_guard_status(current_vram_mb=2048)
    assert res_nom["breaker_tripped"] is False
    assert res_nom["action"] == "NORMAL_TELEMETRY"

    # Meltdown overload case
    res_melt = server.tool_vram_guard_status(current_vram_mb=52000)
    assert res_melt["breaker_tripped"] is True
    assert res_melt["action"] == "E_STOP_MELTDOWN"


def test_tool_cad_harness_bom():
    server = PhantomSovereignMCPServer()
    res = server.tool_cad_harness_bom(
        harness_code="HARN-EV-911976",
        wire_count=12,
        target_vehicle="Model_Sovereign_EV",
    )
    assert res["harness_code"] == "HARN-EV-911976"
    assert res["wire_count"] == 12
    bom = res["bom_breakdown"]
    assert bom["layer_1_raw_conductors_usd"] == 12 * 1.85
    assert res["total_unit_cost_usd"] > 100.0
    assert res["ground_truth_cutoff_pass"] is True


def test_tool_zdr_vault_purge():
    server = PhantomSovereignMCPServer()
    res = server.tool_zdr_vault_purge(
        session_id="SESS-2026-NOV-19",
        caller_agent="Commander_Xiaomi",
    )
    assert res["status"] == "MEMORY_PURGED_SEALED"
    assert res["residual_mb"] == 0.00
    assert res["zero_trust_verified"] is True
    assert res["worm_receipt"].startswith("WORM-MCP-ZDR-")
