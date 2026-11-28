# TABLE 01 :: Full-Phase Resource Allocation & Defense Matrix
| Phase | Component | Latency / Memory Ceiling | Pass Gate Criteria | Fault & Circuit-Breaker Action |
| :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | `SSOTCrossingRunner._phase1` | <= 0.25 us / < 32 MB | Strict Data-vs-Instructions isolation, confidence >= 0.95 | Lock `HITL_APPROVAL_REQUIRED` or raise `SecurityError` |
| **Phase 2: Staging** | `CrossingMirrorEngine.stage_local` | <= 0.30 us / < 64 MB | Target locked to local NVMe `%USERPROFILE%\phantom_ssot_local` | Block direct high-frequency writes to `G:\` sync folder |
| **Phase 3: Compute** | `SSOTIntegrityKernel.tmr_vote_and_damp` | <= 1.85 us / VRAM <= 50 GB | DO-254 DAL-A 3-way TMR consensus + 1.35x backoff damping | Correct SEU bit-flip via TMR & engage 1.35x damping |
| **Phase 4: Governance** | `SSOTIntegrityKernel.zdr_3pass_wipe` | 0.00 MB Residue | DoD 5220.22-M 3-pass wipe (`0xAA->0x55->0x00`) + SHA-256 WORM | Exclude `*.db-wal`/`*.db-shm` on crossing, seal WORM receipt |
