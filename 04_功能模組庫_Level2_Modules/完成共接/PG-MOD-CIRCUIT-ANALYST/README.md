# PG-MOD-CIRCUIT-ANALYST: Sovereign Circuit Simulation & Network Solver

## 1. Overview
PG-MOD-CIRCUIT-ANALYST is a high-assurance Level 2 circuit simulation and network
solver module engineered under the PHANToM Grid ASIL-D and LAW-ENG-09 architectural
framework. It encapsulates four distinct execution phases:
- Phase 1: Netlist Ingress & Tensor Boundary Guard (Topology & NaN/Inf verification)
- Phase 2: Zero-Allocation Scratchpad & Sparse Conductance Matrix Staging
- Phase 3: Fused Solver Kernel Engine (DC MNA, Thevenin/Norton, 1st/2nd Order ODEs, AC Phasor, Laplace)
- Phase 4: Governance & Deterministic 2-Pass ZDR Memory Purge (0xAA -> 0x00)

## 2. Directory Structure
```
PG-MOD-CIRCUIT-ANALYST/
|-- README.md
|-- config/
|   `-- circuit_analyst_config.yaml
|-- spec/
|   `-- whitepaper.md
|-- diagrams/
|   |-- 01_system_topology.mmd
|   |-- 02_data_flow.mmd
|   |-- 03_state_transition.mmd
|   `-- 04_memory_lifecycle.txt
|-- assets/
|   `-- cover_image.png
|-- src/
|   |-- __init__.py
|   |-- engine/
|   |   |-- __init__.py
|   |   |-- boundary_guard.py
|   |   |-- memory_scratchpad.py
|   |   |-- fused_solvers.py
|   |   `-- governance_zdr.py
|   `-- pipeline/
|       |-- __init__.py
|       `-- circuit_runner.py
`-- tests/
    |-- __init__.py
    `-- closure/
        |-- __init__.py
        `-- test_circuit_analyst_closure.py
```

## 3. Core Technical Invariants
1. Maximum Operating Node Bound: Configurable, defaults to 128 nodes.
2. Numerical Conditioning: Condition number check (cond > 1e15 triggers floating node abort).
3. 2-Pass ZDR: Overwrites all intermediate scratchpad tensors with 0xAA (stress) then 0x00 (ground).
4. Pure ASCII Compliance: Strictly zero non-ASCII characters in source code and documentation.
