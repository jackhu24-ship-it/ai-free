# Table 1: Global Macro Integration Resource & Defense Matrix

| Subsystem | Metric Bound | Nominal Target | Hard Limit Trip | Defense Action | ZDR Policy |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Loop 1: Pipeline Stream** | Critic Window Latency | `<= 0.50 ms` | `> 15.0 ms` | Non-Default Stream Event Sync & Zero-Copy FFI | `2-Pass 0xAA->0x00 (0.00MB)` |
| **Loop 2: Actuation Reflex** | Geodesic Residual `e` | `<= 0.08 rad` | `> 0.25 rad` | Bypass High-Level Loop + IRQ + Escape Cone (`-6.5m/s2`) | `2-Pass 0xAA->0x00 (0.00MB)` |
| **Loop 2: VRAM Sentinel** | Allocated VRAM | `<= 24.0 GB` | `> 50.0 GB` | Immediate ASIL-D E-STOP & Buffer Wipe | `2-Pass 0xAA->0x00 (0.00MB)` |
| **Loop 3: Synaptic LoRA** | Prompt Compression | `>= 80.0 %` | Loss Divergence | Zero-Init LoRA Weight Solidification | `2-Pass 0xAA->0x00 (0.00MB)` |
