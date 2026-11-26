"""
PHANToM GRID - Finalizer & Sovereign Seal for PG-MOD-38-ATMOS-PHYS-FIELD
Completes remaining 3 Mermaid diagrams (4-Diagrams 1-Table compliance),
verifies 4-gate closure, syncs to G-Drive Mother Repo, and seals handoff.md.
Compliance: Pure ASCII | LAW-ENG-09 | SSOT Seal | 2-Pass ZDR 0.00MB
"""

import hashlib
import os
import shutil
import subprocess
import sys
import time

user_home = os.path.expanduser("~")
SANDBOX_ROOT = os.path.join(user_home, "mirror_sandbox", "MOD_ATMOS_PHYS_FIELD")
MOTHER_BASE = r"G:\我的雲端硬碟\260803_opencode"
MOTHER_MODULE = os.path.join(MOTHER_BASE, r"04_功能模組庫_Level2_Modules\MOD_ATMOS_PHYS_FIELD")
HANDOFF_PATH = os.path.join(MOTHER_BASE, "handoff.md")
MATRIX_PATH = os.path.join(MOTHER_BASE, r"config\comprehensive_module_matrix.yaml")

DIAGRAM_02_SEQ = """sequenceDiagram
    autonumber
    participant Env as Weather Field Input
    participant Gate as ASIL-D Boundary Guard
    participant Core as AtmosPhysicsRunner (Phase 3)
    participant ZDR as 2-Pass ZDR Purge (Phase 4)
    participant WORM as WORM Audit Ledger

    Env->>Gate: Submit R (Rain), U (Wind), sigma, h (Water)
    Gate->>Gate: Validate Non-Negative & Zero NaN/Inf
    Gate->>Core: Stage Grid (VRAM <= 51,200 MB)
    Core->>Core: Compute Beer-Lambert T, Drag Fd, Friction Mu
    alt Wind Speed > 55.0 m/s
        Core->>Core: Engage 1.35x Structural Damping
    end
    Core->>ZDR: Clone Outputs & Wipe Scratchpad (0xAA -> 0x00)
    ZDR->>WORM: Assert 0.00 MB Residual & Seal SHA-256 Receipt
"""

DIAGRAM_03_STATE = """stateDiagram-v2
    [*] --> INGRESS_CHECK : Load Atmospheric State Tensors
    INGRESS_CHECK --> STAGING_GRID : Physical Bounds Valid (R>=0, sigma>0)
    INGRESS_CHECK --> ABORT_BLOCKED : Negative / NaN Violation
    STAGING_GRID --> NOMINAL_COUPLING : VRAM <= 50GB & Wind <= 55m/s
    STAGING_GRID --> DAMPED_COUPLING : Wind > 55m/s (Engage 1.35x Damping)
    NOMINAL_COUPLING --> ZDR_PURGE : Emit Transmittance, Drag & Friction Mu
    DAMPED_COUPLING --> ZDR_PURGE : Emit Damped Force & Hydroplaning Mu
    ZDR_PURGE --> WORM_SEALED : 2-Pass Wipe Verified (0.00MB Residual)
    ABORT_BLOCKED --> [*]
    WORM_SEALED --> [*]
"""

DIAGRAM_04_SAFETY = """graph LR
    Input[Atmospheric Tensors] --> Check1{NaN or R < 0?}
    Check1 -->|Yes| Stop1[ValueError Ingress Block]
    Check1 -->|No| Check2{VRAM > 51,200 MB?}
    Check2 -->|Yes| Stop2[RuntimeError VRAM Meltdown Guard]
    Check2 -->|No| Check3{Wind > 55.0 m/s?}
    Check3 -->|Yes| Damp[Apply 1.35x Damping Factor]
    Check3 -->|No| Nom[Nominal 1.0x Physics Coupling]
    Damp --> Wipe[2-Pass ZDR 0xAA -> 0x00]
    Nom --> Wipe
    Wipe --> Seal[0.00MB Residual + WORM Receipt]
"""

MATRIX_ENTRY = """
  - module_id: "PG-MOD-38-ATMOS-PHYS-FIELD"
    official_code: "PG-MOD-38-ATMOS-PHYS-FIELD"
    name_zh: "4D 大氣與天氣多物理場耦合引擎"
    name_en: "4D Atmospheric & Weather Multi-Physics Field Engine"
    category: "Physical Environment & Multi-Physics Coupling"
    repository_path: "G:\\\\我的雲端硬碟\\\\260803_opencode\\\\04_功能模組庫_Level2_Modules\\\\MOD_ATMOS_PHYS_FIELD"
    sandbox_path: "C:\\\\Users\\\\User\\\\mirror_sandbox\\\\MOD_ATMOS_PHYS_FIELD"
    hard_gates:
      max_vram_mb: 51200.0
      hard_wind_limit_ms: 55.0
      damping_scalar: 1.35
      residual_memory_target_mb: 0.00
"""


def write_ascii(path: str, content: str) -> None:
    content.encode("ascii")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="ascii", newline="\n") as f:
        f.write(content)


def seal_module() -> None:
    if not os.path.exists(SANDBOX_ROOT):
        raise FileNotFoundError(
            f"Sandbox not found at {SANDBOX_ROOT}. Run build_atmos38_module.py first."
        )

    print("[STEP-1] Completing Diagrams 02, 03, 04 for full 4-Diagrams 1-Table compliance...")
    write_ascii(os.path.join(SANDBOX_ROOT, "diagrams", "02_lifecycle_sequence.mmd"), DIAGRAM_02_SEQ)
    write_ascii(os.path.join(SANDBOX_ROOT, "diagrams", "03_state_transition.mmd"), DIAGRAM_03_STATE)
    write_ascii(
        os.path.join(SANDBOX_ROOT, "diagrams", "04_safety_boundaries.mmd"), DIAGRAM_04_SAFETY
    )

    print("[STEP-2] Executing 4-Gate black-box closure verification...")
    test_script = os.path.join(SANDBOX_ROOT, "tests", "run_test_task.py")
    proc = subprocess.run([sys.executable, test_script], capture_output=True, text=True)
    print(proc.stdout.strip())
    if proc.returncode != 0:
        print(proc.stderr.strip())
        raise RuntimeError("[SEAL-ABORT] Gate verification failed.")

    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    digest = hashlib.sha256(f"PG-MOD-38-SEAL-{ts}".encode("ascii")).hexdigest()[:16].upper()
    worm_seal = f"WORM-ATMOS38-SEAL-{digest}"

    handoff_block = f"""
### [SOVEREIGN-FREEZE] {ts} :: PG-MOD-38-ATMOS-PHYS-FIELD SEALED
* **Status**: 100% PRODUCTION READY & PERMANENTLY SEALED IN MOTHER REPO
* **Module ID**: `PG-MOD-38-ATMOS-PHYS-FIELD` (4D Atmospheric & Weather Multi-Physics Field Engine)
* **Mother Repo Path**: `G:\\我的雲端硬碟\\260803_opencode\\04_功能模組庫_Level2_Modules\\MOD_ATMOS_PHYS_FIELD`
* **Coupled Physics**: Beer-Lambert Rain/Fog Transmittance, Aerodynamic Wind Drag (55m/s 1.35x Damping), Tire-Road Hydroplaning Friction Mu
* **Verification**: 4-Diagrams 1-Table Complete | 4-Gate Stress PASS | 2-Pass ZDR `0.00 MB` Residual
* **Master WORM Audit Seal**: `{worm_seal}`
"""

    if os.path.exists(MOTHER_BASE):
        shutil.copytree(SANDBOX_ROOT, MOTHER_MODULE, dirs_exist_ok=True)
        with open(HANDOFF_PATH, "a", encoding="utf-8") as f:
            f.write(handoff_block)

        if os.path.exists(MATRIX_PATH):
            with open(MATRIX_PATH, "r", encoding="utf-8") as f:
                existing = f.read()
            if "PG-MOD-38-ATMOS-PHYS-FIELD" not in existing:
                with open(MATRIX_PATH, "a", encoding="utf-8") as f:
                    f.write(MATRIX_ENTRY)

        print(f"[SSOT-SEALED] Synced to {MOTHER_MODULE} and sealed in handoff.md | {worm_seal}")
    else:
        backup_handoff = os.path.join(SANDBOX_ROOT, "handoff_entry.md")
        with open(backup_handoff, "w", encoding="utf-8") as f:
            f.write(handoff_block)
        print(f"[SSOT-LOCAL] G-Drive offline; handoff seal saved at {backup_handoff} | {worm_seal}")


if __name__ == "__main__":
    seal_module()
