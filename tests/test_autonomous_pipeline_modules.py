"""
Unit Tests for Autonomous Headquarters Pipeline Modules
Covers:
- FixedSevenFileModuleScaffolder
- AutonomousBrainDispatcher
- GoldenFourStepOfflinePipeline
- OneSecondAuditReceiptSigner
"""

import pytest
from scripts.fixed_seven_file_scaffolder import FixedSevenFileModuleScaffolder
from src.engine.autonomous_brain_dispatcher import AutonomousBrainDispatcher
from src.pipelines.golden_four_step_pipeline import GoldenFourStepOfflinePipeline
from src.governance.one_second_audit_signer import OneSecondAuditReceiptSigner

def test_fixed_seven_file_module_scaffolder():
    scaffolder = FixedSevenFileModuleScaffolder(workspace_root=".")
    manifest = scaffolder.generate_scaffold("rigidity_anchor", write_files=False)

    assert manifest["is_fixed_seven"] is True
    assert manifest["total_files"] == 7
    files = manifest["file_manifest"]
    assert "rigidity_anchor_spec.md" in files["spec_doc"]
    assert "rigidity_anchor_kernel.py" in files["kernel_code"]
    assert "rigidity_anchor.py" in files["module_class"]
    assert "test_rigidity_anchor_closure.py" in files["closure_test"]
    assert "rigidity_anchor_integration.py" in files["pipeline_integration"]
    assert "rigidity_anchor_zdr_audit.py" in files["zdr_audit"]
    assert "rigidity_anchor_task_spec.yaml" in files["task_spec_yaml"]

def test_autonomous_brain_dispatcher():
    dispatcher = AutonomousBrainDispatcher()

    # Case 1: Mathematical / tensor algorithm -> MODULE
    res_mod = dispatcher.classify_requirement(
        title="Spatiotemporal Rigidity Anchor",
        description="4D 剛體流形幾何約束與張量去噪算子"
    )
    assert res_mod["category"] == "MODULE"
    assert "src/engine" in res_mod["target_shelf"]

    # Case 2: Workflow / SOP -> SKILL
    res_skill = dispatcher.classify_requirement(
        title="Offline CI Deployment SOP",
        description="跨辦公室協同流程與多步驟一鍵部署指南"
    )
    assert res_skill["category"] == "SKILL"
    assert "skills" in res_skill["target_shelf"]

def test_golden_four_step_offline_pipeline():
    pipeline = GoldenFourStepOfflinePipeline(module_name="epipolar_critic")
    res = pipeline.run_full_pipeline()

    assert len(res["steps_completed"]) == 4
    assert res["ready_for_commander_tea_sign"] is True
    assert "[ ALL 4 TASKS PASSED - PRODUCTION READY ]" in res["final_signal"]

def test_one_second_audit_receipt_signer():
    signer = OneSecondAuditReceiptSigner(commander_name="Jack Hu")

    # Generate receipt
    receipt = signer.generate_audit_receipt(
        module_name="epipolar_critic",
        tests_passed=4,
        total_tests=4,
        zdr_residual=0.0
    )
    assert receipt["all_green"] is True
    assert receipt["zdr_passed"] is True
    assert len(receipt["sha256"]) == 64

    # Sign release seal
    seal = signer.sign_release_seal(receipt)
    assert seal["seal_status"] == "COMMANDER_SEALED"
    assert "Supreme Commander Jack Hu" in seal["signed_by"]

    # Reject on failed tests
    bad_receipt = signer.generate_audit_receipt(
        module_name="flawed_kernel",
        tests_passed=3,
        total_tests=4,
        zdr_residual=0.5
    )
    with pytest.raises(ValueError):
        signer.sign_release_seal(bad_receipt)
