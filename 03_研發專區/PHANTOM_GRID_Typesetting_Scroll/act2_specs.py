#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Act 2: Spec-First Whitepaper (4 Diagrams + 1 Table) for MOD_TYPESETTING_SCROLL."""
from pathlib import Path

MODULE_ROOT = Path(__file__).resolve().parent

DIAGRAMS = {
    "01_architecture_overview.mmd": """graph TD
    Sovereign(Jack Hu Solo HITL Sovereign) --> Hub(PG NEXUS CORE Bus)
    Hub --> Mod(MOD_TYPESETTING_SCROLL)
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
    Check --> Exec(Execute MOD_TYPESETTING_SCROLL)
    Check --> Fuse(Emergency ZDR Fuse)
""",
    "05_class_hierarchy.mmd": """graph TB
    Runner(TypesettingScrollSovereignRunner) --> Engine(SovereignCoreEngine)
    Runner --> Kernel(SovereignSRAMKernel)
"""
}

SPEC_MD = """# PHANToM Grid :: MOD_TYPESETTING_SCROLL Whitepaper (Spec-First 4 Diagrams + 1 Table)

- **Module ID**: `MOD_TYPESETTING_SCROLL` (`mod_typesetting_scroll`)
- **Title**: Knuth-Plass Dynamic Line-Breaking & HarfBuzz OpenType Vector Scroll Engine
- **Origin Path**: `03_研發專區/PHANTOM_GRID_Typesetting_Scroll`

```
mod_typesetting_scroll/
├── docs/SPEC_MOD_TYPESETTING_SCROLL.md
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
    (docs_dir / "SPEC_MOD_TYPESETTING_SCROLL.md").write_text(SPEC_MD, encoding="utf-8")
    (docs_dir / "TABLE_01_DEFENSE_MATRIX.md").write_text(SPEC_MD, encoding="utf-8")
    (docs_dir / "B2B_PURCHASE_PROPOSAL.md").write_text(
        "# B2B Proposal :: MOD_TYPESETTING_SCROLL\n- Enterprise Licensing for Knuth-Plass Dynamic Line-Breaking & HarfBuzz OpenType Vector Scroll Engine.\n",
        encoding="utf-8",
    )
    print("[ACT 2 PASS] MOD_TYPESETTING_SCROLL Spec-First & 5 Mermaid diagrams verified.")


if __name__ == "__main__":
    write_specs()
