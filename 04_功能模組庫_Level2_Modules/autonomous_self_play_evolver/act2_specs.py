#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Act 2 Spec-First & Pure Round-Bracket Mermaid Verifier for PG-MOD-29-SELF-EVOLVE."""
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

MODULE_ROOT = Path(__file__).resolve().parent

def main() -> int:
    spec_file = MODULE_ROOT / "docs" / "SPEC_29_SELF_PLAY_EVOLVER.md"
    mmds = sorted((MODULE_ROOT / "diagrams").glob("*.mmd"))
    assert spec_file.exists(), f"Missing {spec_file}"
    assert len(mmds) >= 5, f"Expected >= 5 Mermaid files, found {len(mmds)}"
    for m in mmds:
        txt = m.read_text(encoding="utf-8")
        for ch in ["[", "]", "{", "}", '"']:
            assert ch not in txt, f"Forbidden char {ch} found in {m.name} (§3.4.41 violation)"
    print(f"[ACT 2 PASS] PG-MOD-29-SELF-EVOLVE Spec-First & {len(mmds)} Pure-Bracket Mermaid diagrams verified.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
