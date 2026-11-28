#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Level 4 Sovereign CLI for MOD_OPERATION_SOVEREIGN_DOMINION."""
import argparse
import json
import sys
from pathlib import Path

MODULE_ROOT = Path(__file__).resolve().parent
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

from src.runner import OperationSovereignDominionRunner


def main() -> None:
    parser = argparse.ArgumentParser(description="MOD_OPERATION_SOVEREIGN_DOMINION Sovereign CLI")
    parser.add_argument("--json", action="store_true", help="Output JSON receipt")
    args = parser.parse_args()
    runner = OperationSovereignDominionRunner()
    res = runner.execute_cycle({"residual_error": 0.08, "vram_gb": 28.0})
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        print(res["verification_output"])


if __name__ == "__main__":
    main()
