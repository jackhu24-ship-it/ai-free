# PG-MOD-49-STATELESS-ANTI-OVERLOAD (stateless_anti_overload_guard)

> **Stateless Anti-Overload & Hysteresis Rebirth Guard**  
> **Classification**: ASIL-D / DO-254 DAL-A Triple Modular Redundancy (TMR)  
> **Architecture**: Spec-First Four-Charts and One-Table Whitepaper / 7-Drawer Layout

---

## 1. Executive Overview

`PG-MOD-49-STATELESS-ANTI-OVERLOAD` is the definitive sovereign defense shield designed to prevent cognitive saturation, sub-threshold chronic fatigue (46.0 - 49.9 GB VRAM), recursive retry loops, and multi-domain context pollution across multi-agent swarms.

### Key Capabilities
1. **0-Token Silent Macro Routing**: Routinely delegates 90% of deterministic validation to local Rust microkernels, consuming 0 cloud tokens.
2. **Single-Track Context Register Freeze**: Isolates out-of-scope domain state and enforces strict on-demand mounting (<= 2 modules per inference turn).
3. **DO-254 DAL-A TMR Majority Voter**: Hardens fatigue scoring against Single Event Upsets (SEU).
4. **Hysteresis Fatigue Accumulator & 1.35x Rigid Damping**: Dampens explosive load fluctuations and triggers ephemeral context rebirth when retry loops >= 3 or fatigue score >= 1.10.
5. **ASIL-D 50.0 GB Hard Meltdown Breaker**: Instantaneous emergency trip at 50.0 GB VRAM.
6. **Pre-ZDR Zero-PII Distillation & 3-Pass DoD Purge**: Overwrites RAM (0xAA -> 0x55 -> 0x00) with guaranteed 0.00 MB residual footprint and WORM SHA-256 receipt generation.

---

## 2. Directory Layout (7 Standard Drawers)

```
stateless_anti_overload_guard/
|-- README.md                                  # Executive guide and routing definitions
|-- docs/
|   |-- SPEC_49_ANTI_OVERLOAD_GUARD.md         # Full Four-Charts & One-Table Whitepaper
|   `-- TABLE_01_DEFENSE_MATRIX.md             # Defense Matrix Table 01
|-- diagrams/
|   |-- 01_system_topology.mmd                 # Topology and routing architecture
|   |-- 02_lifecycle_sequence.mmd              # Closed-loop lifecycle sequence
|   |-- 03_state_damping.mmd                   # State damping and rebirth transition
|   `-- 04_safety_boundaries.mmd               # Safety perimeter & 50GB meltdown
|-- config/
|   `-- task_spec.yaml                         # Task specifications and hard limits
|-- src/
|   |-- __init__.py
|   |-- runner.py                              # Track A: 4-Phase state machine
|   |-- engine/
|   |   |-- __init__.py
|   |   |-- context_register_freezer.py        # Track B1: Register freezer & silent router
|   |   `-- runner.py                          # Re-export runner
|   `-- kernels/
|       |-- __init__.py
|       `-- hysteresis_overload_kernel.py      # Track B2: TMR voter & fatigue accumulator
|-- tests/
|   |-- __init__.py
|   |-- test_closure.py                        # Gate 1: White-box atomic closure tests
|   `-- run_test_task.py                       # Gate 2: Black-box 50-round stress suite
`-- assets/
    |-- cover_image.png                        # Rule 65: 1920x1080 16:9 official PNG
    `-- audit_receipts/
        `-- .gitkeep                           # WORM immutable audit trail vault
```

---

## 3. Quick Start

### Running Gate 1 White-Box Unit Tests
```bash
python -m unittest discover -s tests -p "test_*.py"
```

### Running Gate 2 Black-Box Stress Suite
```bash
python tests/run_test_task.py
```
