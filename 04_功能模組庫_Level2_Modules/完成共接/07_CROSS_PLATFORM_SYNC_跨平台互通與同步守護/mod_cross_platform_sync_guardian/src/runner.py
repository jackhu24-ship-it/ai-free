# -*- coding: utf-8 -*-
"""PG-MOD-105 runner: delegate to the cross-platform sync kernel CLI."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cross_platform_sync import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
