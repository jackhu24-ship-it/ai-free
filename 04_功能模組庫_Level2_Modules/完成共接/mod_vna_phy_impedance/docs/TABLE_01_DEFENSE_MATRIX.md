# TABLE 01 :: Defense Matrix (PG-MOD-84-VNA-PHY-ORACLE)

| Phase            | Core task                                             | Latency / VRAM bound      | Critical boundary                              | Fallback / defense                                             |
|------------------|-------------------------------------------------------|---------------------------|------------------------------------------------|---------------------------------------------------------------|
| Phase 1 Ingress  | finite check, freq axis, SOL cal-kit, passivity       | zero extra alloc          | NaN/Inf; |S|>1; non-monotonic; bad cal-kit        | CalibrationBoundaryError hard-abort -> FAULT_LOCKED           |
| Phase 2 Staging  | fixed ASCII staging buffer, Port Extension de-embed   | VRAM <= 50.0 GB           | VRAM > 50.0 GB; residual phase > 10 deg        | VRAMCircuitBreakerError; note TRL/De-embedding; no claim perfect de-embed |
| Phase 3 Compute  | route S11 vs Shunt-Thru S21; extract R/X/SRF          | pure-Python (1.85us Rust target NOT claimed) | |Z|<1 Ohm + no S21; past SRF; ground-loop floor | force Shunt-Thru S21; 1.35x damping; Braid Breaker + lower IFBW; honest note |
| Phase 4 Governance | 3-Pass DoD wipe, weakref audit, WORM SHA-256        | residual 0.00 MB          | residue != 0; weakrefs_alive != 0              | retry wipe; refuse seal (FAULT_LOCKED)                        |

Notes:
- Track B pure-Python; hardware <=1.85us target NOT verified; no Rust no_std in v1.0.
- ASIL-D-style guard only; not certified. No TMR/FMEDA quantitative claims.
- HIL_PHYSICAL reserved; no real instrument connectivity claimed; SIL_MOCK provided.
- Shunt-Thru noise floor honestly reported; cannot guarantee milli-Ohm accuracy
  without instrument noise-floor data.
