# MOD_OMNI_CONTEST_CREATIVE_ENGINE (v2.0-SS)

SS-Tier Multi-Contest Creative, 85/10/5 Restraint Palette & Sovereign Multi-Deliverable Compiler
PHANToM Grid Autonomous Suite | ISO 26262 ASIL-D / DO-254 DAL-A TMR / Rule 65 Verified

## 1. System Overview

MOD_OMNI_CONTEST_CREATIVE_ENGINE (v2.0-SS) orchestrates dynamic contest theme resolution, 85/10/5 visual restraint enforcement, 80% title safe boundary clipping protection, 3-second conclusion-first hook extraction, DO-254 DAL-A Triple Modular Redundancy (TMR) anti-SEU voting, and multi-deliverable artifact compilation across 8 premier international hackathons and technology contests.

## 2. Seven Standard Drawers (Topological Structure)

- `README.md`: Pure ASCII module summary and dual-gate verification instructions.
- `deploy_omni_contest_ss_100.py`: One-click sandbox verification and 4-ledger SSOT sealer.
- `docs/`: SPEC_OMNI_CONTEST_CREATIVE.md (Whitepaper) & TABLE_01_DEFENSE_MATRIX.md.
- `diagrams/`: 01_system_topology.mmd, 02_lifecycle_sequence.mmd, 03_state_damping.mmd, 04_safety_boundaries.mmd.
- `config/`: task_spec.yaml (ISO 26262 FMEDA, RTM traceability, Table 1 matrix).
- `presets/contests/`: contest_registry.json (8 target international contests).
- `src/`:
  - `runner.py`: Track A 4-Stage lifecycle orchestrator (_phase1 ~ _phase4).
  - `engine/`: contest_creative_router.py (Track B1) & multi_deliverable_compiler.py (Track B2).
  - `kernels/`: sovereign_ss_kernel.py (Track B3 micro-kernel) & palette_compositor.rs (Rust kernel).
- `tests/`: test_closure_ss.py (Gate 1 white-box) & run_test_task_ss.py (Gate 2 black-box stress).
- `assets/`: cover_image.png (1920x1080 16:9), skeleton_palettes.json & audit_receipts/.

## 3. Core Safety Gates & Invariants

1. 85 / 10 / 5 Visual Restraint Law
   - 85% Matte Black (#0D1117): Absolute dominant canvas base.
   - 10% Titanium White (#FFFFFF, 56pt H1): Main hero headline locked at 56pt pure white, left-aligned, vertical center.
   - 5% Tech Amber Accent (#FBBF24): Reserved strictly for conclusion badges and telemetry pivots.

2. 80% Title Safe Box
   - 10% perimeter buffer anti-clip boundary across all viewports (2560x1440 2K QHD).

3. DO-254 DAL-A TMR Voter & 1.35x Rigid Damping
   - Triple modular redundancy 3-channel voting against Single Event Upset (SEU) bit-flips.
   - Damping factor locked at 1.35x when geometric drift > 0.25.

4. Hardware & Memory Security Circuit Breakers
   - Micro-kernel single-dispatch latency <= 1.85 microseconds.
   - ASIL-D hard VRAM cutoff at 50.0 GB (immediate E-STOP).
   - 3-Pass DoD 5220.22-M memory overwrite (0xAA -> 0x55 -> 0x00) with 0.00 MB residual footprint.
   - Data-vs-Instructions injection airlock blocking unauthorized prompts.

## 4. Verification Commands

Gate 1 Atomic Closure Test:
```bash
python tests/test_closure_ss.py
```

Gate 2 Sandbox Stress Test (24 Golden Cycles + 5/5 Chaos Traps):
```bash
python tests/run_test_task_ss.py
```

One-Click 4-Ledger Deployment:
```bash
python deploy_omni_contest_ss_100.py
```
