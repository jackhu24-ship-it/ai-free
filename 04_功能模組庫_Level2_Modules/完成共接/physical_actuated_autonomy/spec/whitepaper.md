# Technical Whitepaper: PG-MOD-PHYS-ACTUATED-AUTONOMY
Module Identifier: PG-MOD-PHYS-ACTUATED-AUTONOMY
Classification: Embodied Physical Neuro-LoRA & Actuation Engine (Level 2)
Governance Standard: ASIL-D Ready / LAW-ENG-09 Mirror Sandbox / 2-Pass ZDR Purge

## Section 1: System Topology Architecture
```mermaid
graph TD
    subgraph SENSORY_INGRESS [Phase 1: Physical Telemetry Ingress & Degradation Probe]
        HW[Physical Electrical & Mechanical: CAN-FD / FOC / Harness / Thermal] -->|1000Hz PTP <= 1.85us| PTP_Stream[PTP Hardware Clock Buffer]
        PTP_Stream --> WearProbe[Physical Wear & Impedance Degradation Probe]
    end

    WearProbe --> GateCheck{Degradation Residual Delta >= 3-Sigma OR V_drop > 0.5V?}
    GateCheck -->|Nominal| NominalRelay[Direct Feed to Nominal FOC Drive Vector]
    GateCheck -->|Physical Degradation| ActiveSampler[Phase 2: Edge Active Sampler Slice]

    subgraph PHYS_LORA_ENGINE [Phase 3: Edge Physics-LoRA Self-Learning Engine]
        ActiveSampler --> MicroRank[Hardware Low-Rank Matrix Decomposition: r=4, alpha=8, Size <= 2MB]
        MicroRank --> OnlineSGD[Zero-Alloc SRAM Edge Online Backprop On-Device Self-Learning]
        OnlineSGD --> PhysAdapter[(Physics-LoRA Adapter: /adapters/phys_wear_v1.bin)]
    end

    subgraph EDGE_ACTUATOR_HEAL [Phase 4: Edge Autonomous Actuation & Self-Healing Loop]
        PhysAdapter --> EdgeActuator[Microsecond Edge Autonomous Actuator: Dynamic d-q Compensation]
        NominalRelay --> EdgeActuator
        EdgeActuator --> SVPWM_Hardware[Output SVPWM Gate Drive to Cancel Degradation]
        EdgeActuator --> AutoHandoff[Seamless State Handoff to handoff.md SSOT]
        EdgeActuator --> ZDRPurge[2-Pass Physical Memory Purge: 0xAA -> 0x00 / 0.00MB Residual]
    end
```

## Section 2: Full Lifecycle Sequence
```mermaid
sequenceDiagram
    autonumber
    participant HW as Physical Hardware (Windings / Harness / Power MOSFETs)
    participant Probe as Edge Wear Probe
    participant LoRA as Edge Physics-LoRA Engine
    participant Actuator as Microsecond Edge Actuator
    participant WORM as WORM Audit Ledger

    HW->>Probe: Stream Actual Phase Currents, Voltages & Temps (Latency <= 1.85us)
    Probe->>Probe: Compare Against Theoretical Netlist to Compute Delta (dR, dL)
    alt Physical Degradation Detected (Thermal Drift or Bearing Resistance Spike)
        Probe->>LoRA: Trigger Edge Sampling & Execute 10-Step Online Fine-Tuning in SRAM
        LoRA->>LoRA: Synthesize 2MB Physics Antibody (phys_wear_adapter.bin)
        LoRA->>Actuator: Hot-Patch Physics-LoRA Weights
        Actuator->>HW: Autonomously Adjust Feedforward Voltage Compensation (Self-Healing)
    else Nominal Parameters
        Probe->>Actuator: Release Standard Nominal FOC Drive Vector
    end
    Actuator->>WORM: Execute 2-Pass ZDR Purge and Sign WORM-PHYS-HEAL Receipt
```

## Section 3: Numerical & Damping State Machine
```mermaid
stateDiagram-v2
    [*] --> STATE_HARDWARE_READY: Hardware & PTP Clock Locked (Jitter <= 1.85us)
    STATE_HARDWARE_READY --> STATE_MONITORING: Real-Time Physical Telemetry Monitoring

    state STATE_MONITORING {
        [*] --> Ingest_Waveform
        Ingest_Waveform --> Check_Wear: Assess Copper Thermal Drift & Back-EMF Harmonics
        Check_Wear --> Ingest_Waveform: Error < 3-Sigma (Nominal)
        Check_Wear --> Edge_Learning_Trigger: Deviation >= 3-Sigma, Wake Self-Learning
    }

    STATE_MONITORING --> STATE_EDGE_SELF_LEARN: Edge Online Computation of Physics-LoRA Gradients
    state STATE_EDGE_SELF_LEARN {
        [*] --> Forward_Residual
        Forward_Residual --> Low_Rank_Update: Update r=4 Low-Rank Matrix Delta W
        Low_Rank_Update --> Validate_Convergence: Loss < 0.01 Achieved
    }

    STATE_EDGE_SELF_LEARN --> STATE_AUTONOMOUS_ACTUATION: Hot-Patch Physical Adapter
    STATE_AUTONOMOUS_ACTUATION --> STATE_MONITORING: Actuator Feedforward Active, Residual Zeroed (Healed)
    STATE_MONITORING --> STATE_ZDR_PURGE: Session Terminated OR Emergency Trip
    STATE_ZDR_PURGE --> [*]: 2-Pass Overwrite Complete (0.00MB Residual)
```

## Section 4: Safety Boundaries & Self-Healing Hard Fuse
```mermaid
graph LR
    PhysFeedback[Physical Telemetry Stream] --> ResCheck{Physical Residual >= 3-Sigma?}
    ResCheck -->|Nominal| NominalDrive[Execute Nominal Microsecond Drive]
    ResCheck -->|Over-Limit| LoRATrain[Activate Edge Physics-LoRA Online Training]

    LoRATrain --> LossCheck{LoRA Self-Learning Loss < 0.05?}
    LossCheck -->|Converged| HotPatch[Actuator Mounts Antibody, Reconstructs Vector Self-Healing]
    LossCheck -->|Diverged| ApplyDamping[Apply 1.35x Rigid Physical Damping & Derating]
    
    HotPatch --> EstopGuard{Electrical Short OR Mechanical Seizure?}
    ApplyDamping --> EstopGuard
    EstopGuard -->|Nominal| OutputSafe[Drive Hardware Closed-Loop]
    EstopGuard -->|Fatal Fault| E_STOP[ASIL-D Physical Hard E-STOP]
    E_STOP --> WIPE[2-Pass 0xAA -> 0x00 Physical Purge]
    WIPE --> SignReceipt[Sign WORM-HEAL Audit Receipt: 0.00MB Residual]
```

## Section 5: Table Reference
See `docs/TABLE_01_DEFENSE_MATRIX.md` for full parameter targets across all four phases.
