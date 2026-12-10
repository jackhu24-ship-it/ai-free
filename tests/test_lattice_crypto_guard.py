# -*- coding: utf-8 -*-
"""Top-level test hook for PG-MOD-22-LATTICE-GUARD."""

import sys
from pathlib import Path

mod_base = Path(__file__).resolve().parent.parent / "04_功能模組庫_Level2_Modules"
MOD_DIR = mod_base / "lattice_crypto_guard"
if str(MOD_DIR) not in sys.path:
    sys.path.insert(0, str(MOD_DIR))

from tests.test_lattice_closure import test_unified_lattice_closure  # noqa: E402


def test_lattice_crypto_guard_top_level():
    test_unified_lattice_closure()
