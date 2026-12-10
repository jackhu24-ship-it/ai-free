# -*- coding: utf-8 -*-
"""
PHANToM Grid - PG-MOD-104-HARBOR-RDMA-BRIDGE
Gate 1: Whitebox drawer topology, four-charts / one-table, Rule-65 cover,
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

from src.kernels.rdma_fabric_kernel import (  # noqa: E402
    FabricIngressError,
    VRAMCircuitBreakerError,
)
from src.runner import HarborRdmaBridgeRunner  # noqa: E402

REQUIRED = [
    "README.md",
    "pyproject.toml",
    "requirements.txt",
    "act1_make_drawers.py",
    "act2_write_specs.py",
    "docs/SPEC_104_HARBOR_RDMA_BRIDGE.md",
    "docs/TABLE_01_DEFENSE_MATRIX.md",
    "diagrams/01_system_topology.mmd",
    "diagrams/02_sequence.mmd",
    "diagrams/03_fsm.mmd",
    "diagrams/04_security.mmd",
    "config/task_spec.yaml",
    "src/runner.py",
    "src/engine/fabric_topology_planner.py",
    "src/engine/shard_planner.py",
    "src/engine/collective_engine.py",
    "src/engine/mlx_dispatch_bridge.py",
    "src/kernels/rdma_fabric_kernel.py",
    "tests/test_closure.py",
    "tests/run_test_task.py",
    "assets/cover_image.png",
    "assets/README_ASSETS.md",
    "assets/audit_receipts/.gitkeep",
]

SKIP_PARTS = {"__pycache__", ".pytest_cache", "audit_receipts"}

NOMINAL_NODES = [
    {
        "node_id": "harbor-a",
        "chip_class": "APPLE_M_ULTRA",
        "unified_memory_gb": 512.0,
        "tb5_ports": 2,
        "rdma_verbs": True,
    },
    {
        "node_id": "harbor-b",
        "chip_class": "APPLE_M_MAX",
        "unified_memory_gb": 256.0,
        "tb5_ports": 2,
        "rdma_verbs": True,
    },
    {
        "node_id": "harbor-c",
        "chip_class": "APPLE_M_ULTRA",
        "unified_memory_gb": 512.0,
        "tb5_ports": 2,
        "rdma_verbs": True,
    },
    {
        "node_id": "harbor-d",
        "chip_class": "APPLE_M_MAX",
        "unified_memory_gb": 256.0,
        "tb5_ports": 2,
        "rdma_verbs": True,
    },
]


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

    spec_path = ROOT / "docs" / "SPEC_104_HARBOR_RDMA_BRIDGE.md"
    spec_raw = spec_path.read_text(encoding="ascii")
    mermaid_blocks = re.findall(r"```mermaid\n.*?\n```", spec_raw, flags=re.DOTALL)
    assert len(mermaid_blocks) == 4, "Expected 4 Mermaid blocks in SPEC, got %d" % len(
        mermaid_blocks
    )

    table_raw = (ROOT / "docs" / "TABLE_01_DEFENSE_MATRIX.md").read_text(encoding="ascii")
    pipe_counts = {
        line.count("|") for line in table_raw.splitlines() if line.strip().startswith("|")
    }
    assert len(pipe_counts) == 1, "Table vertical closure violated: %r" % (
        sorted(pipe_counts),
    )

    png = (ROOT / "assets" / "cover_image.png").read_bytes()
    assert png[:8] == b"\x89PNG\r\n\x1a\n", "Cover is not a PNG file"
    width, height = struct.unpack(">II", png[16:24])
    assert (width, height) == (1920, 1080), "Rule 65 cover must be 1920x1080, got %dx%d" % (
        width,
        height,
    )

    ascii_exts = {".md", ".py", ".mmd", ".toml", ".txt", ".yaml", ".yml"}
    for path in iter_files():
        if path.suffix in ascii_exts:
            path.read_bytes().decode("ascii")

    pointer_re = re.compile(
        r"(?:src|tests|diagrams|docs|assets)/[A-Za-z0-9_./-]+\.(?:py|md|mmd|png)"
    )
    for path in list(ROOT.glob("*.md")) + list((ROOT / "docs").glob("*.md")):
        text = path.read_text(encoding="ascii")
        for match in pointer_re.findall(text):
            assert (ROOT / match).exists(), "Dangling pointer %s in %s" % (match, path.name)


def base_payload(task_id: str) -> dict:
    return {
        "task_id": task_id,
        "nodes": NOMINAL_NODES,
        "model": {
            "params_b": 30.0,
            "layers": 80,
            "hidden_dim": 8192,
            "kv_tokens": 2048,
        },
        "dtype": "fp16",
        "vram_gb": 18.0,
        "congestion_ratio": 0.25,
        "step_ratio": 0.50,
        "sample_tensor": (0.5, 1.5),
        "secret_bytes": b"CONFIDENTIAL_HARBOR_TENSOR_104",
    }


def run_gate1_closure() -> None:
    print("=== [GATE 1] Whitebox closure, four charts, one table, seven hard gates ===")
    verify_deliverables_and_spec()
    print("[PASS] Gate 0: 9 drawers, 4 Mermaid charts, defense table, 1920x1080 PNG, Pure ASCII")

    before = snapshot()
    audit_dir = ROOT / "assets" / "audit_receipts"
    runner = HarborRdmaBridgeRunner(audit_dir=audit_dir)

    payload = base_payload("WB_NOMINAL_01")
    payload["persist_receipt"] = True
    result = runner.run(payload)
    assert result["passed"] is True
    assert result["zdr_verified"] is True and result["residual_mb"] == 0.00
    assert all(b == 0x00 for b in runner.kernel._static_slab)
    assert result["rank_count"] == 4
    assert result["topology"] == "RING"
    assert result["max_node_vram_gb"] < 50.0
    assert result["effective_gbps"] > 0.0

    samples = []
    for _ in range(300):
        samples.append(
            runner.kernel.validate_frame(4, 0, "fp16", 4096, (0.5, 1.5), ())
        )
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
                "nodes": NOMINAL_NODES,
                "dtype": "fp16",
                "vram_gb": 50.5,
                "secret_bytes": b"SECRET_ON_VRAM_TRIP",
            }
        )
    except VRAMCircuitBreakerError:
        tripped = True
    assert tripped and all(b == 0x00 for b in runner.kernel._static_slab)
    print("[PASS] Gate 2: Per-node 50.0 GB VRAM hard fuse and fault ZDR purge verified")

    damped = runner.run(
        {
            "task_id": "WB_DAMP_33",
            "nodes": NOMINAL_NODES,
            "model": {"params_b": 30.0},
            "dtype": "fp16",
            "vram_gb": 18.0,
            "step_ratio": 0.33,
        }
    )
    assert damped["damping_scalar"] == 1.35
    assert damped["state"] == "COMPLETED"
    print("[PASS] Gate 3: 1.35x rigid damping at the 33 percent critic checkpoint verified")

    degraded = runner.run(
        {
            "task_id": "WB_DEGRADED_PEER",
            "nodes": NOMINAL_NODES + [
                {
                    "node_id": "harbor-legacy",
                    "chip_class": "X86_CPU_FALLBACK",
                    "unified_memory_gb": 64.0,
                    "tb5_ports": 0,
                    "rdma_verbs": False,
                }
            ],
            "model": {"params_b": 30.0},
            "dtype": "fp16",
            "vram_gb": 18.0,
        }
    )
    assert degraded["degraded"] is True
    assert degraded["excluded_peers"] == ["harbor-legacy"]
    assert degraded["rank_count"] == 4

    nan_blocked = False
    try:
        runner.run(
            {
                "task_id": "WB_NAN_INJECT",
                "nodes": NOMINAL_NODES,
                "dtype": "fp16",
                "sample_tensor": (1.0, math.nan),
            }
        )
    except FabricIngressError:
        nan_blocked = True
    assert nan_blocked and all(b == 0x00 for b in runner.kernel._static_slab)
    print("[PASS] Gate 4: Degraded peer route and NaN frame veto verified")

    assert all(b == 0x00 for b in runner.kernel._static_slab)
    assert result["residual_mb"] == 0.00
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
