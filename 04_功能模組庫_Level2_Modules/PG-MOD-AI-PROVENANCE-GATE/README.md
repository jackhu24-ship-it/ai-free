# PG-MOD-AI-PROVENANCE-GATE

## Module Topology & Directory Index

- `README.md`: Module overview, topology tree, quick enable guide.
- `config.yaml`: VRAM limit (50GB), 1.35x damping coefficient, dual-track weight configuration.
- `docs/SPEC_AI_PROVENANCE.md`: Spec whitepaper (includes full four-diagrams-one-table and tensor signatures).
- `diagrams/01_topology.mmd`: Dual-track feature fusion system topology diagram.
- `diagrams/02_sequence.mmd`: Four-stage lifecycle and black-box stress-test timing diagram.
- `diagrams/03_state_damping.mmd`: Short-text confidence decay and 1.35x rigid damping state diagram.
- `diagrams/04_security_boundary.mmd`: 50GB VRAM hard break and 2-Pass ZDR destruction boundary diagram.
- `src/kernels/burstiness_triton.py`: Lower-level omission-free Triton kernel (perplexity and burstiness tensor fusion operator).
- `src/engine/runner.py`: Outer shell four-stage deterministic state machine (_phase1 ~ _phase4).
- `src/engine/pipeline_integration.py`: Pipeline dual-track event mounting interface (for upstream text/document stream interception).
- `src/engine/zdr_audit.py`: 2-Pass ZDR (0xAA -> 0x00) memory physical overwrite and audit receipt execution.
- `tests/test_closure.py`: Four-gate closure unit test (<=1.85us latency, VRAM break, damping, ZDR).
- `tests/task_spec.yaml`: Black-box acceptance task specification (Scenario A golden path / B chaos stress test).
- `tests/run_test_task.py`: Black-box task executor.
- `assets/cover_image.png`: 16:9 module architecture main visual cover placeholder.
- `assets/audit_receipts/`: ZDR destruction and stress-test audit receipt landing drawer.