"""
Pytest Suite for Three Anti-Regression Governance Laws (Sec 3.5.01 ~ 3.5.03).
Validates:
1. LAW-HIL-MANDATORY-TRACE: Physical HIL hardware trace requirement.
2. LAW-MOD-DEDUP-REGISTRY: Anti-duplication & deprecated dependency block.
3. LAW-MCP-CONTRACT-FREEZE: MCP 2026-07-28 schema, 1-to-1 isolation & 0.00MB ZDR.
Pure ASCII compliant. Line length <= 100 characters.
"""

from src.kernels.governance_anti_regression_gate import AntiRegressionGate


def test_law_3_5_01_hil_trace_admission_and_violation():
    # Positive Case: Compliant Automotive module with real HIL trace
    manifest_ok = {
        "module_id": "PG-MOD-45-VEHICLE-INTERFACE",
        "domain": "AUTOMOTIVE_ASIL_D",
        "hil_hardware_trace": {
            "bus_interface": "CAN-FD_64B_PCAN",
            "oscilloscope_or_can_log_hash": "SHA256:88F2A14392B7",
            "measured_jitter_us": 12.4,
        },
    }
    res_ok = AntiRegressionGate.validate_module_admission(manifest_ok)
    assert res_ok["admitted"] is True
    assert res_ok["violations"] == []

    # Negative Case: Automotive module missing HIL physical evidence
    manifest_fail = {
        "module_id": "PG-MOD-99-MOCK-FOC",
        "domain": "AUTOMOTIVE_ASIL_D",
        "hil_hardware_trace": {},
    }
    res_fail = AntiRegressionGate.validate_module_admission(manifest_fail)
    assert res_fail["admitted"] is False
    assert any("VIOLATION_SEC_3_5_01" in v for v in res_fail["violations"])


def test_law_3_5_02_dedup_and_deprecated_dependency():
    # Negative Case 1: Re-inventing the wheel (duplicate capability tag)
    manifest_dup = {
        "module_id": "PG-MOD-NEW-WIDGET",
        "domain": "SOFTWARE",
        "capability_tags": ["vram_guard_telemetry"],  # Owned by PG-MOD-47
    }
    res_dup = AntiRegressionGate.validate_module_admission(manifest_dup)
    assert res_dup["admitted"] is False
    assert any("DUPLICATE_CAPABILITY" in v for v in res_dup["violations"])

    # Negative Case 2: Relying on deprecated legacy dependencies
    manifest_dep = {
        "module_id": "PG-MOD-REPORT-TOOL",
        "domain": "SOFTWARE",
        "dependencies": ["legacy_v1_ppt_exporter"],
    }
    res_dep = AntiRegressionGate.validate_module_admission(manifest_dep)
    assert res_dep["admitted"] is False
    assert any("DEPRECATED_DEPENDENCY" in v for v in res_dep["violations"])


def test_law_3_5_03_mcp_contract_freeze_and_isolation():
    # Positive Case: Compliant MCP Server
    manifest_mcp_ok = {
        "module_id": "PHANToM-SOVEREIGN-MCP-SERVER",
        "domain": "SOFTWARE",
        "exposes_external_mcp": True,
        "mcp_contract": {
            "protocol_version": "2026-07-28",
            "one_to_one_process_isolation": True,
            "zdr_residual_mb": 0.00,
        },
    }
    res_ok = AntiRegressionGate.validate_module_admission(manifest_mcp_ok)
    assert res_ok["admitted"] is True

    # Negative Case: Old protocol, unisolated, non-zero memory residual
    manifest_mcp_bad = {
        "module_id": "UNSAFE-MCP-BRIDGE",
        "domain": "SOFTWARE",
        "exposes_external_mcp": True,
        "mcp_contract": {
            "protocol_version": "2024-01-01",  # Outdated
            "one_to_one_process_isolation": False,  # Leaky
            "zdr_residual_mb": 14.50,  # Residual leak
        },
    }
    res_bad = AntiRegressionGate.validate_module_admission(manifest_mcp_bad)
    assert res_bad["admitted"] is False
    assert len(res_bad["violations"]) == 3
    assert any("INVALID_MCP_VERSION" in v for v in res_bad["violations"])
    assert any("UNISOLATED_MCP_SERVER" in v for v in res_bad["violations"])
    assert any("ZDR_RESIDUAL_NON_ZERO" in v for v in res_bad["violations"])


def test_all_three_laws_combined_clean_admission():
    manifest_flawless = {
        "module_id": "PG-MOD-52-SOVEREIGN-ACTUATOR",
        "domain": "PHYSICAL_ACTUATION",
        "hil_hardware_trace": {
            "bus_interface": "SPI_DMA_32MBPS",
            "oscilloscope_or_can_log_hash": "SHA256:FF771122AA55",
        },
        "capability_tags": ["high_speed_spi_dma_actuator"],
        "dependencies": ["lib_embedded_hal_v2"],
        "exposes_external_mcp": True,
        "mcp_contract": {
            "protocol_version": "2026-07-28",
            "one_to_one_process_isolation": True,
            "zdr_residual_mb": 0.00,
        },
    }
    res = AntiRegressionGate.validate_module_admission(manifest_flawless)
    assert res["admitted"] is True
    assert res["violation_count"] == 0
