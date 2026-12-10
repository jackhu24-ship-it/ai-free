# PG-MOD-84-VNA-PHY-ORACLE :: VNA Physical-Layer Impedance, Dual-Topology Routing & SRF Defense Engine

Module ID : PG-MOD-84-VNA-PHY-ORACLE
Drawer    : mod_vna_phy_impedance
Domain    : EDGE_PHYSICS
Tier      : SS-TIER (verifiable v1.0 scope; see honest gaps below)
Sandbox   : LAW-ENG-09 isolated mirror sandbox

## 1. Spec-First Scope (honest)

Deterministic physical-layer measurement assistant. It does NOT talk to hardware
in v1.0. It ingests already-measured S-parameter tensors (one-port S11, optional
two-port S21) plus optional SOL Cal Kit parasitic bounds, validates physical
passivity, de-embeds a lossless fixture (Port Extension), computes complex
impedance R + jX, routes between one-port S11 and two-port Shunt-Thru S21 for
milli-Ohm accuracy, detects self-resonant-frequency (SRF) polarity inversion,
applies 1.35x rigid damping, flags low-frequency ground-loop floor, and seals
results with 3-Pass DoD 5220.22-M ZDR + WORM SHA-256.

## 2. Core Math (verified in tests)

- One-port reflection: Z = Z0 * (1 + S11) / (1 - S11), Z0 = 50 Ohm.
- Passivity (necessary, not sufficient): |S11| <= 1, |S21| <= 1; anything >1 is
  non-physical and hard-aborts (CalibrationBoundaryError).
- Port Extension de-embedding (lossless fixture two-way delay + loss):
    S_de = S_raw * 10^(loss_db/20) * exp(+j * 4 * pi * f * tau), tau in seconds.
  Reference plane pushed to the DUT pad. Residual phase budget documented
  <= 10 deg; this module does not silently claim perfect de-embedding for real
  lossy/dispersive fixtures.
- Two-port Shunt-Thru (shunt-to-ground; S21 normalized to through reference;
  fixture calibrated out): Z = (Z0/2) * S21 / (1 - S21) = 25 * S21/(1-S21).
  Choose Shunt-Thru when |Z|_est < 1 Ohm (one-port S11 sensitivity collapses
  below ~1 Ohm); one-port S11 is accurate down to ~1 Ohm; Shunt-Thru reaches
  milli-Ohm if the measurement noise floor permits.
- SRF polarity inversion: inductor phase <= 0 deg -> capacitive (past SRF);
  capacitor phase >= 0 deg -> inductive (past SRF); MLCC past SRF rises again
  looking inductive; triggers 1.35x rigid damping + red-line.
- Ground-loop: in Shunt-Thru, low-frequency resistive floor plateau
  (>= 5 mOhm) -> suggest Braid Breaker (common-mode isolation on ground braid)
  and lower IFBW to 10-100 Hz (trades speed).

## 3. 4-Phase State Machine

Phase 1 Ingress    : finite check, freq>0, fixture>=0, SOL cal-kit C0..C3/L0..L3
                     bounded+finite, |S|<=1 passivity, monotonic freq axis (sweep).
Phase 2 Staging    : 50.0 GB VRAM hard circuit breaker; fixed ASCII staging buffer.
Phase 3 Compute    : Track B pure-Python deterministic microkernel; no retained
                     temporaries on hot path.
Phase 4 Governance : 3-Pass DoD physical wipe (0xAA -> 0x55 -> 0x00);
                     weakref zero-liveness; WORM SHA-256 JSON receipt.

## 4. Four Diagrams + One Table

- diagrams/01_system_topology.mmd
- diagrams/02_sequence.mmd
- diagrams/03_fsm.mmd
- diagrams/04_security.mmd
- docs/TABLE_01_DEFENSE_MATRIX.md

## 5. Dual Track

Track A (outer state machine) : src/engine/runner.py
Track B (microkernel)         : src/kernels/vna_phy_oracle_kernel.py
Reserved HIL adapter          : src/kernels/hil_adapter.py (SIL_MOCK works;
                                HIL_PHYSICAL reserved; no instrument claimed)

## 6. Tests (two gates)

Gate 1 white-box + five hard gates : tests/test_closure.py
Gate 2 1000-round chaos            : tests/run_test_task.py (+ tests/task_spec.yaml)
700 golden + 150 VRAM-meltdown + 150 cal-poison; cumulative ZDR 0.00 MB.

## 7. Honest NOT-claimed (v1.0)

- NOT Rust no_std; hardware <=1.85us NOT verified; measured pure-Python latency
  reported honestly instead. 1.85us target retained, not hard-asserted.
- NOT DO-254 DAL-A TMR triple-modular redundancy.
- NOT ISO 26262 ASIL-D quantitative FMEDA (no SPFM/LFM/PMHF numbers claimed).
- NOT real instrument HIL (HIL_PHYSICAL reserved; SIL_MOCK provided).
- NOT automatic Touchstone .s1p/.s2p file parsing in v1.0 (accepts in-memory
  tensors; file parsing is a documented extension point, not claimed done).
- NOT "original reference video deletable"; nothing is deleted.
- ASIL-D label here means outer guard style, not certification.
