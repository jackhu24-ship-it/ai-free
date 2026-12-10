# -*- coding: utf-8 -*-
import sys
import json
from pathlib import Path

MODULE_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(MODULE_ROOT))

from src.runner import RapidStrikeSovereignRunner


def main():
    runner = RapidStrikeSovereignRunner()
    res = runner.execute_cycle({"vram_gb": 28.0, "residual_error": 0.05})
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
