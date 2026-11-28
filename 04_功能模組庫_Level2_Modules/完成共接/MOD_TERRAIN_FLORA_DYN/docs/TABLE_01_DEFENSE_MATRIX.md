# Table 01: Resource Allocation & Defense Matrix (PG-MOD-39-TERRAIN-FLORA-DYN)

| Phase | Metric | Hard Gate | Recovery Strategy | ASIL Level |
| :--- | :--- | :--- | :--- | :---: |
| Phase 1: Ingress | Terrain & Flora Bounds | $k > 0, h \ge 0, \phi \in (0, 1)$, Zero NaN | Immediate `ValueError` Block | ASIL-D |
| Phase 2: Staging | GPU VRAM & Dual-Stream | $\le 51,200.0\,\text{MB}$ | `RuntimeError` VRAM Meltdown Guard | ASIL-D |
| Phase 3: Compute | Canopy Deflection & Mud Beta | $\theta \le 0.7854\,\text{rad}$, $\beta \in [5, 45]$ | Engage `1.35x` Damping & Clamp Beta | ASIL-D |
| Phase 4: Governance | Scratchpad Residual | Strict `0.00 MB` | 2-Pass Overwrite (`0xAA -> 0x00`) + WORM Seal | ASIL-D |
