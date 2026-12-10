"""
PHANToM Grid - Anti-Regression Governance Gate (Sec 3.5.01 ~ 3.5.03)
Enforces:
1. LAW-HIL-MANDATORY-TRACE: Physical HIL hardware evidence for safety/physical modules.
2. LAW-MOD-DEDUP-REGISTRY: Zero duplicate capability tags & deprecated dependency block.
3. LAW-MCP-CONTRACT-FREEZE: MCP 2026-07-28 schema, 1-to-1 isolation & 0.00MB ZDR.
Strictly Pure ASCII Compliant per Section 3.4.24. Line length <= 100 characters.
"""

from typing import Dict, List, Any, Set

REGISTERED_CAPABILITIES: Dict[str, str] = {
    "vram_guard_telemetry": "PG-MOD-47-TELEMETRY-DASHBOARD",
    "dual_track_pitch_report": "PG-MOD-73-PITCH-ENGINE",
    "spinal_reflex_foc": "PG-MOD-51-RUST-SPINAL-FOC",
    "kicad_socketcan_hil": "PG-MOD-28-KICAD",
    "agent_vigil_loop_guard": "PG-MOD-24-VIGIL",
    "cad_harness_true_geom": "PG-MOD-38-GROUND-TRUTH-HARNESS",
    "cad_component_4layer_bom": "PG-MOD-36-COMPONENT",
    "interactive_dynamic_diagram": "PG-MOD-31-DYNAMIC-DIAGRAM",
    "sovereign_mcp_gateway": "PHANToM-SOVEREIGN-MCP-SERVER",
}

DEPRECATED_MODULES: Set[str] = {
    "legacy_v1_ppt_exporter",
    "standalone_vram_poller_old",
    "early_4d_spatiotemporal_anchor_v0",
    "unisolated_mcp_bridge_v1",
}


class AntiRegressionGate:
    """
    Enforces the Three Highest Anti-Regression Constitutional Laws:
    - Sec 3.5.01: LAW-HIL-MANDATORY-TRACE
    - Sec 3.5.02: LAW-MOD-DEDUP-REGISTRY
    - Sec 3.5.03: LAW-MCP-CONTRACT-FREEZE
    """

    @staticmethod
    def validate_module_admission(manifest: Dict[str, Any]) -> Dict[str, Any]:
        violations: List[str] = []
        mod_id = str(manifest.get("module_id", "UNKNOWN"))
        domain = str(manifest.get("domain", "SOFTWARE")).upper()

        # -----------------------------------------------------------------
        # Law 3.5.01: Mandatory Physical HIL Trace for Safety/Physical Domains
        # -----------------------------------------------------------------
        safety_domains = (
            "AUTOMOTIVE_ASIL_D",
            "DEFENSE_MIL_STD",
            "AEROSPACE_DAL_A",
            "PHYSICAL_ACTUATION",
        )
        if domain in safety_domains:
            hil_trace = manifest.get("hil_hardware_trace", {})
            has_bus = bool(hil_trace and hil_trace.get("bus_interface"))
            has_hash = bool(hil_trace and hil_trace.get("oscilloscope_or_can_log_hash"))
            if not has_bus or not has_hash:
                violations.append(
                    f"{mod_id}:VIOLATION_SEC_3_5_01_MISSING_PHYSICAL_HIL_TRACE"
                )

        # -----------------------------------------------------------------
        # Law 3.5.02: Anti-Duplication & Deprecated Dependency Block
        # -----------------------------------------------------------------
        for cap in manifest.get("capability_tags", []):
            owner = REGISTERED_CAPABILITIES.get(cap)
            if owner and owner != mod_id:
                violations.append(
                    f"{mod_id}:VIOLATION_SEC_3_5_02_DUPLICATE_CAPABILITY({cap}->USE_{owner})"
                )

        for dep in manifest.get("dependencies", []):
            if dep in DEPRECATED_MODULES:
                violations.append(
                    f"{mod_id}:VIOLATION_SEC_3_5_02_DEPRECATED_DEPENDENCY({dep})"
                )

        # -----------------------------------------------------------------
        # Law 3.5.03: MCP 2026-07-28 Contract Freeze & 1-to-1 Isolation
        # -----------------------------------------------------------------
        if manifest.get("exposes_external_mcp", False):
            mcp_spec = manifest.get("mcp_contract", {})
            if mcp_spec.get("protocol_version") != "2026-07-28":
                violations.append(
                    f"{mod_id}:VIOLATION_SEC_3_5_03_INVALID_MCP_VERSION"
                )
            if not mcp_spec.get("one_to_one_process_isolation", False):
                violations.append(
                    f"{mod_id}:VIOLATION_SEC_3_5_03_UNISOLATED_MCP_SERVER"
                )
            residual = float(mcp_spec.get("zdr_residual_mb", 99.0))
            if residual != 0.00:
                violations.append(
                    f"{mod_id}:VIOLATION_SEC_3_5_03_ZDR_RESIDUAL_NON_ZERO"
                )

        return {
            "module_id": mod_id,
            "admitted": len(violations) == 0,
            "violations": violations,
            "violation_count": len(violations),
        }
