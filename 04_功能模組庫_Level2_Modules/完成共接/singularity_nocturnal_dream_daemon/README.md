# PG-MOD-51-SINGULARITY-DREAM-DAEMON (singularity_nocturnal_dream_daemon)

> **Singularity Stage 2: Nocturnal Low-Load Counterfactual Dream Trainer & Pre-ZDR Skill Distiller**  
> **Classification**: v5.0-SINGULARITY-STAGE2 / Autonomous Counterfactual Self-Play  
> **Architecture**: Spec-First Four-Charts and One-Table Whitepaper / 7-Drawer Layout

---

## 1. Executive Overview

`PG-MOD-51-SINGULARITY-DREAM-DAEMON` is the autonomous background daemon that transforms idle compute time into verified system immunity. When user activity pauses and VRAM drops below 15.0 GB, this daemon activates a sandboxed Red/Blue team counterfactual sparring loop. It replays historical boundary failures, computes optimal 1.35x damping parameters with DO-254 TMR verification, strips all PII, and distills robust antibodies into `distilled_skills.jsonl` prior to 3-Pass DoD ZDR zeroing.

### Core Capabilities
1. **Low-Load Autonomous Gate**: Activates only when VRAM < 15.0 GB and user idle duration >= 300s. Yields immediately on user return or compute spike.
2. **Red/Blue Team Counterfactual Sparring**: Injects severe synthetic perturbations (drift, fatigue, SEU) and verifies 1.35x damping convergence.
3. **Pre-ZDR Zero-PII Skill Distillation**: Strips credentials, client identifiers, and tokens before appending verified antibodies to the skill vault.
4. **ASIL-D 50.0 GB Hard Fuse**: Instantaneous abort if VRAM exceeds 50.0 GB.
5. **3-Pass DoD ZDR Purge**: Overwrites transient sparring buffers (0xAA -> 0x55 -> 0x00) with guaranteed 0.00 MB residual footprint.

---

## 2. Directory Layout (7 Standard Drawers)

```
singularity_nocturnal_dream_daemon/
|-- README.md                                  # Executive guide and routing definitions
|-- docs/
|   |-- SPEC_51_DREAM_DAEMON.md               # Full Four-Charts & One-Table Whitepaper
|   `-- TABLE_01_DEFENSE_MATRIX.md             # Defense Matrix Table 01
|-- diagrams/
|   |-- 01_topology.mmd                        # Topology architecture diagram
|   |-- 02_sequence.mmd                        # Autonomous lifecycle sequence
|   |-- 03_state.mmd                           # State machine & sparring transition
|   `-- 04_boundaries.mmd                      # Safety boundaries and fuse perimeter
|-- config/
|   `-- task_spec.yaml                         # Task specifications and hard limits
|-- src/
|   |-- __init__.py
|   |-- runner.py                              # Track A: NocturnalDreamDaemonRunner
|   |-- engine/
|   |   |-- __init__.py
|   |   `-- runner.py                          # Re-export runner
|   `-- kernels/
|       |-- __init__.py
|       `-- dream_sparring_kernel.py           # Track B: Idle Gate & Red/Blue Sparring
|-- tests/
|   |-- __init__.py
|   |-- test_closure.py                        # Gate 1: White-box atomic closure tests
|   `-- run_test_task.py                       # Gate 2: Black-box 4-task stress suite
`-- assets/
    |-- cover_image.png                        # Rule 65: 1920x1080 16:9 official PNG
    `-- audit_receipts/
        `-- .gitkeep                           # WORM immutable audit trail vault
```
