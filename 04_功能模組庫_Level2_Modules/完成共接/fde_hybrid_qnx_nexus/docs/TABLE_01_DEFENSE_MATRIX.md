# TABLE 01 :: PG-MOD-57-FDE-HYBRID-QNX-NEXUS Defense & Arbitration Matrix

| Gate ID | Subsystem Pillar | Trigger / Fault Condition | Deterministic Defense Action | Damping / Cost | Residual Memory |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **GATE-01** | QNX 8.0 Microkernel IPC | Unauthorized `secpol` capability or crashed driver | Reject IPC via `MsgError` & isolate user-space resource manager | `<= 1.85 us` | `0.00 MB` (2-Pass ZDR) |
| **GATE-02** | Muse Ember x Firebase Hybrid | Local on-device confidence `< 0.90` | Work-split at `1/3` cost & seamlessly engage hybrid fallback | `66.7%` Saved | `0.00 MB` (2-Pass ZDR) |
| **GATE-03** | Earned Autonomy x CodeTinder | Policy violation or 8% Sovereign Boundary | Demote autonomy level & emit `CodeTinder` Right/Left Swipe Card | `1.35x` Damping | `0.00 MB` (2-Pass ZDR) |
| **GATE-04** | FDE Evals x AWS CDS Bus | Eval score `< 0.95` or unverified fix | Block deployment & trigger two-way diagnostic reply on RCS/SES | `100%` Eval Gate | `0.00 MB` (2-Pass ZDR) |
| **GATE-05** | Pre-ZDR Cognitive Vault | Cycle closure or fault interception | Stage PII-free wisdom into `cognitive_memory_vault` then wipe `0xAA->0x00` | `$0` Local Tier | `0.00 MB` (2-Pass ZDR) |
