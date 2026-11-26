# Table 01: Neural Feedback Synapse Defense Matrix

| Phase | Core Operators & Modules | Resource Spec | Anti-Pattern | Hard Defense Gate | Damping & Recovery Strategy |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Reflex (Spinal)** | Spinal Nociceptive Reflex Guard | Hardware interrupt direct, Budget <= 1.85us | Wait for brain AI reasoning during short circuit | Response latency <= 1.85us, zero bad frames | Instant inhibit PWM gate signals, enter Safe-State |
| **Phase 2: Proprio (Proprioception)** | Proprioceptive State Estimator | PTP 802.1AS 1000Hz locked, rotor angle sampling | Phase feedback delay causes flux desynchronization | Clock jitter <= 50.0us, angle error <= 0.1 deg | Apply 1.35x temporal window damping compensation |
| **Phase 3: Residual (Error)** | Predictive Residual Synapse | Error difference e(t) = y(t) - y_hat(t) | Open loop ignores physical friction & gravity surges | Residual tracking accuracy >= 99.0%, Loss < 0.05 | High error triggers on-device Physics-LoRA update |
| **Phase 4: Governance (ZDR)** | 2-Pass ZDR Memory Purge | Double overwrite (0xAA -> 0x00), WORM audit | Sensitive neural feedback buffer leak | Residual strictly = 0.00MB, WORM signed | Force physical zeroize and disconnect DMA channels |
