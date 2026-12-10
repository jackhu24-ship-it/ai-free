#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Main Entrypoint for PHANTOM GRID :: Otari Sovereign Open-Weight LLM Gateway & Geodesic Router."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from src.runner import *

if __name__ == "__main__":
    import subprocess
    subprocess.run([sys.executable, str(HERE / "tests" / "run_test_task.py")], check=True)
