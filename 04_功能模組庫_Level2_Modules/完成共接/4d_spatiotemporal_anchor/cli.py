#!/usr/bin/env python3
"""
PHANToM Grid - Level 4 Sovereign CLI for PG-MOD-01 4D Spatiotemporal Anchor.
Strictly Pure ASCII Compliant. Line length <= 100 characters.
"""

from pathlib import Path
import sys

_mod_dir = Path(__file__).resolve().parent
if str(_mod_dir) not in sys.path:
    sys.path.insert(0, str(_mod_dir))

from spatiotemporal_anchor import SpatiotemporalAnchor  # noqa: E402


def main() -> None:
    anchor = SpatiotemporalAnchor()
    print(f"[+] PG-MOD-01 4D Spatiotemporal Anchor Ready: {type(anchor).__name__}")


if __name__ == "__main__":
    main()
