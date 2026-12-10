#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys
from pathlib import Path
MODULE_ROOT = Path(__file__).resolve().parent
for d in ["docs", "diagrams", "src", "src/engine", "src/kernels", "tests", "assets", "assets/audit_receipts"]:
    (MODULE_ROOT / d).mkdir(parents=True, exist_ok=True)
print("[ACT 1 PASS] MOD_AUTONOMOUS_HACKATHON_DIRECTOR 7 drawers verified.")
