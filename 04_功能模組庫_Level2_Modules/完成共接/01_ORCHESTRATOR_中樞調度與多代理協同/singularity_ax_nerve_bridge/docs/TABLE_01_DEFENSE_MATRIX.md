# Table 01: Singularity AX Bridge Defense Matrix

| Execution Phase | Core Kernel | Critical Telemetry Metric | Hard Gate Boundary | Strategy |
| :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | `SingularityAXBridgeRunner` | Mounted modules count | Strict <= 2 modules mounted | Freeze non-target domain state |
| **Phase 2: Safety** | `SingularityAXNerveKernel` | PII keywords / Destructive ops | Block delete/format unless approved | Zero-tolerance instant rejection |
| **Phase 3: Dispatch** | `SingularityAXNerveKernel` | Macro signature match / VRAM | VRAM < 50.0 GB; Tree diff valid | 0-Token background invoke |
| **Phase 4: Governance**| `3-Pass ZDR Wiper` | Memory residual / Rollback | Residual = 0.00 MB | LIFO rollback + 3-Pass wipe |
