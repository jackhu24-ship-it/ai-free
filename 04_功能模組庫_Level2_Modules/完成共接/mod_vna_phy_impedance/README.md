# PG-MOD-84-VNA-PHY-ORACLE :: mod_vna_phy_impedance

VNA Physical-Layer Impedance, Dual-Topology Routing & Self-Resonance (SRF)
Defense Engine. Level 2 core module, `EDGE_PHYSICS`, SS-TIER verifiable scope.

## Honest scope (read first)

- Pure-Python v1.0. NOT Rust no_std; hardware <=1.85us NOT claimed (1.85us target
  retained; measured latency reported honestly).
- NOT DO-254 DAL-A TMR; NOT ISO 26262 certified; NO quantitative FMEDA numbers.
- `HIL_PHYSICAL` reserved interface only; NO real VNA/NanoVNA connectivity
  claimed in v1.0. `SIL_MOCK` synthetic source is provided and works.
- Accepts in-memory S-parameter tensors; automatic Touchstone `.s1p/.s2p` file
  parsing is a documented extension point, not claimed done in v1.0.
- Inputs must already be measured/unembedded calibrated data; passivity |S|<=1 is
  necessary not sufficient; de-embedding honestly assumes a lossless fixture
  model and documents a residual phase budget.
- Nothing is deleted. "Reference video can be deleted" is NOT acted upon.

## What it does

- Phase 1 Ingress: reject NaN/Inf; freq>0; fixture>=0; SOL Cal Kit C0-C3/L0-L3
  bounded; physical passivity |S11|,|S21|<=1; strictly monotonic sweep axis.
- Phase 2 Staging: 50.0 GB VRAM hard circuit breaker; fixed staging buffer.
- Phase 3 Compute: Port Extension de-embed; one-port Z=Z0(1+S11)/(1-S11);
  dual-topology auto-router to 2-port Shunt-Thru Z=25*S21/(1-S21) when |Z|<1 Ohm;
  SRF polarity-inversion detection; 1.35x rigid damping; ground-loop floor alert;
  effective ESR/ESL/C extraction.
- Phase 4 Governance: 3-Pass DoD 5220.22-M wipe (0xAA->0x55->0x00); weakref
  zero-liveness; WORM SHA-256 receipt to `assets/audit_receipts/`.

## Layout (7 drawers + extras)

- `docs/SPEC_PG-MOD-84-VNA-PHY-ORACLE.md` :: Spec-First whitepaper (4 diagrams + 1 table)
- `docs/TABLE_01_DEFENSE_MATRIX.md` :: defense matrix
- `diagrams/01_system_topology.mmd`, `diagrams/02_sequence.mmd`, `diagrams/03_fsm.mmd`, `diagrams/04_security.mmd`
- `src/engine/runner.py` :: Track A 4-stage state machine + 50GB breaker + 3-Pass ZDR
- `src/kernels/vna_phy_oracle_kernel.py` :: Track B pure-Python complex-impedance + SRF kernel
- `src/kernels/hil_adapter.py` :: SIL_MOCK + reserved HIL_PHYSICAL interface + synthesizers
- `tests/test_closure.py` :: Gate 1 white-box + five rigid hard gates
- `tests/run_test_task.py` :: Gate 2 1000-round chaos (700 + 150 + 150)
- `tests/task_spec.yaml` :: acceptance spec
- `assets/cover_image.png` :: Rule 65 1920x1080 16:9 cover
- `assets/README_ASSETS.md` :: asset ledger
- `assets/audit_receipts/` :: WORM SHA-256 receipts
- `scripts/make_cover.py` :: cover generator
- `pyproject.toml`, `requirements.txt`

## Run

1. `python scripts/make_cover.py`
2. `python -m pytest tests/test_closure.py -q`
3. `python tests/run_test_task.py`

Pure ASCII official docs. No external runtime dependency for the module itself
(Pillow only to (re)generate the cover; pytest only to run Gate 1).

## Native-language routing aliases

See `config/intent_alias_router.yaml` entry `dock_pg_mod_84_vna_phy_oracle`.
Whitepaper keywords (human may say): "VNA measurement", "Smith chart",
"SOL calibration", "fixture compensation", "self-resonance SRF", "Shunt-Thru",
"milli-Ohm impedance", "PDN impedance", "port extension".
