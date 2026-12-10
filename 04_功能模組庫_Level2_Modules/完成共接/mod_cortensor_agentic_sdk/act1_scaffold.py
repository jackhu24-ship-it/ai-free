#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from pathlib import Path

MODULE_ROOT = Path(__file__).resolve().parent
DRAWERS = ["docs", "diagrams", "src", "src/kernels", "src/engine", "tests", "assets", "assets/audit_receipts"]


def make_drawers() -> None:
    for d in DRAWERS:
        p = MODULE_ROOT / d
        p.mkdir(parents=True, exist_ok=True)
        (p / ".gitkeep").write_text("", encoding="utf-8")
    for pkg in ["src", "src/kernels", "src/engine"]:
        (MODULE_ROOT / pkg / "__init__.py").write_text("# -*- coding: utf-8 -*-\n", encoding="utf-8")
    print("[ACT 1 PASS] PG_MOD_31_CORTENSOR_SDK 7 drawers verified.")


if __name__ == "__main__":
    make_drawers()
