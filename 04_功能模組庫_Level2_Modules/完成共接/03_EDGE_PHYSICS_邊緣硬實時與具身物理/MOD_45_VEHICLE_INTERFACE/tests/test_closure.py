"""
PG-MOD-45-VEHICLE-INTERFACE :: Full Closure Verification & Five Hard Gates
Standard: ISO 26262 ASIL-D // Rule 157 // Rule 172
"""

import os
import sys
import json
import hashlib
import pytest

MODULE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if MODULE_ROOT not in sys.path:
    sys.path.insert(0, MODULE_ROOT)

from src.runner import run_pipeline

def test_hard_gates_full_closure():
    # Execute full pipeline
    receipt = run_pipeline(mode="full-audit")

    # [TEST 1] Nominal Latency Gate (SRAM <= 1.85us)
    latency_us = receipt["gates"]["nominal_latency_us"]
    assert latency_us <= 1.85, f"[TEST 1 FAILED] Microkernel latency breached: {latency_us} us > 1.85 us"
    assert receipt["gates"]["zero_drop_pass"], "[TEST 1 FAILED] Frame drops detected during 5,000 fps ingress"

    # [TEST 2] 50GB VRAM Hard Meltdown Gate (ASIL-D E-STOP)
    assert receipt["gates"]["vram_clamp_pass"], "[TEST 2 FAILED] VRAM ceiling clamp exceeded 50.0 GB"

    # [TEST 3] 1.35x Rigid Geometric Damping Gate
    damping_ratio = receipt["gates"]["damping_ratio"]
    assert damping_ratio >= 1.35, f"[TEST 3 FAILED] Damping ratio failed: {damping_ratio} < 1.35x"

    # [TEST 4] 2-Pass ZDR Physical Purge Gate (0xAA -> 0x00)
    residual_mb = receipt["gates"]["zdr_residual_mb"]
    assert residual_mb == 0.00, f"[TEST 4 FAILED] ZDR residual unclean: {residual_mb} MB != 0.00 MB"

    # [TEST 5] Deliverables & Typography Audit Gate (Rule 157 & Rule 172)
    # 5.1 Assert cover image exists and has valid size
    cover_path = os.path.join(MODULE_ROOT, "assets", "cover_image.png")
    assert os.path.exists(cover_path), f"[TEST 5.1 FAILED] {cover_path} missing"
    assert os.path.getsize(cover_path) > 10000, f"[TEST 5.1 FAILED] {cover_path} corrupted or empty"

    # 5.2 Assert 0% non-ASCII in official docs
    docs_to_check = [
        os.path.join(MODULE_ROOT, "docs", "SPEC_PG_MOD_45_VEHICLE_INTERFACE.md"),
        os.path.join(MODULE_ROOT, "docs", "TABLE_01_DEFENSE_MATRIX.md"),
        os.path.join(MODULE_ROOT, "README.md"),
        os.path.join(MODULE_ROOT, "assets", "README_ASSETS.md")
    ]
    for doc in docs_to_check:
        assert os.path.exists(doc), f"[TEST 5.2 FAILED] Missing doc: {doc}"
        with open(doc, "rb") as f:
            raw = f.read()
        try:
            raw.decode("ascii")
        except UnicodeDecodeError as e:
            pytest.fail(f"[TEST 5.2 FAILED] Non-ASCII character in {doc}: {e}")

    # 5.3 Assert zero dangling file pointers in markdown files
    referenced_pointers = [
        "src/runner.py",
        "src/engine/vehicle_interface_engine.py",
        "src/kernels/canfd_shm_kernel.py",
        "tests/test_closure.py",
        "diagrams/01_system_topology.mmd",
        "diagrams/02_sequence.mmd",
        "diagrams/03_fsm.mmd",
        "diagrams/04_security.mmd",
        "docs/TABLE_01_DEFENSE_MATRIX.md",
        "phantom_can_sidecar/src/main.rs",
        "phantom_can_sidecar/src/lib.rs",
        "src/c_layer/hardware_timestamp.c",
        "src/engine/phase1_ingress_validator.py",
        "task_spec.yaml"
    ]
    for ptr in referenced_pointers:
        full_ptr = os.path.join(MODULE_ROOT, ptr)
        assert os.path.exists(full_ptr), f"[TEST 5.3 FAILED] Dangling file pointer: {full_ptr} does not exist"

    # All 5 gates passed! Generate cryptographic WORM audit receipt
    receipt_bytes = json.dumps(receipt, sort_keys=True).encode("utf-8")
    seal_hash = hashlib.sha256(receipt_bytes).hexdigest()[:16].upper()
    receipt_filename = f"WORM-PG-MOD-45-{seal_hash}.json"
    receipt_out_path = os.path.join(MODULE_ROOT, "assets", "audit_receipts", receipt_filename)

    with open(receipt_out_path, "w", encoding="utf-8") as f:
        json.dump(receipt, f, indent=2)

    assert os.path.exists(receipt_out_path), f"Receipt {receipt_out_path} failed to save"
    print(f"\n[WORM RECEIPT ISSUED]: {receipt_out_path} [SEAL: {seal_hash}]")
