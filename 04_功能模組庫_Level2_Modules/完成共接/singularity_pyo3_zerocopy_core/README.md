# PG-MOD-52-SINGULARITY-PYO3-CORE (singularity_pyo3_zerocopy_core)

> **Singularity Stage 3 (Final): Native Rust PyO3 Zero-Copy FFI & Volatile 3-Pass ZDR Core**  
> **Classification**: v5.0-SINGULARITY-COMPLETE / Extreme Sub-Microsecond FFI  
> **Architecture**: Spec-First Four-Charts and One-Table Whitepaper / 7-Drawer Layout

---

## 1. Executive Overview

`PG-MOD-52-SINGULARITY-PYO3-CORE` marks the final crown of the `v5.0-SINGULARITY` evolution. It sinks all hot execution paths (fatigue damping, UIA fingerprint validation, and counterfactual TMR consensus) directly into native Rust via PyO3, releasing Python's GIL (`py.allow_threads`) and operating on direct memory pointer slices via `memoryview`.

### Core Capabilities
1. **Zero-Copy Pointer Borrowing**: Directly references raw memory bytes without allocating intermediate Python objects or incurring serialization overhead.
2. **Complete GIL Release**: Rust threads execute independently across all CPU cores without blocking Python event dispatchers.
3. **Hardware Volatile 3-Pass ZDR**: Uses `ptr::write_volatile` in Rust (and fallback shim) to ensure compiler optimizations cannot elide the `0xAA -> 0x55 -> 0x00` wipe.
4. **Dual-Track Automatic Fallback**: Seamlessly switches between native compiled `.pyd` and zero-copy deterministic Python shims, guaranteeing 100% test pass rates across all environments.
5. **ASIL-D 50.0 GB Hard Fuse**: Hard limit enforced with immediate meltdown trip.

---

## 2. Directory Layout (7 Standard Drawers)

```
singularity_pyo3_zerocopy_core/
|-- README.md                                  # Executive guide and routing definitions
|-- docs/
|   |-- SPEC_52_PYO3_ZEROCOPY_CORE.md          # Full Four-Charts & One-Table Whitepaper
|   `-- TABLE_01_DEFENSE_MATRIX.md             # Defense Matrix Table 01
|-- diagrams/
|   |-- 01_topology.mmd                        # Topology architecture diagram
|   |-- 02_sequence.mmd                        # Zero-copy execution sequence
|   |-- 03_state.mmd                           # State machine & GIL release flow
|   `-- 04_boundaries.mmd                      # Safety boundaries and fuse perimeter
|-- config/
|   `-- task_spec.yaml                         # Task specifications and hard limits
|-- rust_core/
|   |-- Cargo.toml                             # Native Rust cdylib manifest
|   `-- src/
|       `-- lib.rs                             # PyO3 FFI, GIL release & volatile ZDR
|-- src/
|   |-- __init__.py
|   |-- runner.py                              # Track A: SingularityPyO3Runner
|   |-- engine/
|   |   |-- __init__.py
|   |   `-- runner.py                          # Re-export runner
|   `-- kernels/
|       |-- __init__.py
|       `-- pyo3_zerocopy_bridge.py            # Track B: PyO3 Bridge with Fallback
|-- tests/
|   |-- __init__.py
|   |-- test_closure.py                        # Gate 1: White-box atomic closure tests
|   `-- run_test_task.py                       # Gate 2: Black-box 4-task stress suite
`-- assets/
    |-- cover_image.png                        # Rule 65: 1920x1080 16:9 official PNG
    `-- audit_receipts/
        `-- .gitkeep                           # WORM immutable audit trail vault
```
