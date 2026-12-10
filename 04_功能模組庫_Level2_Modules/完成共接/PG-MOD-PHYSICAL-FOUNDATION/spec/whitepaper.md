# Technical Whitepaper: PG-MOD-PHYSICAL-FOUNDATION
Module Identifier: PG-MOD-PHYSICAL-FOUNDATION
Classification: Sovereign Physical & Hardware Ingress Subsystem (Level 2)
Governance Standard: ASIL-D Ready / LAW-ENG-09 Mirror Sandbox / 2-Pass ZDR Purge

## Section 1: System Topology Architecture
```mermaid
graph TD
    subgraph PHYSICAL_INGRESS_LAYER [Physical Ingress & Actuation Sandbox]
        Sensors[External Sensors: IMU 6-DOF / SocketCAN] -->|Phase 1: 1000Hz PTP Stream| RingBuffer[Lock-Free Ring Buffer /dev/shm]
        RingBuffer --> JitterFilter[Clock Jitter & Geometric Kalman Filter]
        
        EEA_Harness[PG-MOD-27 Wire Harness Netlist] --> PCB_HIL[PG-MOD-28 KiCad PCB & HIL Loop]
        PCB_HIL --> Actuators[PG-MOD-29 PMSM Motor & Actuators]
        
        Actuators --> GuardCheck{Physical Hard Limits: Torque > 85Nm OR V_drop > 0.5V?}
        GuardCheck -->|Fault| HardBrake[Trigger ASIL-D Hardware E-STOP]
        GuardCheck -->|Normal| ContractOut[Phase 4: Strong-Typed Physical State Vector Struct]
    end

    ContractOut -->|Zero-Copy UVA / IPC| RustCore[Rust Real-Time Microkernel Muscle]
    HardBrake --> WIPE[2-Pass ZDR Memory Purge: 0.00MB Residual]
```

## Section 2: Full Lifecycle Sequence
```mermaid
sequenceDiagram
    autonumber
    participant Phys as Physical Subsystem (Sensors / Harness / HIL)
    participant Guard as Boundary Guard (1.35x Damping)
    participant Rust as Rust Real-Time Microkernel
    participant Brain as Cognitive Brains (Ollama / Gemini)
    participant WORM as WORM Audit Ledger

    Phys->>Phys: Execute 1000Hz Hardware Sampling (PTP 802.1AS <= 50us)
    Phys->>Guard: Pass Kinematics, Voltage Drop & Current Telemetry
    alt Physical Metric Violation (V_drop > 0.5V OR Jitter > 50us)
        Guard->>Guard: Engage 1.35x Rigid Physical Damping Window
    else Physical Metrics Nominal
        Guard->>Rust: Zero-Copy Write to /dev/shm Shared Buffer
        Rust->>Brain: Forward Strong-Typed Physical Contract Struct
    end
    Phys->>WORM: Sign 0.00MB Residual Guarantee & Audit Receipt
```

## Section 3: Numerical & Damping State Machine
```mermaid
stateDiagram-v2
    [*] --> HARDWARE_BOOT: Initialize SocketCAN / IMU / Netlist
    HARDWARE_BOOT --> STREAM_LOCKED: Clock Drift <= 50us, PTP Locked
    
    state STREAM_LOCKED {
        [*] --> Ingest_Signal
        Ingest_Signal --> Check_Safety: Monitor Temperature, V_drop & Torque
        Check_Safety --> Ingest_Signal: Nominal (V_drop <= 0.5V, Torque <= 85Nm)
        Check_Safety --> Damping_Trip: Physical Limit Exceeded, 1.35x Damping
    }

    STREAM_LOCKED --> EMERGENCY_HALT: Bus-Off Fault OR Electrical Short
    EMERGENCY_HALT --> ZDR_SEALED: 2-Pass Memory Purge & ASIL-D Power Cut
    ZDR_SEALED --> [*]
```

## Section 4: Safety Boundary & Hard Fuse Flow
```mermaid
graph LR
    PhysData[Physical Telemetry Stream] --> HWLimit{Jitter <= 50us AND Temp <= 85C?}
    HWLimit -->|Normal| Relay[Direct Feed to Rust Real-Time Bus]
    HWLimit -->|Over-Limit| ApplyDamping[Apply 1.35x Physical Damping]
    ApplyDamping --> HWLimit

    Relay --> AbortCheck{Fatal Short-Circuit OR Loss-of-Signal?}
    AbortCheck -->|Yes| HardTrip[ASIL-D Hardware E-STOP]
    HardTrip --> WIPE[2-Pass 0xAA -> 0x00 Physical Purge]
    WIPE --> Audit[Sign WORM-PHYSICAL Audit Receipt]
```

## Section 5: Defense Matrix Table Reference
See `docs/TABLE_01_DEFENSE_MATRIX.md` for full parameter allocations across Phase 1~4.
