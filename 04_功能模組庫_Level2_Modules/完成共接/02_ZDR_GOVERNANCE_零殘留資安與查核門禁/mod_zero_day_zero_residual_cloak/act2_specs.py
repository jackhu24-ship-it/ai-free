#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from pathlib import Path
MODULE_ROOT = Path(__file__).resolve().parent
assert (MODULE_ROOT / "docs" / "SPEC_ZERO_DAY_ZERO_RESIDUAL_CLOAK.md").exists()
mmds = list((MODULE_ROOT / "diagrams").glob("*.mmd"))
assert len(mmds) >= 5
for m in mmds:
    t = m.read_text(encoding="utf-8")
    for c in ['[', ']', '{', '}', '"']:
        assert c not in t, f"Forbidden char {c} in {m.name}"
print("[ACT 2 PASS] MOD_ZERO_DAY_ZERO_RESIDUAL_CLOAK Spec-First & 5 Mermaid diagrams verified.")
