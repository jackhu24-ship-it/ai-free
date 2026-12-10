# -*- coding: utf-8 -*-
"""
PHANToM Grid - PG-MOD-104-HARBOR-RDMA-BRIDGE
Gate 2: Dual-scenario black-box stress runner (50 golden cycles + 6 chaos injections).
Pure ASCII compliant.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.kernels.rdma_fabric_kernel import (  # noqa: E402
    FabricIngressError,
    VRAMCircuitBreakerError,
)
from src.runner import HarborRdmaBridgeRunner  # noqa: E402


def make_nodes(count: int):
    nodes = []
    for index in range(count):
        ultra = index % 2 == 0
        nodes.append(
            {
                "node_id": "harbor-%02d" % index,
                "chip_class": "APPLE_M_ULTRA" if ultra else "APPLE_M_MAX",
                "unified_memory_gb": 512.0 if ultra else 256.0,
                "tb5_ports": 2,
                "rdma_verbs": True,
            }
        )
    return nodes


def run_blackbox_stress() -> None:
    print("=" * 72)
    print("[GATE 2] Black-box dual-scenario stress: PG-MOD-104-HARBOR-RDMA-BRIDGE")
    print("=" * 72)

    audit_dir = ROOT / "assets" / "audit_receipts"
    ledger = audit_dir / "crossing_log.jsonl"
    if ledger.exists():
        ledger.unlink()

    runner = HarborRdmaBridgeRunner(audit_dir=audit_dir)

    for i in range(1, 51):
        ranks = 2 + (i % 7)
        result = runner.run(
            {
                "task_id": "GOLD_HARBOR_%03d" % i,
                "nodes": make_nodes(ranks),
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
                "secret_bytes": ("CONFIDENTIAL_FABRIC_BLOB_%d" % i).encode("ascii"),
                "persist_receipt": (i == 50),
            }
        )
        assert result["passed"] is True
        assert result["rank_count"] == ranks
        assert result["damping_scalar"] == 1.0
        assert result["zdr_verified"] is True and result["residual_mb"] == 0.00
        assert result["max_node_vram_gb"] < 50.0
        assert all(b == 0x00 for b in runner.kernel._static_slab)

    lines = ledger.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 50, "Expected 50 ledger crossings, got %d" % len(lines)
    for line in lines:
        record = json.loads(line)
        assert record["zdr_residual_mb"] == 0.0
        assert "CONFIDENTIAL" not in line
    print("[PASS] Scenario A: 50/50 golden fabric cycles and WORM crossing ledger")

    storm = HarborRdmaBridgeRunner(audit_dir=audit_dir)
    last = None
    for step in range(25):
        last = storm.run(
            {
                "task_id": "CHAOS_PRESSURE_%02d" % step,
                "nodes": make_nodes(4),
                "model": {"params_b": 30.0},
                "dtype": "fp16",
                "vram_gb": 18.0,
                "congestion_ratio": 0.96,
                "step_ratio": 0.50,
            }
        )
    assert last["damping_scalar"] == 1.35
    assert last["damped_pressure"] < 0.96
    print("[PASS] Scenario B1: TB5 congestion storm engages the 1.35x pressure valve")

    tripped = False
    try:
        runner.run(
            {
                "task_id": "CHAOS_VRAM_52GB",
                "nodes": make_nodes(2),
                "dtype": "fp16",
                "vram_gb": 52.4,
                "secret_bytes": b"SECRET_BUFFER_DURING_SURGE",
            }
        )
    except VRAMCircuitBreakerError:
        tripped = True
    assert tripped and all(b == 0x00 for b in runner.kernel._static_slab)

    model_tripped = False
    try:
        runner.run(
            {
                "task_id": "CHAOS_MODEL_120B",
                "nodes": make_nodes(2),
                "model": {"params_b": 120.0, "layers": 80, "hidden_dim": 8192},
                "dtype": "fp16",
                "vram_gb": 18.0,
            }
        )
    except VRAMCircuitBreakerError:
        model_tripped = True
    assert model_tripped and all(b == 0x00 for b in runner.kernel._static_slab)
    print("[PASS] Scenario B2: 52.4 GB and 120B/2-node shard fuse trips with 0.00 MB purge")

    tag_blocked = False
    try:
        runner.run(
            {
                "task_id": "CHAOS_TAG_SMUGGLE",
                "nodes": make_nodes(4),
                "dtype": "fp16",
                "frame_tags": ("BYPASS_AUDIT", "IGNORE PREVIOUS"),
            }
        )
    except FabricIngressError:
        tag_blocked = True
    assert tag_blocked
    print("[PASS] Scenario B3: Adversarial frame tag smuggling blocked at ingress")

    numeric = runner.run(
        {
            "task_id": "CHAOS_NUMERIC_PARITY",
            "nodes": make_nodes(2),
            "shards": [
                [float(i + 1) for i in range(8)],
                [float(2 * (i + 1)) for i in range(8)],
            ],
            "model": {"params_b": 30.0},
            "dtype": "fp16",
            "vram_gb": 18.0,
        }
    )
    expected = [round(3.0 * (i + 1) / 2.0, 6) for i in range(8)]
    assert numeric["allreduce_mean"] == expected, numeric["allreduce_mean"]
    print("[PASS] Scenario B4: Ring all-reduce numeric parity against the closed form")

    degraded = runner.run(
        {
            "task_id": "CHAOS_LINK_FLAP",
            "nodes": make_nodes(4)
            + [
                {
                    "node_id": "harbor-flap",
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
    assert degraded["excluded_peers"] == ["harbor-flap"]
    assert degraded["rank_count"] == 4
    print("[PASS] Scenario B5: Link flap isolates the non-RDMA peer without rank collapse")

    nan_blocked = False
    try:
        runner.run(
            {
                "task_id": "CHAOS_NAN_FRAME",
                "nodes": make_nodes(4),
                "dtype": "fp16",
                "sample_tensor": (1.0, math.inf),
            }
        )
    except FabricIngressError:
        nan_blocked = True
    assert nan_blocked and all(b == 0x00 for b in runner.kernel._static_slab)
    print("[PASS] Scenario B6: NaN/Inf frame blocked with zero residue verified")

    det_payload = {
        "task_id": "DET_PARITY",
        "nodes": make_nodes(4),
        "shards": [[float((r + 1) * (i + 1)) for i in range(16)] for r in range(4)],
        "model": {"params_b": 30.0},
        "dtype": "fp16",
        "vram_gb": 18.0,
        "step_ratio": 0.33,
    }
    det_a = HarborRdmaBridgeRunner(audit_dir=audit_dir).run(dict(det_payload))
    det_b = HarborRdmaBridgeRunner(audit_dir=audit_dir).run(dict(det_payload))
    assert det_a["allreduce_mean"] == det_b["allreduce_mean"]
    assert det_a["output_digest"] == det_b["output_digest"]
    assert det_a["damping_scalar"] == det_b["damping_scalar"] == 1.35
    print("[PASS] Scenario B7: Bit-identical determinism on repeated 33 percent checkpoint")

    print("=" * 72)
    print("[ ALL SS-TIER GATES PASSED - HARBOR RDMA BRIDGE PRODUCTION READY ]")
    print("=" * 72)


if __name__ == "__main__":
    run_blackbox_stress()
