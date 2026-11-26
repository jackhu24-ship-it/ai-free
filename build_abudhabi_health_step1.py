# -*- coding: utf-8 -*-
"""
PHANToM GRID :: PG-MOD-28 / 202611_Future_Health_Innovation_AbuDhabi - Step 1 Mirror Sandbox & Drawer Scaffold
Strictly complies with §3.4.40 Golden Trilogy SOP, LAW-ENG-09 Mirror Sandbox Isolation, and Rule 83 Dynamic Path Resolution.
Judge standard: All judged strictly according to file structure and official / PHANToM Grid requirements!
"""
import sys
import shutil
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Rule 83: Dynamic base paths (zero hardcoded drive letters)
REPO_ROOT = Path(__file__).resolve().parent
SANDBOX_DIR = Path.home() / "mirror_sandbox" / "202611_Future_Health_Innovation_AbuDhabi"
TARGET_TOURNAMENT_DIR = REPO_ROOT / "01_賽事專區" / "202611_Future_Health_Innovation_AbuDhabi"

# 7 大標準黃金抽屜拓撲 (§3.4.40)
SUB_DIRS = [
    "docs",
    "diagrams",
    "src",
    "src/engine",
    "src/kernels",
    "tests",
    "assets",
    "assets/audit_receipts",
]


def anchor_abudhabi_step1_scaffold() -> None:
    print("[*] [LAW-ENG-09] Initializing C-Drive Mirror Sandbox for PG-MOD-28 (202611_Future_Health_Innovation_AbuDhabi)...")
    SANDBOX_DIR.mkdir(parents=True, exist_ok=True)

    # Preserve existing match_manifest.yaml from target tournament folder if present
    manifest_src = TARGET_TOURNAMENT_DIR / "match_manifest.yaml"
    if manifest_src.exists():
        shutil.copy2(manifest_src, SANDBOX_DIR / "match_manifest.yaml")
        print(f"    [+] Synced Official Manifest: {SANDBOX_DIR / 'match_manifest.yaml'}")

    for d in SUB_DIRS:
        target = SANDBOX_DIR / d
        target.mkdir(parents=True, exist_ok=True)
        print(f"    [+] Created Sandbox Drawer: {target}")

    # 注入 .gitkeep 保全佔位標籤
    gitkeep = SANDBOX_DIR / "assets" / "audit_receipts" / ".gitkeep"
    gitkeep.touch(exist_ok=True)
    print(f"    [+] Sealed Placeholder: {gitkeep}")

    # Also mirror Step 1 scaffold to G-Drive Tournament Drawer
    TARGET_TOURNAMENT_DIR.mkdir(parents=True, exist_ok=True)
    for d in SUB_DIRS:
        (TARGET_TOURNAMENT_DIR / d).mkdir(parents=True, exist_ok=True)
    (TARGET_TOURNAMENT_DIR / "assets" / "audit_receipts" / ".gitkeep").touch(exist_ok=True)

    print("\n[OK] ACT 1 COMPLETE: PG-MOD-28 / 202611_Future_Health_Innovation_AbuDhabi 7-Drawer Scaffold 100% Anchored!")
    print(f"    C-Drive Sandbox : {SANDBOX_DIR}")
    print(f"    G-Drive Target  : {TARGET_TOURNAMENT_DIR}")
    print("    Ready for Act 2: Spec-First 4-Diagram 1-Table Architecture Generation.")


if __name__ == "__main__":
    anchor_abudhabi_step1_scaffold()
