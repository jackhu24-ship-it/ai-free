# -*- coding: utf-8 -*-
"""
Act 2: Four-charts and one-table spec-first whitepaper regenerator.
Reads diagrams/*.mmd and docs/TABLE_01_DEFENSE_MATRIX.md, then rebuilds the SPEC.
Pure ASCII compliant (Section 3.4.24).
"""
from __future__ import annotations

from pathlib import Path

MODULE_ID = "PG-MOD-103-SOVEREIGN-APEX-LEARNER"
DRAWER = "mod_sovereign_apex_learner"
TABLE_MARKER = "# TABLE 01 :: Full-Lifecycle Resource Allocation and Defense Matrix"
CHART_FILES = [
    ("Chart 1: System Topology and Flow (graph TD)", "01_system_topology.mmd"),
    ("Chart 2: End-to-End Lifecycle Sequence (sequenceDiagram)", "02_sequence.mmd"),
    ("Chart 3: Dynamic Damping and Hysteresis State Machine (stateDiagram-v2)", "03_fsm.mmd"),
    ("Chart 4: Security Boundaries and VRAM Fuse (graph LR)", "04_security.mmd"),
]


def main() -> int:
    root = Path(__file__).resolve().parent
    table_raw = (root / "docs" / "TABLE_01_DEFENSE_MATRIX.md").read_text(encoding="ascii")
    body = table_raw.split(TABLE_MARKER, 1)[1].strip()

    sections = []
    for index, (title, filename) in enumerate(CHART_FILES, start=2):
        chart = (root / "diagrams" / filename).read_text(encoding="ascii").strip()
        sections.append("## %d. %s\n\n```mermaid\n%s\n```\n" % (index, title, chart))
    charts_md = "\n".join(sections)

    spec = """# SPEC :: %s :: Sovereign Apex Self-Evolving Learning Core

> Module Identification: %s (%s)
> Tier: SS-TIER | Compliance: Sec 3.4.38 Spec-First | Sec 3.4.24 Pure ASCII | LAW-ENG-09 Sandbox Isolation

---

## 1. Executive Architectural Mandate

%s converges PHANToM Grid four learning channels (external knowledge ingestion, gap self-bootstrap,
idle counterfactual simulation and human-in-the-loop co-learning) into a deterministic four-phase state
machine. Before physical memory destruction, sanitized operational signatures are distilled into a
zero-PII skill ledger (distilled_skills_ss.jsonl), followed by a verifiable 3-Pass DoD 5220.22-M ZDR wipe
(0xAA -> 0x55 -> 0x00) guaranteeing 0.00 MB residual footprint.

---

%s
## 6. Table 1: Full-Lifecycle Resource Allocation and Defense Matrix

%s
""" % (MODULE_ID, MODULE_ID, DRAWER, MODULE_ID, charts_md, body)

    target = root / "docs" / "SPEC_103_SOVEREIGN_APEX_LEARNER.md"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(spec, encoding="ascii", newline="\n")
    print("[ACT2] SPEC regenerated: " + str(target))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
