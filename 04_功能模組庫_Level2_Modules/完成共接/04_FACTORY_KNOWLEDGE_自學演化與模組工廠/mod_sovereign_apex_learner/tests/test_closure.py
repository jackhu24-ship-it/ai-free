# -*- coding: utf-8 -*-
"""
PHANToM Grid - PG-MOD-103-SOVEREIGN-APEX-LEARNER
Gate 1: Whitebox 7-Drawer topology, Four-Charts / One-Table, Rule-65 cover,
Pure ASCII firewall, zero dangling pointers and immutable source baseline.
Pure ASCII compliant.
"""
from __future__ import annotations

import hashlib
import math
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.kernels.apex_damping_zdr_kernel import (  # noqa: E402
    SovereignIngressError,
    VRAMCircuitBreakerError,
)
from src.runner import SovereignApexLearnerRunner  # noqa: E402

REQUIRED = [
    "README.md",
    "pyproject.toml",
    "requirements.txt",
    "act1_make_drawers.py",
    "act2_write_specs.py",
    "docs/SPEC_103_SOVEREIGN_APEX_LEARNER.md",
    "docs/TABLE_01_DEFENSE_MATRIX.md",
    "diagrams/01_system_topology.mmd",
    "diagrams/02_sequence.mmd",
    "diagrams/03_fsm.mmd",
    "diagrams/04_security.mmd",
    "config/task_spec.yaml",
    "src/runner.py",
    "src/engine/apex_learning_orchestrator.py",
    "src/engine/hysteresis_fatigue_controller.py",
    "src/kernels/apex_damping_zdr_kernel.py",
    "tests/test_closure.py",
    "tests/run_test_task.py",
    "assets/cover_image.png",
    "assets/README_ASSETS.md",
    "assets/audit_receipts/.gitkeep",
]

SKIP_PARTS = {"__pycache__", ".pytest_cache", "audit_receipts"}


def iter_files():
    for path in sorted(ROOT.rglob("*")):
        if path.is_file() and not (SKIP_PARTS & set(path.parts)):
            yield path


def snapshot():
    digests = {}
    for path in iter_files():
        rel = str(path.relative_to(ROOT)).replace("\\", "/")
        digests[rel] = hashlib.sha256(path.read_bytes()).hexdigest()
    return digests


def verify_deliverables_and_spec() -> None:
    for rel in REQUIRED:
        target = ROOT / rel
        assert target.exists(), "Missing mandatory deliverable: " + rel

    spec_path = ROOT / "docs" / "SPEC_103_SOVEREIGN_APEX_LEARNER.md"
    spec_raw = spec_path.read_text(encoding="ascii")
    mermaid_blocks = re.findall(r"```mermaid\n.*?\n```", spec_raw, flags=re.DOTALL)
    assert len(mermaid_blocks) == 4, "Expected 4 Mermaid blocks in SPEC, got %d" % len(mermaid_blocks)

    table_raw = (ROOT / "docs" / "TABLE_01_DEFENSE_MATRIX.md").read_text(encoding="ascii")
    pipe_counts = {line.count("|") for line in table_raw.splitlines() if line.strip().startswith("|")}
    assert len(pipe_counts) == 1, "Table vertical closure violated: %r" % (sorted(pipe_counts),)

    png = (ROOT / "assets" / "cover_image.png").read_bytes()
    assert png[:8] == b"\x89PNG\r\n\x1a\n", "Cover is not a PNG file"
    width, height = struct.unpack(">II", png[16:24])
    assert (width, height) == (1920, 1080), "Rule 65 cover must be 1920x1080, got %dx%d" % (width, height)

    ascii_exts = {".md", ".py", ".mmd", ".toml", ".txt", ".yaml", ".yml"}
    for path in iter_files():
        if path.suffix in ascii_exts:
            path.read_bytes().decode("ascii")

    pointer_re = re.compile(r"(?:src|tests|diagrams|docs|assets)/[A-Za-z0-9_./-]+\.(?:py|md|mmd|png)")
    for path in list(ROOT.glob("*.md")) + list((ROOT / "docs").glob("*.md")):
        text = path.read_text(encoding="ascii")
        for match in pointer_re.findall(text):
            assert (ROOT / match).exists(), "Dangling pointer %s in %s" % (match, path.name)


def run_gate1_closure() -> None:
    print("=== [GATE 1] Whitebox closure, four charts, one table, six hard gates ===")
    verify_deliverables_and_spec()
    print("[PASS] Gate 0: 7 drawers, 4 Mermaid charts, defense table, 1920x1080 PNG, Pure ASCII")

    before = snapshot()
    audit_dir = ROOT / "assets" / "audit_receipts"
    runner = SovereignApexLearnerRunner(audit_dir=audit_dir)

    result = runner.run(
        {
            "task_id": "WB_NOMINAL_01",
            "channel": "EXTERNAL_INGESTION",
            "signal_vector": [1.0, 2.0, 3.0, 4.0],
            "axioms": ["propext", "Classical.choice"],
            "confidence": 0.99,
            "vram_gb": 18.0,
            "secret_bytes": b"SENSITIVE_SESSION_SECRET_103",
            "persist_receipt": True,
        }
    )
    assert result["passed"] is True
    assert result["zdr_verified"] is True and result["residual_mb"] == 0.00
    assert all(b == 0x00 for b in runner.kernel._static_slab)

    samples = []
    for _ in range(200):
        samples.append(runner.kernel.validate_ingress([1.0, 2.0, 3.0], ["propext"], ""))
    best_us = min(samples)
    assert best_us <= 1.85, "Latency breached: %.4f us > 1.85 us" % best_us
    print(
        "[PASS] Gate 1: Warm-path ingress latency %.4f us <= 1.85 us | ZDR 0.00 MB | %s"
        % (best_us, result["worm_receipt_id"])
    )

    tripped = False
    try:
        runner.run(
            {
                "task_id": "WB_VRAM_TRIP",
                "signal_vector": [1.0, 2.0],
                "vram_gb": 50.5,
                "secret_bytes": b"SECRET_ON_VRAM_TRIP",
            }
        )
    except VRAMCircuitBreakerError:
        tripped = True
    assert tripped and all(b == 0x00 for b in runner.kernel._static_slab)
    print("[PASS] Gate 2: 50.0 GB VRAM hard circuit breaker and fault ZDR purge verified")

    damped = runner.run(
        {
            "task_id": "WB_DAMP_33",
            "signal_vector": [2.7, 5.4],
            "step_ratio": 0.33,
            "confidence": 0.98,
        }
    )
    assert damped["damping_scalar"] == 1.35
    assert all(abs(v) <= max(abs(x) for x in [2.7, 5.4]) for v in damped["output"])
    print("[PASS] Gate 3: 1.35x rigid damping at 33 percent critic checkpoint verified")

    locked = runner.run(
        {
            "task_id": "WB_8PCT_GATE",
            "signal_vector": [1.0, 2.0],
            "confidence": 0.82,
        }
    )
    assert locked["passed"] is False and locked["route"] == "SOVEREIGN_8PCT_LOCK"

    nan_blocked = False
    try:
        runner.run({"task_id": "WB_NAN_INJECT", "signal_vector": [1.0, math.nan]})
    except SovereignIngressError:
        nan_blocked = True
    assert nan_blocked
    print("[PASS] Gate 4: 8 percent sovereign gate and NaN ingress guard verified")

    assert all(b == 0x00 for b in runner.kernel._static_slab)
    print("[PASS] Gate 5: 3-Pass ZDR residual 0.00 MB and buffer all-zero verified")

    after = snapshot()
    mutated = sorted(set(before) ^ set(after))
    assert not mutated, "Unauthorized file topology mutation: %r" % (mutated,)
    for rel, digest in before.items():
        assert after.get(rel) == digest, "Source mutation detected in " + rel
    print("[PASS] Gate 6: Immutable baseline, deterministic source tree, zero residue")
    print("[GATE 1 COMPLETE] All whitebox closure gates 100 percent PASS")


if __name__ == "__main__":
    run_gate1_closure()
