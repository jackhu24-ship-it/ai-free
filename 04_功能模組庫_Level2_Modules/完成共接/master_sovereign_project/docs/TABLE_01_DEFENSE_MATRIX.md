# Table 01: Resource Allocation & Defense Matrix (PG-MOD-MASTER-SOVEREIGN-PROJECT)

| Safety Metric | Nominal Target | Alert Threshold | Hard Gate Limit | Defense & Damping Action | ASIL Level |
| :--- | :---: | :---: | :---: | :--- | :---: |
| **Input Spec Bounds** | Strict Schema Valid | Schema Warning | Corrupt Directive | Immediate `ValueError` Ingress Block | ASIL-D |
| **GPU VRAM Allocation** | <= 32,768 MB | 49,152 MB (48GB) | > 51,200 MB (50GB) | `RuntimeError` Hard Breaker E-STOP | ASIL-D |
| **Execution Latency** | <= 1.85 us | 10.0 us | > 50.0 ms | Engage 1.35x Dynamic Damping | ASIL-D |
| **ZDR Memory Residual** | 0.000000 MB | > 0.0001 MB | Any non-zero scratch | 2-Pass (0xAA -> 0x00) Physical Wipe | ASIL-D |
