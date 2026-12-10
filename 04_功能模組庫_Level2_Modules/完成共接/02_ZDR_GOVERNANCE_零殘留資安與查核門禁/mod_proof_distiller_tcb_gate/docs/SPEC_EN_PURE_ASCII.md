# PG-MOD-87-PROOF-DISTILLER :: Pure ASCII Technical Specification

1. Module ID: PG-MOD-87-PROOF-DISTILLER (Alias: MOD_PROOF_DISTILLER_TCB_GATE)
2. Architecture: Dual-Track Neuro-Symbolic Verification Gate (de Bruijn Criterion)
   - Track B (TCB Kernel): src/kernels/tcb_proof_kernel.py (zero external dependencies, line-by-line auditable).
   - Track A (4-Phase Runner): src/engine/runner.py (3-Box cognitive brief + 8pct HITL gate + WORM).
3. Core Invariants:
   - Spec Baseline SHA-256 Lock: blocks silent premise tampering.
   - Axiom Footprint Whitelist: blocks hidden axioms and forbidden keywords (sorry, admit, unsafe, axiom, eval).
   - DAG Cycle Check & Compression: blocks non-terminating proofs and distills large traces into Top-K key lemmas.
   - Failing Type Contract Gate: enforces Curry-Howard propositions-as-types on engineering outputs.
   - Hardware & ZDR Safety: VRAM < 50.0 GB hard fuse, 1.35x rigid damping on breach, 3-Pass DoD ZDR (0xAA->0x55->0x00) with 0.00 MB residual.
4. Cost & Governance:
   - $0 Paid Cloud dependency (pure local deterministic execution).
   - Pre-ZDR zero-PII rule distillation only; raw payloads destroyed before return.
