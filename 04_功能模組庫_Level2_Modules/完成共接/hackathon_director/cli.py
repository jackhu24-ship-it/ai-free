#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys
import json
import argparse
from pathlib import Path
MODULE_ROOT = Path(__file__).resolve().parent
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))
from src.runner import AutonomousHackathonDirectorRunner

def main() -> int:
    parser = argparse.ArgumentParser(description="MOD_AUTONOMOUS_HACKATHON_DIRECTOR Sovereign CLI")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    res = AutonomousHackathonDirectorRunner().execute_cycle({"residual_error": 0.08, "vram_gb": 28.0})
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        print(res["verification_output"])
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
