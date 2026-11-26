# Technical Whitepaper: PG-MOD-NEURAL-FEEDBACK
Module Identifier: PG-MOD-NEURAL-FEEDBACK
Classification: Neural Feedback Synapse & Proprioceptive Reflex Engine (Level 2)
Standards: ISO 26262 ASIL-D Ready / IEEE 802.1AS

## Section 1: System Topology Architecture
```mermaid
graph TD
    subgraph AFFERENT_INGRESS [Phase 1: Afferent Physical Ingress]
        Sensors[Physical Sensors: Resolver Angle / Phase Currents / Torque / IMU] --> AfferentProbe[Afferent Probe: 1000Hz PTP Clocked]
        AfferentProbe --> SpinalReflexGuard{Nociceptive Threshold: Current > 180A OR Torque > 85Nm?}
    end

    SpinalReflexGuard -->|Overload Fault| SpinalTrip[Microsecond Spinal Reflex: Inhibit PWM <= 1.85us]
    SpinalTrip --> ESTOP_Relay[ASIL-D Physical Safe State]

    subgraph PROPRIOCEPTIVE_FEEDBACK [Phase 2: Proprioceptive & Error Staging]
        SpinalReflexGuard -->|Nominal Envelope| StateEstimator[Kalman Proprioceptive State Estimator]
        BrainExpectation[Cognitive Forward Expectation Vector] --> ResidualDiff[Prediction Error Unit e = Actual - Predicted]
        StateEstimator --> ResidualDiff
    end

    subgraph CLOSED_LOOP_COMPUTE [Phase 3: Closed-Loop Dynamic Adjustment Compute]
        ResidualDiff --> DynamicSynapse[Synaptic Weight Adjustment: Loop Gain Tuning]
        DynamicSynapse --> MicroLoRA[Trigger Physics-LoRA On-Device Learning]
        DynamicSynapse --> PID_FOC[Real-Time Composite Feedforward + Feedback FOC Vector]
    end

    subgraph AFFERENT_EGRESS [Phase 4: Bilateral Neural Feedback Governance]
        PID_FOC --> OutputActuator[Precision Torque Closed-Loop Output to Hardware]
        ResidualDiff --> BrainHUD[Report to Cognitive Brains: Confidence & Residual Entropy]
        OutputActuator --> ZDRPurge[2-Pass Physical Purge: 0xAA -> 0x00 / 0.00MB Residual]
        ZDRPurge --> WORMAudit[Sign WORM-NEURAL-FEEDBACK Audit Receipt]
```

## Section 2: Full Lifecycle Sequence
```mermaid
sequenceDiagram
    autonumber
    participant Phys as Physical Actuators (Motor / Joints / Chassis)
    participant Ingress as Afferent Neural Probe (1000Hz PTP)
    participant Muscle as Neural Feedback Solver Kernel (Rust)
    participant Actuator as Inverter Gate Drivers
    participant Vault as WORM Audit Ledger

    Phys->>Ingress: Stream Actual Phase Currents, Torque & Angle (Latency <= 1.85us)
    Ingress->>Muscle: Pass Afferent Telemetry Frame
    alt Severe Overcurrent (> 180A) OR Torque Impact (> 85Nm)
        Muscle->>Actuator: Instant Spinal Nociceptive Reflex Inhibit (<= 1.85us)
        Actuator->>Phys: Cut PWM Gate Signals (ASIL-D E-STOP)
    else Nominal Closed-Loop Feedback
        Muscle->>Muscle: Compute Error e(t) = Actual - Predicted
        Muscle->>Actuator: Inject Reverse Compensation Torque & 1.35x Damping on High Error
    end
    Actuator->>Vault: Execute 2-Pass ZDR Purge and Issue WORM-NEURAL Receipt
```

## Section 3: Numerical & Damping State Machine
```mermaid
stateDiagram-v2
    [*] --> STATE_SENSORY_BOOT: Initialize Afferent Probes & PTP Clock
    STATE_SENSORY_BOOT --> STATE_CLOSED_LOOP: Clock Synchronized (Jitter <= 1.85us)
    
    state STATE_CLOSED_LOOP {
        [*] --> Ingest_Proprioception
        Ingest_Proprioception --> Assess_Error: Evaluate Prediction Residual e(t)
        Assess_Error --> Ingest_Proprioception: Error < 5% (Optimal)
        Assess_Error --> Dynamic_Damping: Error >= 5%, Apply 1.35x Damping
    }

    STATE_CLOSED_LOOP --> STATE_SPINAL_TRIP: Current > 180A OR Torque > 85Nm (Spinal Nociceptive Reflex)
    STATE_SPINAL_TRIP --> ASIL_D_SAFE_STATE: Hardware PWM Inhibit in <= 1.85us
    ASIL_D_SAFE_STATE --> ZDR_SEALED: 2-Pass Memory Purge (0.00MB Residual)
    ZDR_SEALED --> [*]
```

## Section 4: Safety Boundaries & Feedback Hard Fuse
```mermaid
graph LR
    AfferentData[Afferent Telemetry Stream] --> NociceptiveCheck{Current <= 180A AND Torque <= 85Nm?}
    NociceptiveCheck -->|Overload| SpinalReflex[Spinal Reflex Arc: Instant PWM Inhibit <= 1.85us]
    SpinalReflex --> HardBrake[ASIL-D Hardware E-STOP]

    NociceptiveCheck -->|Safe| ErrorCheck{Residual Entropy <= 0.05?}
    ErrorCheck -->|Excessive Error| ApplyDamping[Apply 1.35x Damping & Trigger Physics-LoRA]
    ErrorCheck -->|Optimal| DirectComp[Apply Precision Proprioceptive Compensation]

    ApplyDamping --> ClosedLoopDrive[Drive Hardware Closed-Loop]
    DirectComp --> ClosedLoopDrive

    ClosedLoopDrive --> ShortCheck{Fatal Bus Short?}
    ShortCheck -->|Yes| HardBrake
    HardBrake --> WIPE[2-Pass 0xAA -> 0x00 Physical Purge]
    WIPE --> SignReceipt[Sign WORM-NEURAL-FEEDBACK Receipt: 0.00MB Residual]
```

## Section 5: Defense Matrix Table Reference
See `docs/TABLE_01_DEFENSE_MATRIX.md` for full parameter targets across all four phases.
