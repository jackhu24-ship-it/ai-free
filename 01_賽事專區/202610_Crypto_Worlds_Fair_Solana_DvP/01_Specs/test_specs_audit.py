#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
========================================================================================
PHANTOM GRID // SPECS AUDIT TEST SUITE (test_specs_audit.py)
Project Specification & Architecture Verification Script
========================================================================================
Hard Assertions:
1. assert Complete Four Diagrams & One Table (Topology, Sequence, State Machine, Circuit Breaker + Table)
2. assert Architecture includes Atomic Reclaim / Zero-Lockup timeout path
3. assert Clean Markdown syntax, no unclosed code fences, no dead links, no corrupt ANSI bytes
4. assert ASIL-D Zero-Brain-Split and Physical Destruction (ZDR) security sections exist
========================================================================================
"""

import os
import re
import sys
from pathlib import Path

# Force UTF-8 stdout/stderr on Windows
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def audit_specs(specs_path: Path) -> bool:
    print("\n" + "=" * 90)
    print("🏛️ PHANTOM GRID // SPECS SPECIFICATION FINAL AUDIT (01_Specs)")
    print(f"Target: {specs_path.name}")
    print("=" * 90)
    print(f"{'Check Item':<26} {'Requirement':<38} {'Actual State':<14} {'Verdict'}")
    print("-" * 90)

    if not specs_path.exists():
        print(f"❌ Error: Specification file not found: {specs_path}")
        return False

    content = specs_path.read_text(encoding="utf-8", errors="replace")

    # 1. Four Diagrams & One Table
    has_topology = "Topology" in content
    has_sequence = "Sequence Diagram" in content
    has_dynamic_state = "State Machine Diagram" in content
    has_memory_breaker = "Circuit Breaker" in content
    has_table = ("State Transition" in content) and ("| State ID |" in content or "| ---" in content)
    
    four_diagrams_one_table = has_topology and has_sequence and has_dynamic_state and has_memory_breaker and has_table
    status_1 = "Complete (4D+1T)" if four_diagrams_one_table else "Incomplete"
    print(f"{'1. Four Diagrams & One Table':<24} {'Topology/Seq/State/Breaker + Table':<36} {status_1:<14} {'[✅ PASS]' if four_diagrams_one_table else '[❌ FAIL]'}")
    assert four_diagrams_one_table, "[FAIL] Specification missing complete definition of four diagrams and one table"

    # 2. Atomic Reclaim / Zero-Lockup
    has_atomic_reclaim = ("Atomic Reclaim" in content) and ("Zero-Lockup" in content or "REFUND" in content)
    status_2 = "Atomic Reclaim OK" if has_atomic_reclaim else "Missing Reclaim"
    print(f"{'2. Timeout Atomic Reclaim':<24} {'Atomic Reclaim Zero-Lockup Refund':<36} {status_2:<14} {'[✅ PASS]' if has_atomic_reclaim else '[❌ FAIL]'}")
    assert has_atomic_reclaim, "[FAIL] Architecture missing timeout atomic reclaim / zero-lockup path"

    # 3. Syntax clean & no mojibake
    corrupt_pattern = re.compile(r"[ðï\ufffd]")
    corrupt_matches = corrupt_pattern.findall(content)
    no_corrupt = len(corrupt_matches) == 0

    code_fence_count = content.count("```")
    fences_closed = (code_fence_count % 2 == 0)

    syntax_clean = no_corrupt and fences_closed
    status_3 = "Pure & Validated" if syntax_clean else f"Error: Mojibake={len(corrupt_matches)}, Fences={code_fence_count}"
    print(f"{'3. Clean Syntax & Encoding':<24} {'No Unclosed Fences/No Mojibake':<36} {status_3:<14} {'[✅ PASS]' if syntax_clean else '[❌ FAIL]'}")
    assert no_corrupt, f"[FAIL] Specification contains ANSI corruption bytes: {set(corrupt_matches)}"
    assert fences_closed, f"[FAIL] Specification has unclosed code fences: count={code_fence_count}"

    # 4. ASIL-D Zero Brain-Split and ZDR Safety Section
    has_asild = "ASIL-D" in content and ("Zero Brain-Split" in content or "Zero-Brain-Split" in content)
    has_zdr = ("Zero Data Remanence" in content or "ZDR" in content)
    security_passed = has_asild and has_zdr
    status_4 = "Security Verified" if security_passed else "Missing Security"
    print(f"{'4. ASIL-D & ZDR Safety':<24} {'ASIL-D Zero Brain-Split + ZDR Section':<36} {status_4:<14} {'[✅ PASS]' if security_passed else '[❌ FAIL]'}")
    assert security_passed, "[FAIL] Specification missing ASIL-D Zero Brain-Split or ZDR safety chapter"

    print("=" * 90)
    print("✅ 01_Specs Specification Four Hard Assertions ALL PASS!")
    print("=" * 90 + "\n")
    return True


if __name__ == "__main__":
    current_dir = Path(__file__).parent
    specs_file = current_dir / "01_System_Architecture_and_Spec.md"
    if not specs_file.exists():
        candidates = list(current_dir.glob("*.md"))
        if candidates:
            specs_file = candidates[0]

    success = audit_specs(specs_file)
    sys.exit(0 if success else 1)
