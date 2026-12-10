#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Zero-Burden Working Directory Bridge for PG-NEXUS-CORE Star Bus Integrator."""
import runpy
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

TARGET_SCRIPT = ROOT_DIR / "src" / "orchestrator" / "nexus_bus_integrator.py"

if __name__ == "__main__":
    runpy.run_path(str(TARGET_SCRIPT), run_name="__main__")
