# Technical Whitepaper: PG-MOD-CIRCUIT-ANALYST
Module Identifier: PG-MOD-CIRCUIT-ANALYST
Classification: Sovereign Circuit Simulation & Network Solver (Level 2)
Governance Standard: ASIL-D Ready / LAW-ENG-09 Mirror Sandbox / 2-Pass ZDR Purge

## Section 1: System Topology Architecture
```mermaid
graph TD
    subgraph Phase 1: Ingress & Netlist Boundary
        A[Netlist Input / Tensor Descriptors] --> B{Boundary Guard: Topology & NaN/Inf Check}
    end

    subgraph Phase 2: Memory Staging & Sparse Setup
        B -->|Verified| C[SRAM Zero-Alloc Scratchpad]
        C --> D[MNA Conductance Matrix G & Vector I Build]
    end

    subgraph Phase 3: Fused Kernel Solver Engine
        D --> E[DC Operating Point: Node-Voltage Solver]
        E --> F[Transient ODE Engine: 1st/2nd Order Euler/RK4]
        F --> G[AC Phasor & Frequency Domain Impedance Z]
        G --> H[s-Domain Laplace Operator: sL, 1/sC]
    end

    subgraph Phase 4: Egress & Governance
        H --> I[Egress Stream Handshake: CUDA Event]
        I --> J[2-Pass ZDR Memory Purge: 0xAA -> 0x00]
        J --> K[Deterministic Circuit State Output]
    end
```

## Section 2: Data Flow Sequence
```mermaid
sequenceDiagram
    autonumber
    actor Caller as Host Pipeline
    participant Ingress as Phase 1: Boundary Guard
    participant MNA as Phase 2: MNA Matrix Engine
    participant Kernel as Phase 3: Fused Solver Kernel
    participant Egress as Phase 4: Governance & ZDR

    Caller->>Ingress: Netlist Tensors (Nodes, Branches, Components)
    Ingress->>Ingress: Assert Precision (f64/f32) & Guard Floating Nodes
    Ingress->>MNA: Pass Verified Netlist Data
    MNA->>MNA: Assemble Conductance Matrix G & Injection Vector I
    MNA->>Kernel: Async Stream Dispatch to Solver Kernel
    Kernel->>Kernel: Solve Node Voltages V = G^-1 * I
    Kernel->>Egress: Output Potentials, Branch Currents, Power Factors
    Egress->>Egress: Execute 2-Pass ZDR on Intermediate Scratchpads
    Egress-->>Caller: Deterministic Circuit State Struct Handshake
```

## Section 3: State Transition Diagram
```mermaid
stateDiagram-v2
    [*] --> STATE_IDLE: Module Initialized
    STATE_IDLE --> STATE_VALIDATING: Ingress Netlist Received
    STATE_VALIDATING --> STATE_SOLVING_DC: Boundary Verification Pass
    STATE_VALIDATING --> STATE_FAULT_ABORT: Singular Matrix / Topology Fault

    STATE_SOLVING_DC --> STATE_TRANSIENT_STEP: DC Bias Operating Point Complete
    STATE_TRANSIENT_STEP --> STATE_AC_PHASOR: Transient Steps (RC/RL/RLC)
    STATE_AC_PHASOR --> STATE_LAPLACE_S: Frequency Domain Phasors (ZR, ZL, ZC)
    STATE_LAPLACE_S --> STATE_ZDR_PURGE: Solvers Completed, Initiate Purge
    STATE_FAULT_ABORT --> STATE_ZDR_PURGE: Circuit Breaker Tripped, Purge
    STATE_ZDR_PURGE --> STATE_IDLE: Memory Sanitized to Deterministic Zero Ground
```

## Section 4: Memory Lifecycle & Scratchpad Buffer Layout
```text
[Global Device Memory / Host DRAM]
  |
  |-- 0x0000..0x1FFF : Static Netlist Tensor (Read-Only)
  |
[SRAM Zero-Allocation Scratchpad] (Phase 2 & Phase 3)
  |-- 0x2000..0x2FFF : Conductance Matrix G (Size: N x N, float64)
  |-- 0x3000..0x37FF : Current Vector I & State Variable X (Size: N, float64)
  `-- 0x3800..0x3FFF : Transient History Buffer (Capacitor V, Inductor I)
  |
[Phase 4: 2-Pass ZDR Purge Zone]
  `-- Scratchpad Memory Overwrite:
        Pass 1: memset(0xAA) -> Bit-level stress test
        Pass 2: memset(0x00) -> Deterministic zero ground
```

## Section 5: Core Operator Specification Table
| Operator Name | Mathematical/Physical Model | Governing Equation | Input Dimension / Type | Output Dimension / Type | Boundary / Stability Invariants |
| :--- | :--- | :--- | :--- | :--- | :--- |
| NodeVoltageDC | Ohm Law + KCL Node Method | G * V = I | (B, N, N), (B, N) f64 | (B, N) f64 | Ground node clamped to 0V; cond(G) > 1e15 trips abort |
| TheveninNortonEq | Linear Reduction Equivalent | Vth = Voc, Rth = Voc / Isc | Two-port sub-netlist | (Vth, Rth, Pmax) f64 | Max power match: R_load = R_th (50% efficiency) |
| Transient1stOrder | RC / RL 1st-Order ODE | v(t) = Vinf + (V0 - Vinf) * exp(-t/tau) | tau = RC or L/R | Voltage/Current trajectory f64 | Capacitor voltage & inductor current state continuity |
| Transient2ndOrder | RLC 2nd-Order Characteristic | s^2 + 2*alpha*s + omega_0^2 = 0 | alpha = R/(2L), omega_0 = 1/sqrt(LC) | Damping mode & omega_d | alpha > omega_0 (Over), alpha = omega_0 (Crit), alpha < omega_0 (Under) |
| ACPhasorSolver | Complex Impedance & Phasors | V = I * Z | Z_L = jwL, Z_C = 1/(jwC) | Phasors & Power Triangle | S = P + jQ, PF = cos(theta) |
| LaplaceDomainOp | s-Domain Unified Operator | Z(s) = R + sL + 1/(sC) | Complex frequency s = sigma + jw | Transfer poles (s1, s2) | s = 0 (DC steady state), s = jw (AC frequency response) |
