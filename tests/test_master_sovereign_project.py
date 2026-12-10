# -*- coding: utf-8 -*-
"""Top-level test hook for PG-MOD-MASTER-SOVEREIGN-PROJECT."""

import sys
from pathlib import Path

mod_base = Path(__file__).resolve().parent.parent / "04_功能模組庫_Level2_Modules"
MOD_DIR = mod_base / "master_sovereign_project"
if str(MOD_DIR) not in sys.path:
    sys.path.insert(0, str(MOD_DIR))

from tests.test_closure import test_unified_master_closure  # noqa: E402


def test_master_sovereign_project_top_level():
    test_unified_master_closure()
