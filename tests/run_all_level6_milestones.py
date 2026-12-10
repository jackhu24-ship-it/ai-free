#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM Grid - Level 6 Full Sovereign Swarm Genesis Master Test Runner.
Executes end-to-end verification across all 4 Level 6 frontier modules:
1. PG-MOD-52-TOOL-GENESIS
2. PG-MOD-53-BYZANTINE-LATTICE-MESH
3. PG-MOD-54-ADVERSARIAL-DREAMING
4. PG-MOD-55-AUTONOMOUS-COMMERCE-NODE
Strictly Pure ASCII Compliant.
"""

import sys

import pytest

_tests = [
    "tests/test_autonomous_tool_genesis.py",
    "tests/test_byzantine_lattice_mesh.py",
    "tests/test_adversarial_dreaming.py",
    "tests/test_autonomous_commerce_node.py",
]


def main():
    print("=" * 70)
    print("  PHANToM Grid :: LEVEL 6 SOVEREIGN SWARM GENESIS MASTER TEST RUN")
    print("=" * 70)

    exit_code = pytest.main(["-v"] + _tests)
    if exit_code == 0:
        print("\n[+] ALL LEVEL 6 SOVEREIGN MODULE TESTS 100% GREEN PASS!")
    else:
        print(f"\n[-] FAIL: Tests exited with code {exit_code}")
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
