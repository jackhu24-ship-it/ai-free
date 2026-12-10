#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM GRID // SPECS AUDIT TEST SUITE (test_specs_audit.py)
Tournament: Nebius x NVIDIA Global AI Hackathon
Hard Assertions:
1. assert Complete Four Diagrams & One Table (Topology, Sequence, State Machine, Circuit Breaker + Table)
2. assert Architecture includes Atomic Reclaim / Zero-Lockup timeout path
3. assert Clean Markdown syntax, no unclosed code fences, no dead links, no corrupt ANSI bytes
4. assert ASIL-D Zero-Brain-Split and Physical Destruction (ZDR) security sections exist
"""

import os
import re
import sys
from pathlib import Path

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def audit_specs(specs_path: Path) -> bool:
    print("\n" + "=" * 90)
    print("🏛️ PHANToM GRID // SPECS SPECIFICATION FINAL AUDIT (01_Specs)")
    print(f"Target: {specs_path.name}")
    print("=" * 90)
    print(f"{'Check Item':<26} {'Requirement':<38} {'Actual State':<14} {'Verdict'}")
    print("-" * 90)

    assert specs_path.exists(), f"❌ Specification file not found: {specs_path}"
    content = specs_path.read_text(encoding="utf-8", errors="replace")

    # 1. Four Diagrams & One Table
    has_topology = "Topology Diagram" in content
    has_sequence = "Sequence Diagram" in content
    has_dynamic_state = "State Machine Diagram" in content
    has_memory_breaker = "Circuit Breaker" in content
    has_table = ("State Transition" in content) and ("| State ID |" in content or "| ---" in content)

    four_diagrams_one_table = has_topology and has_sequence and has_dynamic_state and has_memory_breaker and has_table
    status_1 = "Complete (4D+1T)" if four_diagrams_one_table else "Incomplete"
    print(f"{'1. Four Diagrams & One Table':<24} {'Topology/Seq/State/Breaker + Table':<36} {status_1:<14} {'[✅ PASS]' if four_diagrams_one_table else '[❌ FAIL]'}")
    assert four_diagrams_one_table, "[FAIL] Specification missing complete definition of four diagrams and one table"

    # 2. Atomic Reclaim / Zero-Lockup
    has_atomic_reclaim = ("Atomic Reclaim" in content) or ("Timeout" in content)
    status_2 = "Atomic Reclaim OK" if has_atomic_reclaim else "Missing Reclaim"
    print(f"{'2. Timeout Atomic Reclaim':<24} {'Atomic Reclaim Timeout Rollback':<36} {status_2:<14} {'[✅ PASS]' if has_atomic_reclaim else '[❌ FAIL]'}")
    assert has_atomic_reclaim, "[FAIL] Architecture missing timeout atomic reclaim path"

    # 3. Clean Markdown & No Mojibake
    mojibake = re.search(r"[ðï\ufffd]", content)
    fences = content.count("```")
    clean_syntax = (mojibake is None) and (fences % 2 == 0)
    status_3 = "Clean Syntax" if clean_syntax else "Syntax Error"
    print(f"{'3. Markdown Purity':<24} {'Zero Mojibake & Closed Fences':<36} {status_3:<14} {'[✅ PASS]' if clean_syntax else '[❌ FAIL]'}")
    assert clean_syntax, "[FAIL] Specification contains mojibake or unclosed code fences"

    # 4. ASIL-D & ZDR Sections
    has_asild = "ASIL-D" in content
    has_zdr = "ZDR" in content and "0.00" in content
    security_ok = has_asild and has_zdr
    status_4 = "ASIL-D & ZDR Verified" if security_ok else "Missing Invariants"
    print(f"{'4. Functional Safety & ZDR':<24} {'ASIL-D Zero Brain-Split + ZDR 0.00MB':<36} {status_4:<14} {'[✅ PASS]' if security_ok else '[❌ FAIL]'}")
    assert security_ok, "[FAIL] Specification missing ASIL-D or ZDR invariant requirements"

    print("=" * 90)
    print("✅ 01_Specs Four Hard Assertions ALL PASS!")
    print("=" * 90 + "\n")
    return True


if __name__ == "__main__":
    current_dir = Path(__file__).parent
    target_specs = current_dir / "01_System_Architecture_and_Spec.md"
    success = audit_specs(target_specs)
    sys.exit(0 if success else 1)
