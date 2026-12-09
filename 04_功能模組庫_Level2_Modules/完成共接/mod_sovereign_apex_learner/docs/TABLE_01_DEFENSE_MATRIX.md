# TABLE 01 :: Full-Lifecycle Resource Allocation and Defense Matrix

| Execution Phase | Core Component | Resource and SLA Spec | Critical Failure Mode | Hard Gate Standard | Damping and Recovery Strategy |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | `ApexDampingZDRKernel` | Dispatch <= 1.85 us; Pure ASCII check | NaN/Inf injection, forbidden axiom smuggling, confidence < 0.95 | Finite values, axiom whitelist match, confidence >= 0.95 | Reject illegal payload immediately; lock low-confidence tasks to 8% Sovereign Gate |
| **Phase 2: Staging** | Static Buffer and VRAM Watchdog | Zero-reallocation slab; VRAM < 50.0 GB | VRAM surge >= 50.0 GB or dynamic buffer thrashing | Hard circuit breaker at 50.0 GB | Trip `VRAMCircuitBreakerError`, emit zero safe output, and purge buffer |
| **Phase 3: Compute** | `ApexLearningOrchestrator` and Hysteresis Controller | Checkpoints [0.33, 0.66]; rigid damping 1.35x | Sub-threshold fatigue accumulation, loop runaway, oscillation surge | Cumulative fatigue < 1.00; loop depth <= 12 | Engage 1.35x rigid damping and pre-meltdown hysteresis downshift |
| **Phase 4: Governance** | Pre-ZDR Distiller and 3-Pass ZDR Vault | `0xAA -> 0x55 -> 0x00`; residual == 0.00 MB | PII leakage into distilled ledger or non-zero memory residue | Zero-PII rule signature; 0.00 MB post-wipe residual | Force 3-pass overwrite verification and seal SHA-256 WORM receipt |
