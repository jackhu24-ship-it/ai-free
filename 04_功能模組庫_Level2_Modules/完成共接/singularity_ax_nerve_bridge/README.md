# PG-MOD-50-SINGULARITY-AX-BRIDGE (singularity_ax_nerve_bridge)

> **Singularity Stage 1: Anti-Overload + 0-Token UIA + Atomic DAG Rollback**  
> **Classification**: v5.0-SINGULARITY-STAGE1 / ASIL-D Safe-State  
> **Architecture**: Spec-First Four-Charts and One-Table Whitepaper / 7-Drawer Layout

---

## 1. Executive Overview

`PG-MOD-50-SINGULARITY-AX-BRIDGE` serves as the nerve bridge connecting `PG-MOD-49-STATELESS-ANTI-OVERLOAD` with the native Windows UI Automation (UIA) core. It enables background application automation without stealing the physical mouse or keyboard, while guaranteeing atomic reverse rollback upon step failure and 3-Pass ZDR memory clearance.

### Core Capabilities
1. **0-Token UIA Macro Replay**: Caches UI accessibility tree node signatures to execute repetitive actions with 0 token consumption.
2. **Background Automation (No Mouse Steal)**: Dispatches programmatic events directly to control elements via accessibility APIs.
3. **Multi-App Atomic DAG Rollback**: Tracks execution in an undo stack; if a downstream Tree Diff fails, the stack rolls back executed actions in reverse order.
4. **PII Masking & Destructive Action Fuse**: Redacts sensitive keywords and halts destructive operations unless explicitly pre-approved.
5. **ASIL-D 50.0 GB Hard Fuse**: Emergency shutdown triggered if VRAM exceeds 50.0 GB.
6. **3-Pass DoD ZDR Purge**: Overwrites transient step buffers (0xAA -> 0x55 -> 0x00) with guaranteed 0.00 MB residual footprint.

---

## 2. Directory Layout (7 Standard Drawers)

```
singularity_ax_nerve_bridge/
|-- README.md                                  # Executive guide and routing definitions
|-- docs/
|   |-- SPEC_50_AX_NERVE_BRIDGE.md            # Full Four-Charts & One-Table Whitepaper
|   `-- TABLE_01_DEFENSE_MATRIX.md             # Defense Matrix Table 01
|-- diagrams/
|   |-- 01_topology.mmd                        # Topology architecture diagram
|   |-- 02_sequence.mmd                        # Closed-loop execution sequence
|   |-- 03_state.mmd                           # State transition and rollback flow
|   `-- 04_boundaries.mmd                      # Safety boundaries and fuse perimeter
|-- config/
|   `-- task_spec.yaml                         # Task specifications and hard limits
|-- src/
|   |-- __init__.py
|   |-- runner.py                              # Track A: SingularityAXBridgeRunner
|   |-- engine/
|   |   |-- __init__.py
|   |   `-- runner.py                          # Re-export runner
|   `-- kernels/
|       |-- __init__.py
|       `-- ax_nerve_kernel.py                 # Track B: AX Signature Matcher & Kernel
|-- tests/
|   |-- __init__.py
|   |-- test_closure.py                        # Gate 1: White-box atomic closure tests
|   `-- run_test_task.py                       # Gate 2: Black-box 4-task stress suite
`-- assets/
    |-- cover_image.png                        # Rule 65: 1920x1080 16:9 official PNG
    `-- audit_receipts/
        `-- .gitkeep                           # WORM immutable audit trail vault
```
