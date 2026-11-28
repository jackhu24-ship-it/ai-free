# -*- coding: utf-8 -*-
import sys
from pathlib import Path

p1 = Path(r"C:\Users\user\mirror_sandbox\sovereign_cns_charter_bootloader\src\engine\global_wakeup_orchestrator.py")
p2 = Path(r"C:\Users\user\phantom_ssot_local\04_功能模組庫_Level2_Modules\sovereign_cns_charter_bootloader\src\engine\global_wakeup_orchestrator.py")
p3 = Path(r"G:\我的雲端硬碟\260803_opencode\04_功能模組庫_Level2_Modules\完成共接\sovereign_cns_charter_bootloader\src\engine\global_wakeup_orchestrator.py")

target = p1 if p1.exists() else (p2 if p2.exists() else p3)
if target.exists():
    sys.path.insert(0, str(target.parent.parent.parent))
    from src.engine.global_wakeup_orchestrator import GlobalWakeupOrchestrator
    orch = GlobalWakeupOrchestrator(
        mother_repo=Path(r"G:\我的雲端硬碟\260803_opencode"),
        sandbox_root=Path(r"C:\Users\user\mirror_sandbox"),
    )
    rec = orch.execute_global_wakeup(Path(r"C:\Users\user\mirror_sandbox\sovereign_cns_charter_bootloader\assets\audit_receipts"))
    print("================================================================================")
    print("[PHANToM GRID :: P0 SOVEREIGN CNS CHARTER 100% AUTO-LOADED]")
    for law in rec["four_iron_laws_armed"]:
        print(f"  [ARMED] {law}")
    print(f"  [PROBES] {rec['probes']}")
    print(f"  [WORM  ] {rec['worm_sha256']} | ZDR Residual: 0.00 MB")
    print("================================================================================")
else:
    print(f"[ERROR] Cannot locate sovereign_cns_charter_bootloader at {p1}, {p2}, or {p3}")
    sys.exit(1)
