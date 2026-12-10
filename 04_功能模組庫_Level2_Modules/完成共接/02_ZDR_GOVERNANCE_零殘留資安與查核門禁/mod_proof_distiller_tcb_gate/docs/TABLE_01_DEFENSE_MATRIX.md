# TABLE 01 :: PG-MOD-87 Defense & Invariant Matrix (Pure ASCII)

| Defense Layer | Threat Vector | Deterministic Enforcement | Hard Threshold | Fallback / Action |
| :--- | :--- | :--- | :--- | :--- |
| L1 Spec Lock | Definition Drift | Canonical SHA-256 baseline match | Exact 64-hex match | HITL_APPROVAL_REQUIRED_8PCT_GATE (1.35x damping) |
| L2 Axiom Guard | Axiom Smuggling / sorry / unsafe | Forbidden token scan + whitelist diff | 0 unauthorized axioms | HITL_APPROVAL_REQUIRED_8PCT_GATE (1.35x damping) |
| L3 Termination | Infinite Recursion (def fake := fake) | Kahn topological sort & self-loop check | 0 cycles in proof DAG | HITL_APPROVAL_REQUIRED_8PCT_GATE (1.35x damping) |
| L4 Type Contract | Multi-AI Handoff Drift | Curry-Howard field type & invariant check | 0 contract violations | Reject & route to 8pct HITL gate |
| L5 Hardware Fuse | VRAM Runaway | Pre-audit VRAM boundary check | < 50.0 GB | HARD_STOP_VRAM_FUSE |
| L6 Memory ZDR | Secret / Proof Residual Leak | 3-Pass DoD overwrite (0xAA->0x55->0x00) | Exact 0.00 MB residual | WORM SHA-256 receipt sealed |
