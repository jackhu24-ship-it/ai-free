# PHANToM Grid :: MOD_TYPESETTING_SCROLL Whitepaper (Spec-First 4 Diagrams + 1 Table)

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
