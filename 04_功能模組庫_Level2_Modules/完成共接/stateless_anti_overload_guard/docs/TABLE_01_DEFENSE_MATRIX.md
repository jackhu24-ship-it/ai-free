# Table 01: Stateless Anti-Overload Defense Matrix

| Execution Phase | Core Kernel & Module | Critical Telemetry Metric | Hard Gate Boundary | Damping & Self-Healing Strategy |
| :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | `ContextRegisterFreezer` | Cross-domain context pollution / routing tier | Strict single-track isolation; 90% routine tasks via Rust 0-Token | Freeze inactive registers, forbid dumping global repo rules into active prompt |
| **Phase 2: Staging** | `OnDemandModuleMounter` | Mounted modules count / slice lines / initial VRAM | Mount <= 2 modules per turn; VRAM < 50.0 GB | Extract only upstream/downstream interface signatures (surgical slice) |
| **Phase 3: Compute** | `HysteresisOverloadKernel` | Retry loop count / cumulative fatigue / latency | Kernel latency <= 1.85 us; retry loops < 3; TMR agreement | Engage 1.35x rigid damping and auto-rebirth when loops >= 3 or VRAM >= 46.0 GB |
| **Phase 4: Governance**| `PreZDR & 3-Pass Wiper` | Physical RAM residual / WORM receipt SHA-256 | Residual = 0.00 MB; weakref purged | Distill sanitized lesson, execute 0xAA -> 0x55 -> 0x00 zeroing |
