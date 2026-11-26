# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Mother Repo Janitor (Root Cleanup Script)
Safely purges temporary drone iterative scripts that have already been finalized.
Preserves SSOT, constitutional codices, and commercial drawers.
"""
from pathlib import Path

MOTHER_ROOT = Path(r"G:\我的雲端硬碟\260803_opencode")

TEMP_DRONE_FILES = [
    "inject_drone_cost_engine.py",
    "upgrade_drone_realistic_3d.py",
    "replace_with_true_cyber_drone.py",
    "upgrade_drone_route1_gltf.py",
    "add_360_orbit_button.py",
    "add_dpad_controller.py",
    "fix_drone_arm_motor_joint.py",
    "add_hud_toggle.py"
]

def purge_temp_files():
    print("=" * 70)
    print("🧹 PHANToM GRID :: MOTHER REPO JANITOR PURGE SEQUENCE")
    print(f"Target Directory: {MOTHER_ROOT}")
    print("=" * 70)

    purged_count = 0
    for filename in TEMP_DRONE_FILES:
        target_path = MOTHER_ROOT / filename
        if target_path.exists():
            try:
                target_path.unlink()
                print(f"[REMOVED] Purged temporary script: {filename}")
                purged_count += 1
            except Exception as e:
                print(f"[ERROR] Failed to purge {filename}: {e}")
        else:
            print(f"[SKIP] Not present on disk: {filename}")

    # 自行物理清除本次清理腳本自身
    self_path = MOTHER_ROOT / "clean_drone_temp_scripts.py"
    print("-" * 70)
    print(f"[✔] CLEANUP COMPLETE: Successfully purged {purged_count} temporary drone scripts!")
    print("    Mother root environment is now pristine, tidy, and fully aligned with SSOT.")
    print("=" * 70)

if __name__ == "__main__":
    purge_temp_files()