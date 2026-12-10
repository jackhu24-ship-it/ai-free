#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Act 2: Spec-First Whitepaper (4 Diagrams + 1 Table) for MOD_CAD_HARNESS_ENGINE."""
from pathlib import Path

MODULE_ROOT = Path(__file__).resolve().parent

DIAGRAMS = {
    "01_architecture_overview.mmd": """graph TD
    Sovereign(Jack Hu Solo HITL Sovereign) --> Hub(PG NEXUS CORE Bus)
    Hub --> Mod(MOD_CAD_HARNESS_ENGINE)
    Mod --> Kernel(SRAM Microsecond Kernel)
    Mod --> Guard(2Pass ZDR and 50GB Fuse)
""",
    "02_execution_dataflow.mmd": """graph TB
    Ingress(Phase 1 Ingress Validation) --> Staging(Phase 2 Dual Track Staging)
    Staging --> Compute(Phase 3 SubMicrosecond Compute)
    Compute --> Gov(Phase 4 ZDR Wipe and WORM Seal)
""",
    "03_state_machine_safety.mmd": """graph TB
    Idle(Idle State) --> Active(Compute Active)
    Active --> Damped(1.35x Rigid Damping)
    Damped --> ZDR(2Pass ZDR 0xAA to 0x00)
""",
    "04_module_interaction.mmd": """graph LR
    Input(Nexus Bus Signal) --> Check(VRAM Under 85pct and 50GB)
    Check --> Exec(Execute MOD_CAD_HARNESS_ENGINE)
    Check --> Fuse(Emergency ZDR Fuse)
""",
    "05_class_hierarchy.mmd": """graph TB
    Runner(CADHarnessSovereignRunner) --> Engine(SovereignCoreEngine)
    Runner --> Kernel(SovereignSRAMKernel)
"""
}

SPEC_MD = """# PHANToM Grid :: MOD_CAD_HARNESS_ENGINE Whitepaper (Spec-First 4 Diagrams + 1 Table)

- **Module ID**: `MOD_CAD_HARNESS_ENGINE` (`cad_modules`)
- **Title**: AutoCAD Automotive Wire Harness & Connector DXF Automation Engine
- **Origin Path**: `02_模組專區_Level2_CommonModules/cad_modules`

```
cad_modules/
├── docs/SPEC_MOD_CAD_HARNESS_ENGINE.md
├── diagrams/01_architecture_overview.mmd
├── src/runner.py
├── tests/test_closure.py
└── assets/audit_receipts/
```

| Metric | Target SLA | Enforcement |
| :--- | :--- | :--- |
| SRAM Latency | `<= 1.85 us` | Zero-Copy Vectorized Kernel |
| Rigid Damping | `<= 1.35x` | Geodesic Curvature Clamp |
| VRAM Hard Limit | `<= 50.0 GB (<85%)` | Hardware Meltdown Fuse |
| ZDR Residual | `0.00 MB` | 2-Pass Physical Overwrite (`0xAA -> 0x00`) |
"""


def write_specs() -> None:
    diag_dir = MODULE_ROOT / "diagrams"
    diag_dir.mkdir(parents=True, exist_ok=True)
    for fname, content in DIAGRAMS.items():
        for ch in ["[", "]", "{", "}"]:
            assert ch not in content, f"Forbidden char {ch} in {fname}"
        (diag_dir / fname).write_text(content, encoding="utf-8")

    docs_dir = MODULE_ROOT / "docs"
    docs_dir.mkdir(parents=True, exist_ok=True)
    (docs_dir / "SPEC_MOD_CAD_HARNESS_ENGINE.md").write_text(SPEC_MD, encoding="utf-8")
    (docs_dir / "TABLE_01_DEFENSE_MATRIX.md").write_text(SPEC_MD, encoding="utf-8")
    (docs_dir / "B2B_PURCHASE_PROPOSAL.md").write_text(
        "# B2B Proposal :: MOD_CAD_HARNESS_ENGINE\n- Enterprise Licensing for AutoCAD Automotive Wire Harness & Connector DXF Automation Engine.\n",
        encoding="utf-8",
    )
    print("[ACT 2 PASS] MOD_CAD_HARNESS_ENGINE Spec-First & 5 Mermaid diagrams verified.")


if __name__ == "__main__":
    write_specs()
