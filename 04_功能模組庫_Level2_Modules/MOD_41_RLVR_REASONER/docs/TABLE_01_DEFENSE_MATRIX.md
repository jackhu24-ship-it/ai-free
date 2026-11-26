# TABLE 01 :: FULL-DIMENSION DEFENSE MATRIX

| Gate ID | Security Dimension | Verification Target | Threshold / Invariant | Fallback / Enforcement Mechanism |
| :--- | :--- | :--- | :--- | :--- |
| **GATE-01** | Nominal Latency | Verification Loop SLA | Latency <= 1.85 us | Fast-path AST evaluate & unrolled comparisons |
| **GATE-02** | Hardware Safety | VRAM Overcommitment | Max VRAM <= 50.0 GB | ASIL-D E-STOP hard trip & context dump |
| **GATE-03** | Algorithmic Stability | Policy Entropy Damping | Damping Ratio >= 1.35x | Rigid KL penalty & policy clipping |
| **GATE-04** | Information Privacy | Zero Residual Memory | Residual Memory == 0.00 MB | 2-Pass ZDR (0xAA -> 0x00) physical purge |
| **GATE-05** | Delivery Audit | Artifact Integrity | Non-empty cover & 0% CJK | Build rejection & WORM signature denial |
