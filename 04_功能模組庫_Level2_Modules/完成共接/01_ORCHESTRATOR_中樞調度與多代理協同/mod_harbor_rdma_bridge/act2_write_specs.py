# -*- coding: utf-8 -*-
"""
Act 2: Four-charts and one-table spec-first whitepaper regenerator.
Reads diagrams/*.mmd and docs/TABLE_01_DEFENSE_MATRIX.md, then rebuilds the SPEC.
Pure ASCII compliant (Section 3.4.24).
"""
from __future__ import annotations

from pathlib import Path

MODULE_ID = "PG-MOD-104-HARBOR-RDMA-BRIDGE"
DRAWER = "mod_harbor_rdma_bridge"
TABLE_MARKER = "# TABLE 01 :: Full-Lifecycle Resource Allocation and Defense Matrix"
CHART_FILES = [
    ("Chart 1: System Topology and RDMA Flow (graph TD)", "01_system_topology.mmd"),
    ("Chart 2: End-to-End Lifecycle Sequence (sequenceDiagram)", "02_sequence.mmd"),
    ("Chart 3: Damping and Fault State Machine (stateDiagram-v2)", "03_fsm.mmd"),
    ("Chart 4: Security Boundaries and VRAM Fuse (graph LR)", "04_security.mmd"),
]

INTRO = """# SPEC :: %s :: Thunderbolt 5 RDMA Heterogeneous Compute Bridge

> Module Identification: %s (%s)
> Tier: SS-TIER | Compliance: Sec 3.4.38 Spec-First | Sec 3.4.24 Pure ASCII | LAW-ENG-09 Sandbox Isolation

---

## 1. Executive Architectural Mandate

Apple Harbor demonstrated that a cluster of Apple silicon machines can act as one
inference host when MLX is paired with RDMA over Thunderbolt 5. This module turns
that demonstration into a deterministic, audit-ready operator inside PHANToM Grid.
It does not vend a model. It vendors the contract that makes distributed inference
safe to hand to an autonomous agent: which peers are trusted, how the model is
split, how the collective is ordered, when the pressure valve engages, and how the
transient tensor is destroyed afterwards.

The data plane is modeled as an 80 Gbps symmetric Thunderbolt 5 fabric with 120
Gbps bandwidth boost headroom and a 4096 byte RDMA MTU. Those constants are
declared once in `src/kernels/rdma_fabric_kernel.py` and are never hard-coded in
the planner or the runner, so a future Thunderbolt 6 profile only edits one file.

### 1.1 Why the fuse is per node, not per cluster

A cluster-wide 50 GB budget is meaningless when four machines each own a 512 GB
unified memory pool. The fuse must therefore be evaluated on the node that would
actually allocate the shard. `src/engine/shard_planner.py` computes capacity
weighted shares and raises `VRAMCircuitBreakerError` the moment any single node
crosses 50.0 GB. Heterogeneous capacity is handled by proportional slicing, not by
blind equal division, so a 512 GB Ultra and a 64 GB Max do not receive the same
tensor slice.

### 1.2 Why damping is bound to congestion pressure

The original workflow attached the 1.35x damping factor to the 33 percent and 66
percent step checkpoints alone. An RDMA fabric can saturate between checkpoints,
so the valve is now also driven by measured pressure: any congestion ratio at or
above 0.85 engages the same 1.35x factor. The effective pressure reported to the
caller is the measured pressure divided by the factor, which keeps the observable
state monotone and prevents a feedback loop from over-damping.

### 1.3 Collective correctness

`src/engine/collective_engine.py` implements the classical ring all-reduce, not a
decorative loop: reduce-scatter over ranks minus one steps, then all-gather over
the same count. Every addition is rounded back to IEEE-754 binary32, and all ranks
must agree bit for bit before the result is released. A divergence raises instead
of silently returning rank zero's view.

### 1.4 Destruction before disclosure

Before the WORM receipt is issued, the ring slab is overwritten three times with
0xAA, then 0x55, then 0x00, and every byte is verified after each pass. The
receipt records a SHA-256 digest of the task identifier and the pass sequence, so
the audit line proves intent even after the payload is gone. Residual is reported
as exactly 0.00 MB, measured by scanning the buffer, not by assertion.

---
""" % (MODULE_ID, MODULE_ID, DRAWER)

OUTRO = """## 7. Traceability and Verification

| Gate | Assertion | Owner |
| :--- | :--- | :--- |
| Gate 0 | 9 drawers, 4 Mermaid charts, defense table, 1920x1080 cover, Pure ASCII | tests/test_closure.py |
| Gate 1 | Warm-path ingress latency at or below 1.85 us | tests/test_closure.py |
| Gate 2 | Per-node 50.0 GB VRAM fuse trips and purges | tests/test_closure.py |
| Gate 3 | 1.35x damping at the 33 percent critic checkpoint | tests/test_closure.py |
| Gate 4 | Degraded peer route plus NaN frame veto | tests/test_closure.py |
| Gate 5 | 3-Pass ZDR residual 0.00 MB and all-zero slab | tests/test_closure.py |
| Gate 6 | Immutable source baseline, zero residue | tests/test_closure.py |
| Gate 7 | 50 golden cycles, 6 chaos scenarios, ledger parity | tests/run_test_task.py |

### 7.1 Operational envelope

The module is honest about its own boundaries. Metal execution is probed with
`importlib.util.find_spec` and never imported speculatively; when MLX is absent
the bridge reports `REFERENCE_CPU` and continues on a deterministic reference
kernel. The bandwidth figures are a declared model, not a hardware benchmark, and
the specification says so. Nothing in the receipt claims a measured wire speed
that the harness did not observe.
"""


def main() -> int:
    root = Path(__file__).resolve().parent
    table_raw = (root / "docs" / "TABLE_01_DEFENSE_MATRIX.md").read_text(encoding="ascii")
    body = table_raw.split(TABLE_MARKER, 1)[1].strip()

    sections = []
    for index, (title, filename) in enumerate(CHART_FILES, start=2):
        chart = (root / "diagrams" / filename).read_text(encoding="ascii").strip()
        sections.append("## %d. %s\n\n```mermaid\n%s\n```\n" % (index, title, chart))
    charts_md = "\n".join(sections)

    spec = (
        INTRO
        + "\n"
        + charts_md
        + "\n## 6. Table 1: Full-Lifecycle Resource Allocation and Defense Matrix\n\n"
        + body
        + "\n\n---\n\n"
        + OUTRO
    )

    target = root / "docs" / "SPEC_104_HARBOR_RDMA_BRIDGE.md"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(spec, encoding="ascii", newline="\n")
    print("[ACT2] SPEC regenerated: " + str(target))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
