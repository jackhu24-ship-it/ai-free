# -*- coding: utf-8 -*-
"""
PHANTOM GRID :: ARIA TITAN (Root CLI Entrypoint)
"""
import sys
import os

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
LEVEL4_DIR = os.path.join(CURRENT_DIR, "06_終端控制台_Level4_CLI")
if LEVEL4_DIR not in sys.path:
    sys.path.insert(0, LEVEL4_DIR)
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from titan_cli import main

if __name__ == "__main__":
    sys.exit(main())
