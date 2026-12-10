# PG-MOD-PHYSICAL-FOUNDATION: Sovereign Physical & Hardware Ingress Subsystem

## 1. Architectural Motivation: The 3 Fatal Pitfalls
Without an independent Physical Layer isolated from upper AI cognitive models,
autonomous systems inevitably face three fatal structural breakdowns:
1. Time-Scale Mismatch:
   - AI Reasoning Layer (Ollama / Gemini): Operates at 10ms ~ 200ms.
   - Physical Hardware Layer: PTP 802.1AS, CAN-FD, IMU sampling, and FOC motor control
     must operate at <= 50us down to <= 1.85us. Mixing them causes frame drops to trigger
     catastrophic physical loss of control.
2. Signal & Thermal Damping:
   - Physical rules such as voltage drop (<= 0.5V), routing clearances, high-frequency reflections,
     and minimum bend radius must be rigidly verified by physical operators, never left to LLM hallucination.
3. Safety Isolation & ASIL-D Hard E-STOP:
   - Real-world electrical shorts, resistance overload, or torque spikes (> 85Nm) require
     deterministic offline power cut-off and 2-Pass ZDR memory wiping without waiting for upper cognitive prompts.

## 2. Directory Structure
```
PG-MOD-PHYSICAL-FOUNDATION/
|-- README.md
|-- config/
|   `-- physical_foundation_config.yaml
|-- spec/
|   `-- whitepaper.md
|-- docs/
|   `-- TABLE_01_DEFENSE_MATRIX.md
|-- diagrams/
|   |-- 01_system_topology.mmd
|   |-- 02_lifecycle_sequence.mmd
|   |-- 03_state_transition.mmd
|   `-- 04_safety_fuse.mmd
|-- assets/
|   `-- cover_image.png
|-- src/
|   |-- __init__.py
|   |-- contracts/
|   |   |-- __init__.py
|   |   `-- physical_state_vector.py
|   |-- engine/
|   |   |-- __init__.py
|   |   |-- ptp_jitter_guard.py
|   |   |-- harness_routing_guard.py
|   |   |-- hil_foc_actuator_guard.py
|   |   `-- physical_governance_zdr.py
|   `-- pipeline/
|       |-- __init__.py
|       `-- physical_foundation_runner.py
`-- tests/
    |-- __init__.py
    |-- run_all_tests.py
    `-- closure/
        |-- __init__.py
        `-- test_physical_foundation_closure.py
```

## 3. Four Execution Phases
- Phase 1 (Ingress): Sensor PTP Stream (1000Hz sampling, jitter <= 50us, 1.35x temporal damping).
- Phase 2 (Staging): Harness & 3D Routing (Voltage drop <= 0.5V, 1.35x conductor compensation).
- Phase 3 (Compute): KiCad HIL & FOC Motor Control (Torque <= 85Nm, Bus-Off breaker, torque damping).
- Phase 4 (Governance): Deterministic 2-Pass ZDR Purge (0xAA -> 0x00, 0.00MB residual, WORM receipt).
