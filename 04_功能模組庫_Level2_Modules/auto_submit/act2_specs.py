#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from pathlib import Path
MODULE_ROOT = Path(__file__).resolve().parent
assert (MODULE_ROOT / "docs" / "SPEC_AUTO_SUBMISSION_MATRIX.md").exists()
mmds = list((MODULE_ROOT / "diagrams").glob("*.mmd"))
assert len(mmds) >= 5
for m in mmds:
    t = m.read_text(encoding="utf-8")
    for c in ['[', ']', '{', '}', '"']:
        assert c not in t, f"Forbidden char {c} in {m.name}"
print("[ACT 2 PASS] GLOBAL_HACKATHON_AUTO_SUBMISSION_MATRIX Spec-First & 5 Mermaid diagrams verified.")
