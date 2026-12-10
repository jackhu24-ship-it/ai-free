# PHANToM GRID :: Global Macro Integration Whitepaper (SPEC-MACRO-3LOOP)

## 0. Standard File Structure Tree (Option A)
```text
global_macro_integration/
├── README.md
├── docs/
│   ├── SPEC_GLOBAL_MACRO_INTEGRATION.md
│   ├── TABLE_01_DEFENSE_MATRIX.md
│   └── table1_resource_defense_matrix.csv
├── diagrams/
│   ├── 01_system_topology.mmd
│   ├── 02_lifecycle_sequence.mmd
│   ├── 03_state_transition.mmd
│   └── 04_safety_boundaries.mmd
├── src/
│   ├── runner.py
│   ├── pipeline_integration/
│   │   └── pipeline_loop.py
│   ├── actuation_reflex/
│   │   └── reflex_loop.py
│   └── synaptic_lora/
│       └── lora_closure.py
├── tests/
│   ├── task_spec.yaml
│   ├── test_closure.py
│   └── run_test_task.py
└── assets/
    └── audit_receipts/
        └── .gitkeep
```

## 1. System Topology (Diagram 1)
```mermaid
flowchart LR
    subgraph Loop1["Loop 1: Pipeline Integration (Compute Stream)"]
        A1["Main Inference Stream"] -->|"torch.cuda.Event (Critic 33%)"| A2["Non-Default Anchor Stream"]
        A2 -->|"Zero-Copy FFI Guard"| A3["4D Spatiotemporal Residual (e)"]
    end
    subgraph Loop2["Loop 2: Actuation & Safety Reflex (Bus & Hardware)"]
        A3 -->|"CAN-FD 64B / SOME-IP"| B1["pg-twin Digital Twin"]
        A3 -->|"e > 0.25 or VRAM > 50GB"| B2["Hardware IRQ (Bypass Loop)"]
        B2 -->|"1.35x Damping & -6.5m/s2"| B3["pg-pilot Escape Cone Actuator"]
    end
    subgraph Loop3["Loop 3: Synaptic LoRA Closure (Neural Weights)"]
        B3 -->|"High-Quality Trajectory Logs"| C1["JSONL Dataset Distiller"]
        C1 -->|"Zero-Init LoRA (W0 + B*A)"| C2["Core Brain Causal Intuition"]
    end
```

## 2. Lifecycle Sequence (Diagram 2)
```mermaid
sequenceDiagram
    participant Main as Main Compute Stream
    participant Stream2 as Non-Default CUDA Stream
    participant Gateway as Actuation Reflex Gateway
    participant Pilot as pg-pilot / pg-twin
    participant LoRA as Synaptic LoRA Engine

    Main->>Stream2: record_event() at Critic 33% Window
    Stream2->>Stream2: Zero-Copy FFI Guard & 4D Anchor Check
    Stream2-->>Gateway: Emit Residual e & Curvature Metrics
    alt e > 0.25 or VRAM > 50.0GB
        Gateway->>Pilot: Trigger Hardware IRQ (Bypass High-Level Loop)
        Pilot->>Pilot: Engage Escape Cone (-6.5m/s2 & 1.35x Damping)
    else Nominal (e <= 0.08)
        Gateway->>Pilot: Pack 64B CAN-FD / SOME-IP Nominal Frame
    end
    Gateway->>LoRA: Append Verified Trajectory to JSONL
    LoRA->>LoRA: Solidify Synaptic LoRA Weights & 2-Pass ZDR (0xAA->0x00)
```

## 3. State Machine Transitions (Diagram 3)
```mermaid
stateDiagram-v2
    [*] --> PHASE1_INGRESS
    PHASE1_INGRESS --> PHASE2_STAGING: Zero-Copy Pointer & Schema Verified
    PHASE2_STAGING --> PHASE3_COMPUTE: VRAM <= 50.0GB & Critic Window Armed
    PHASE2_STAGING --> HARD_ESTOP_ZDR: VRAM > 50.0GB (ASIL-D Meltdown)
    PHASE3_COMPUTE --> ESCAPE_CONE_IRQ: Residual e > 0.25 (Bypass Loop)
    PHASE3_COMPUTE --> PHASE4_GOVERNANCE: Nominal / 1.35x Damped Hold
    ESCAPE_CONE_IRQ --> PHASE4_GOVERNANCE: Hardware Reflex & LoRA Distilled
    HARD_ESTOP_ZDR --> [*]: 2-Pass ZDR (0xAA -> 0x00 = 0.00MB)
    PHASE4_GOVERNANCE --> [*]: WORM SHA-256 Receipt Sealed
```

## 4. Safety & Isolation Boundaries (Diagram 4)
```mermaid
flowchart TD
    In["4D Tensor & Pose Input"] --> G1{"Zero-Copy Contiguous?"}
    G1 -- No --> R1["Reject: Memory Copy Violation"]
    G1 -- Yes --> G2{"VRAM <= 50.0 GB?"}
    G2 -- No --> R2["ASIL-D Hard E-STOP & 2-Pass ZDR"]
    G2 -- Yes --> G3{"Residual e > 0.25?"}
    G3 -- Yes --> R3["Hardware IRQ -> pg-pilot Escape Cone"]
    G3 -- No --> R4["Nominal / 1.35x Damped Tracking -> Synaptic LoRA"]
```

## 5. Resource & Defense Matrix (Table 1)

# Table 1: Global Macro Integration Resource & Defense Matrix

| Subsystem | Metric Bound | Nominal Target | Hard Limit Trip | Defense Action | ZDR Policy |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Loop 1: Pipeline Stream** | Critic Window Latency | `<= 0.50 ms` | `> 15.0 ms` | Non-Default Stream Event Sync & Zero-Copy FFI | `2-Pass 0xAA->0x00 (0.00MB)` |
| **Loop 2: Actuation Reflex** | Geodesic Residual `e` | `<= 0.08 rad` | `> 0.25 rad` | Bypass High-Level Loop + IRQ + Escape Cone (`-6.5m/s2`) | `2-Pass 0xAA->0x00 (0.00MB)` |
| **Loop 2: VRAM Sentinel** | Allocated VRAM | `<= 24.0 GB` | `> 50.0 GB` | Immediate ASIL-D E-STOP & Buffer Wipe | `2-Pass 0xAA->0x00 (0.00MB)` |
| **Loop 3: Synaptic LoRA** | Prompt Compression | `>= 80.0 %` | Loss Divergence | Zero-Init LoRA Weight Solidification | `2-Pass 0xAA->0x00 (0.00MB)` |
