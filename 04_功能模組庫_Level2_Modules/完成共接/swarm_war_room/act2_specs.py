#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from pathlib import Path
MODULE_ROOT = Path(__file__).resolve().parent
assert (MODULE_ROOT / "docs" / "SPEC_AGENT_SWARM_WAR_ROOM.md").exists()
mmds = list((MODULE_ROOT / "diagrams").glob("*.mmd"))
assert len(mmds) >= 5
for m in mmds:
    t = m.read_text(encoding="utf-8")
    for c in ['[', ']', '{', '}', '"']:
        assert c not in t, f"Forbidden char {c} in {m.name}"
print("[ACT 2 PASS] AUTONOMOUS_AGENT_SWARM_WAR_ROOM Spec-First & 5 Mermaid diagrams verified.")
