# SPECIFICATION :: PG-MOD-41-RLVR-REASONER
> **Module Identifier**: `PG-MOD-41-RLVR-REASONER`  
> **Module Title**: GRPO Sandbox Self-Play & Causal Reasoning Reinforcement Engine  
> **Classification**: Level 2 Common Module (Sovereign Autonomous Reasoning Core)  
> **Compliance Standard**: Rule 146 (LEX-ASCII-SOVEREIGN-ONLY) & Rule 157 (Three-Act Stamping 2.0)  
> **Security Certification**: ASIL-D ISO 26262 & 2-Pass ZDR (0.00 MB Residual Target)  

---

## 1. Executive Summary & Algorithmic Foundations

The `PG-MOD-41-RLVR-REASONER` sovereign module introduces an autonomous self-play causal reasoning engine utilizing Reinforcement Learning with Verifiable Rewards (RLVR) and Group Relative Policy Optimization (GRPO), inspired by DeepSeek-R1 and TinyZero architectures.

Instead of relying on human-annotated reasoning trajectories, the system orchestrates a dual-brain self-play loop:
- **Left Brain**: Automatically formulates challenging geometric constraints, algorithmic puzzles, and code synthesis challenges from internal invariant specifications.
- **Right Brain**: Explores multiple parallel Chain-of-Thought (CoT) rollout paths.
- **Verifiable Reward Sandbox**: Formally evaluates candidate rollouts (+1.0 for exact pass, -1.0 for hallucination/failure).
- **GRPO Engine**: Normalizes relative advantages across candidate groups and performs policy updates without a separate critic model, applying a 1.35x exploration damping factor.

### Core Architectural Invariants
1. **Zero Human Label Dependency**: Reasoning policy evolves solely from deterministic sandbox verifiable feedback.
2. **Deterministic Latency**: Verification check per rollout executed at `<= 1.85 us`.
3. **50GB VRAM ASIL-D Guard**: Enforces instantaneous E-STOP when GPU VRAM allocation breaches `50.0 GB`.
4. **1.35x Exploration Entropy Damping**: Enforces rigid KL clipping factor `>= 1.35x` on policy divergence.
5. **2-Pass ZDR Memory Purge**: Deterministic memory sanitization (`0xAA -> 0x00`) ensuring exactly `0.00 MB` residual memory.

---

## 2. Four Architectural Diagrams

### 2.1 System Topology Architecture
```mermaid
graph TD
    subgraph Ingress ["Phase 1: Task Formulation & Left-Brain Generator"]
        SeedSpecs["System Rules & Code Contracts"] --> LeftBrain["Left-Brain Task & Problem Proposer"]
        LeftBrain --> SandboxTarget["Deterministic Verification Ground Truth"]
    end

    subgraph SelfPlayCore ["Phase 2 & 3: GRPO Rollout & Verification"]
        LeftBrain --> RightBrain["Right-Brain Chain-of-Thought (CoT) Explorer"]
        RightBrain --> CandidateRollouts["Group of K Trajectories (GRPO)"]
        CandidateRollouts --> SandboxVerifier["Hard Sandbox Verifier (Unit Tests / Compilers)"]
        SandboxVerifier --> RewardEngine["Verifiable Reward (+1.0 / -1.0)"]
        RewardEngine --> GRPOCalculator["Group Relative Advantage Normalizer"]
        GRPOCalculator --> PolicyUpdate["Policy Weight Evolution with 1.35x Entropy Damping"]
    end

    subgraph Governance ["Phase 4: ASIL-D & ZDR Purge"]
        PolicyUpdate --> VRAMMeltdown["50GB VRAM Hard Meltdown Governor"]
        VRAMMeltdown --> ZDR["2-Pass ZDR (0xAA -> 0x00) 0.00MB Purge"]
        ZDR --> WORM["WORM Cryptographic Ledger"]
    end
```

### 2.2 End-to-End Lifecycle Sequence
```mermaid
sequenceDiagram
    autonumber
    participant Agent as Autonomous Agent
    participant Left as Left-Brain Problem Generator
    participant Right as Right-Brain CoT Explorer
    participant Sandbox as Verifiable Reward Sandbox
    participant GRPO as GRPO Advantage Engine
    participant Gov as Governance & ZDR

    Agent->>Left: Trigger Self-Play Exploration Cycle
    Left->>Right: Pose Challenging Constraint / Geometry Problem
    loop Group Sampling (K Candidates)
        Right->>Right: Generate Reasoning Step Rollout
        Right->>Sandbox: Execute Candidate Solution
        Sandbox-->>GRPO: Return Verifiable Outcome (+1.0 Pass / -1.0 Fail)
    end
    GRPO->>GRPO: Compute Group Relative Advantage Norm
    GRPO->>Agent: Evolve Policy with 1.35x Exploration Damping
    Agent->>Gov: Send Self-Play Execution Telemetry
    Gov->>Gov: Execute 2-Pass ZDR (0xAA -> 0x00) Memory Reset (0.00 MB)
    Gov-->>Agent: Issue WORM Audit Receipt
```

### 2.3 Finite State Machine (FSM)
```mermaid
stateDiagram-v2
    [*] --> STATE_STANDBY : Engine Calibrated
    
    STATE_STANDBY --> STATE_PROBLEM_GEN : Problem Seed Ingested
    
    STATE_PROBLEM_GEN --> STATE_COT_ROLLOUT : Task Synthesized by Left Brain
    STATE_PROBLEM_GEN --> STATE_ESTOP_MELTDOWN : Out of Memory / Resource Breach
    
    STATE_COT_ROLLOUT --> STATE_SANDBOX_VERIFY : K Candidate Reasoning Paths Generated
    
    STATE_SANDBOX_VERIFY --> STATE_REWARD_ATTRIBUTION : Unit Checks Executed (+1.0 / -1.0)
    
    STATE_REWARD_ATTRIBUTION --> STATE_GRPO_UPDATE : Relative Advantage Normalized
    STATE_REWARD_ATTRIBUTION --> STATE_DAMPED_RESET : All Trajectories Failed
    
    STATE_DAMPED_RESET --> STATE_GOVERNANCE_ZDR : 1.35x Exploration Damping Applied
    STATE_GRPO_UPDATE --> STATE_GOVERNANCE_ZDR : Weights Shifted (<= 1.85us SLA)
    
    STATE_ESTOP_MELTDOWN --> STATE_GOVERNANCE_ZDR : ASIL-D Meltdown Tripped
    
    STATE_GOVERNANCE_ZDR --> STATE_STANDBY : 2-Pass ZDR Complete (0.00MB) & WORM Sealed
```

### 2.4 Safety Boundaries & Hardware Defense Castle
```mermaid
graph LR
    subgraph SelfPlayDefense ["Autonomous Reasoning & Verifiable Defense"]
        R1["Zero Human Data Dependency: 100% Sandbox Verifiable Rewards"]
        R2["Binary Outcome Assertion: Strict +1.0 (Pass) vs -1.0 (Hallucination)"]
        R3["1.35x Exploration Entropy Damping on Policy Updates"]
    end

    subgraph HardwareDefense ["ASIL-D & Safety Enclosure"]
        R4["Verification Latency SLA <= 1.85 us (SRAM Memory Loop)"]
        R5["50GB VRAM Hard Meltdown ASIL-D Governor"]
        R6["Sandboxed AST Sandbox: 0 Host Code Injection Risk"]
    end

    subgraph GovernanceAudit ["Audit & Zero-Residual Defense"]
        R7["2-Pass ZDR Memory Scramble: 0xAA -> 0x00 (0.00 MB Residual)"]
        R8["Cryptographic WORM Receipt (SHA-256 Ledger Lock)"]
    end

    SelfPlayDefense --> HardwareDefense --> GovernanceAudit
```

---

## 3. Defense Matrix Reference

Refer to the complete specifications detailed in `docs/TABLE_01_DEFENSE_MATRIX.md`.

---

## 4. Source Code Pointers & Dual-Track Contracts

All file references are verified physically on disk:
- State Machine Runner: `src/runner.py`
- GRPO Self-Play Kernel: `src/kernels/grpo_self_play_kernel.py`
- RLVR Reasoning Engine: `src/engine/rlvr_reasoning_engine.py`
- Unit Closure Test Suite: `tests/test_closure.py`
- Visual Cover Asset: `assets/cover_image.png`
- Audit Storage: `assets/audit_receipts/`

---

## 5. Five Hard Gates Verification Specifications

1. `[TEST 1] Nominal Latency Gate`: Validates verifiable evaluation latency against `<= 1.85 us`.
2. `[TEST 2] 50GB VRAM Hard Meltdown Gate`: Asserts hard E-STOP triggers if memory allocation breaches `50.0 GB`.
3. `[TEST 3] 1.35x Exploration Damping Gate`: Validates KL divergence scaling factor is `>= 1.35x`.
4. `[TEST 4] 2-Pass ZDR Purge Gate`: Confirms memory zeroing (`0xAA -> 0x00`) yields exactly `0.00 MB` residual memory.
5. `[TEST 5] Deliverable & Typography Audit`: Validates `assets/cover_image.png` presence, pure ASCII docs, and zero dangling code pointers.
