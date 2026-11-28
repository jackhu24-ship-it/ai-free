#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from pathlib import Path
MODULE_ROOT = Path(__file__).resolve().parent
assert (MODULE_ROOT / "docs" / "SPEC_QUANTUM_SWARM_ROUTER.md").exists()
mmds = list((MODULE_ROOT / "diagrams").glob("*.mmd"))
assert len(mmds) >= 5
for p in mmds:
    t = p.read_text(encoding="utf-8")
    for c in ['[', ']', '{', '}', '"']:
        assert c not in t, f"Forbidden char {c} in {p.name}"
print("[ACT 2 PASS] MOD_QUANTUM_SWARM_ROUTER Spec-First & 5 Mermaid diagrams verified.")
