# TABLE 01 :: PG-MOD-56-COLOSSEUM-CODEX Defense & Arbitration Matrix

| Gate ID | Subsystem Pillar | Trigger / Fault Condition | Deterministic Defense Action | Damping / Cost | Residual Memory |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **GATE-01** | Aristotle Rust-to-Lean | Rounding drift or cancellation path bug | Emit `Refuted` + Runnable Counterexample | `1.35x` Damping | `0.00 MB` (2-Pass ZDR) |
| **GATE-02** | Constellation x Rotor | Premature key release or crashed proposer | Drop unsealed block; merge surviving 50ms slots at 200ms | `0%` Front-Run | `0.00 MB` (2-Pass ZDR) |
| **GATE-03** | TEE Enclave Witness | Spoofed enclave key or CU > 1,500 | Reject untrusted inference & engage E-STOP | `<= 1,500 CU` | `0.00 MB` (2-Pass ZDR) |
| **GATE-04** | xark Groth16 x Mandates | Agent pull request > Mandate cap or proof != 256B | Block unauthorized debit & stage cognitive lesson | `256-Byte` ZK | `0.00 MB` (2-Pass ZDR) |
| **GATE-05** | Pre-ZDR Cognitive Vault | Cycle completion or anomaly interception | Stage sanitized lesson into `cognitive_memory_vault` then wipe `0xAA->0x00` | `$0` Local Tier | `0.00 MB` (2-Pass ZDR) |
