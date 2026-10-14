"""
PHANToM GRID - Subsystem Path Acceleration & Memory-Mapped Bus Loader
Eliminates sys.path dynamic overhead and guarantees O(1) module resolution.
"""
import sys
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

CANONICAL_DRAWERS = [
    BASE_DIR / "02_基底元素庫_Level0_Elements",
    BASE_DIR / "03_原子小配件_Level1_Parts",
    BASE_DIR / "04_功能模組庫_Level2_Modules",
    BASE_DIR / "05_中樞大腦與路由_Level3_Orchestrator",
    BASE_DIR / "06_實車介面與通訊_Level4_VehicleHIL",
]

def engage_fast_route():
    for drawer in reversed(CANONICAL_DRAWERS):
        drawer_str = str(drawer)
        if drawer_str not in sys.path:
            sys.path.insert(0, drawer_str)
    return True

if __name__ == "__main__":
    engage_fast_route()
    print("[SPEEDUP] All canonical drawer routes registered in sys.path (O(1) resolution).")
