#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
PHANToM Grid :: Final Comprehensive Module Inventory & Co-Integration Audit Scanner
Checks across:
1. 04_功能模組庫_Level2_Modules vs 04_功能模組庫_Level2_Modules/完成共接
2. 03_研發專區/PHANTOM_GRID_Aria_Titan/src/engine/modules
3. 05_商業展示專區
4. 01_賽事專區
5. C:\Users\user\mirror_sandbox
6. C:\Users\user\.gemini\config\skills
"""
from pathlib import Path

GDRIVE = Path(r"G:\我的雲端硬碟\260803_opencode")
WORKTREE = Path(r"C:\Users\user\.gemini\antigravity\worktrees\260803_opencode\start_new_development")
SANDBOX = Path(r"C:\Users\user\mirror_sandbox")
SKILLS = Path(r"C:\Users\user\.gemini\config\skills")


def scan_all() -> None:
    l2_dir = GDRIVE / "04_功能模組庫_Level2_Modules"
    comp_dir = l2_dir / "完成共接"

    comp_names = {
        p.name for p in comp_dir.iterdir() if p.is_dir() and not p.name.startswith(".") and p.name != "src"
    }
    l2_names = {
        p.name
        for p in l2_dir.iterdir()
        if p.is_dir() and p.name not in ("完成共接", "src") and not p.name.startswith(".")
    }

    print(f"[1] 04_功能模組庫_Level2_Modules Top-Level Count: {len(l2_names)}")
    print(f"[2] 04_功能模組庫_Level2_Modules/完成共接 Count : {len(comp_names)}")
    missing_in_comp = sorted(l2_names - comp_names)
    print(f"    -> Top-Level L2 NOT in 完成共接: {missing_in_comp}")
    only_in_comp = sorted(comp_names - l2_names)
    print(f"    -> In 完成共接 but not Top-Level L2: {only_in_comp}")

    # Check 03_研發專區/PHANTOM_GRID_Aria_Titan/src/engine/modules
    aria_mods_dir = GDRIVE / "03_研發專區" / "PHANTOM_GRID_Aria_Titan" / "src" / "engine" / "modules"
    aria_mods = set()
    if aria_mods_dir.exists():
        aria_mods = {p.name for p in aria_mods_dir.iterdir() if p.is_dir() and not p.name.startswith(".") and p.name != "__pycache__"}
    print(f"\n[3] 03_研發專區/.../src/engine/modules Count: {len(aria_mods)} -> {sorted(aria_mods)}")
    aria_not_in_comp = sorted(aria_mods - comp_names)
    print(f"    -> Aria engine/modules NOT in 完成共接: {aria_not_in_comp}")

    # Check C:\Users\user\mirror_sandbox
    sb_mods = set()
    if SANDBOX.exists():
        sb_mods = {p.name for p in SANDBOX.iterdir() if p.is_dir() and not p.name.startswith(".")}
    print(f"\n[4] C:\\Users\\user\\mirror_sandbox Count: {len(sb_mods)}")
    sb_not_in_comp = sorted(sb_mods - comp_names)
    print(f"    -> Mirror Sandbox NOT in 完成共接: {sb_not_in_comp}")

    # Check 05_商業展示專區
    comm_dir = GDRIVE / "05_商業展示專區"
    comm_mods = {p.name for p in comm_dir.iterdir() if p.is_dir() and not p.name.startswith(".")} if comm_dir.exists() else set()
    print(f"\n[5] 05_商業展示專區 Count: {len(comm_mods)} -> {sorted(comm_mods)}")

    # Check 01_賽事專區
    tourn_dir = GDRIVE / "01_賽事專區"
    tourn_mods = {p.name for p in tourn_dir.iterdir() if p.is_dir() and not p.name.startswith(".")} if tourn_dir.exists() else set()
    print(f"\n[6] 01_賽事專區 Count: {len(tourn_mods)} -> {sorted(tourn_mods)}")

    # Check .gemini/config/skills
    skill_mods = {p.name for p in SKILLS.iterdir() if p.is_dir() and not p.name.startswith(".")} if SKILLS.exists() else set()
    print(f"\n[7] .gemini/config/skills Count: {len(skill_mods)} -> {sorted(skill_mods)}")

    # Check Worktree vs G-Drive 完成共接 diff
    wt_comp_dir = WORKTREE / "04_功能模組庫_Level2_Modules" / "完成共接"
    wt_comp_names = {
        p.name for p in wt_comp_dir.iterdir() if p.is_dir() and not p.name.startswith(".") and p.name != "src"
    }
    print(f"\n[8] Worktree vs G-Drive 完成共接 Diff:")
    print(f"    -> In G-Drive but not Worktree: {sorted(comp_names - wt_comp_names)}")
    print(f"    -> In Worktree but not G-Drive: {sorted(wt_comp_names - comp_names)}")


if __name__ == "__main__":
    scan_all()
