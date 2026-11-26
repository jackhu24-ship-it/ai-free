# TABLE 01 :: FULL-DIMENSION DEFENSE MATRIX

| Gate ID | Security Dimension | Verification Target | Threshold / Invariant | Fallback / Enforcement Mechanism |
| :--- | :--- | :--- | :--- | :--- |
| **GATE-01** | Nominal Latency | SRAM L1 Latency Check | Latency <= 1.85 us | Fast-path bypass & SIMD vectorization |
| **GATE-02** | Hardware Safety | VRAM Overcommitment | Max VRAM <= 50.0 GB | ASIL-D E-STOP hard trip & context dump |
| **GATE-03** | Dynamics Stability | Rollout Damping Ratio | Damping Ratio >= 1.35x | Rigid geometric braking & energy clamping |
| **GATE-04** | Information Privacy | Zero Residual Memory | Residual Memory == 0.00 MB | 2-Pass ZDR (0xAA -> 0x00) physical purge |
| **GATE-05** | Delivery Audit | Artifact Integrity | Non-empty cover & 0% CJK | Build rejection & WORM signature denial |
