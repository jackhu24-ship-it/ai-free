# Table 01: Resource Allocation & Defense Matrix (PG-MOD-38-ATMOS-PHYS-FIELD)

| Safety Metric | Nominal Target | Alert Threshold | Hard Gate Limit | Defense & Damping Action | ASIL Level |
| :--- | :---: | :---: | :---: | :--- | :---: |
| **Input Physical Bounds** | $R \ge 0, \sigma > 0, h \ge 0$ | Any zero extinction | Negative or NaN/Inf | Immediate `ValueError` Ingress Block | ASIL-D |
| **GPU VRAM Allocation** | $\le 32,768\,\text{MB}$ | $49,152\,\text{MB}$ | $> 51,200\,\text{MB}$ (50GB) | `RuntimeError` VRAM Meltdown Guard | ASIL-D |
| **Wind Shear Velocity** | $\le 35.0\,\text{m/s}$ | $48.0\,\text{m/s}$ | $> 55.0\,\text{m/s}$ | Engage `1.35x` Structural Damping Scalar | ASIL-D |
| **ZDR Memory Residual** | `0.000000 MB` | `> 0.0001 MB` | Any non-zero scratch | 2-Pass (`0xAA -> 0x00`) Physical Wipe | ASIL-D |
