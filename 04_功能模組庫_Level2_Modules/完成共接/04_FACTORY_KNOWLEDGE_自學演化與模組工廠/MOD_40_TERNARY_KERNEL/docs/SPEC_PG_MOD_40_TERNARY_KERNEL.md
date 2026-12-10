# SPECIFICATION :: PG-MOD-40-TERNARY-KERNEL
> **Module Identifier**: `PG-MOD-40-TERNARY-KERNEL`  
> **Module Title**: BitNet b1.58 Ternary Weights & Addition-Only SRAM Micro-Kernel  
> **Classification**: Level 2 Common Module (Sovereign Extreme Low-Bit Compute Core)  
> **Compliance Standard**: Rule 146 (LEX-ASCII-SOVEREIGN-ONLY) & Rule 157 (Three-Act Stamping 2.0)  
> **Security Certification**: ASIL-D ISO 26262 & 2-Pass ZDR (0.00 MB Residual Target)  

---

## 1. Executive Summary & Physics Foundations

The `PG-MOD-40-TERNARY-KERNEL` sovereign module introduces a 1.58-bit ternary quantization and addition-only compute kernel inspired by the BitNet b1.58 architecture.

In conventional deep learning execution stacks, floating-point matrix multiplications (FP16/FP32 GEMM) consume significant GPU power, require dedicated tensor cores, and suffer from thermal throttling and memory bottlenecks. `PG-MOD-40-TERNARY-KERNEL` quantizes neural model weights strictly into the ternary domain `{-1, 0, +1}`. Consequently, matrix multiplications are replaced entirely by pure integer additions and subtractions.

### Core Architectural Invariants
1. **Deterministic Micro-Latency**: Accumulation step execution maintained at `<= 0.85 us` within SRAM L1 cache.
2. **Zero Floating-Point Multipliers**: Core accumulation invokes 0 floating-point multiplication instructions.
3. **50GB VRAM ASIL-D Guard**: Enforces instantaneous E-STOP when GPU VRAM allocation breaches `50.0 GB`.
4. **1.35x Quantization Damping**: Dynamic scaling dampens overflow excursions by a factor of `>= 1.35x`.
5. **2-Pass ZDR Memory Purge**: Deterministic memory sanitization (`0xAA -> 0x00`) ensuring exactly `0.00 MB` residual memory.

---

## 2. Four Architectural Diagrams

### 2.1 System Topology Architecture
```mermaid
graph TD
    subgraph Ingress ["Phase 1: Activation & Weight Quantization"]
        InputAct["8-bit Activation Vector x"] --> Quantizer["Dynamic ABSMAX Quantizer"]
        TernaryWeights["Ternary Weights W in {-1, 0, +1}"] --> Packer["Bit-Packed Ternary Matrix"]
    end

    subgraph TernaryCore ["Phase 2 & 3: Addition-Only Accumulator"]
        Quantizer --> Accumulator["Pure Integer Accumulator (Zero FP Multipliers)"]
        Packer --> Accumulator
        Accumulator --> Clamping["Activation Rescaling & 1.35x Damping Guard"]
        Clamping --> OutBuffer["SRAM L1 Cache Output (Latency <= 0.85us)"]
    end

    subgraph Governance ["Phase 4: Hardware ASIL-D & ZDR Purge"]
        OutBuffer --> VRAMWatchdog["50GB VRAM Hard Meltdown Governor"]
        VRAMWatchdog --> ZDRPurge["2-Pass ZDR (0xAA -> 0x00) 0.00MB Purge"]
        ZDRPurge --> WORM["WORM Cryptographic Seal"]
    end
```

### 2.2 End-to-End Lifecycle Sequence
```mermaid
sequenceDiagram
    autonumber
    participant Client as Application / MCU Core
    participant Ingress as Ingress & Quantizer
    participant Kernel as Ternary Addition Kernel
    participant Guard as Dynamic Range Guard
    participant Gov as Governance & ZDR

    Client->>Ingress: Provide Activations X & Layer Metadata
    Ingress->>Kernel: Stream INT8 Activations & Packed Ternary Weights {-1, 0, +1}
    loop Row-Wise Integer Addition
        Kernel->>Kernel: Add when W=+1, Subtract when W=-1, Skip when W=0
    end
    Kernel->>Guard: Submit Raw Integer Accumulations
    alt Overflow or Extreme Drift
        Guard-->>Kernel: Apply 1.35x Quantization Damping
    else Clean Range
        Guard-->>Kernel: Approve Output Vector
    end
    Kernel->>Client: Return Result (Latency <= 0.85us SLA)
    Kernel->>Gov: Send Execution Telemetry
    Gov->>Gov: Execute 2-Pass ZDR (0xAA -> 0x00) Memory Reset (0.00 MB)
    Gov-->>Client: Issue WORM Audit Receipt
```

### 2.3 Finite State Machine (FSM)
```mermaid
stateDiagram-v2
    [*] --> STATE_STANDBY : System Initialized
    
    STATE_STANDBY --> STATE_QUANTIZE_INGRESS : Activations Ingested
    
    STATE_QUANTIZE_INGRESS --> STATE_INTEGER_ACCUMULATE : AbsMax Scaled
    STATE_QUANTIZE_INGRESS --> STATE_ESTOP_MELTDOWN : VRAM / Memory Out of Bounds
    
    STATE_INTEGER_ACCUMULATE --> STATE_RANGE_EVAL : Rows Processed
    
    STATE_RANGE_EVAL --> STATE_RESIDUAL_EMIT : Accumulation Within Bound
    STATE_RANGE_EVAL --> STATE_DAMPED_CLAMP : Overflow / Drift Detected
    
    STATE_DAMPED_CLAMP --> STATE_GOVERNANCE_ZDR : 1.35x Damping Scaled
    STATE_RESIDUAL_EMIT --> STATE_GOVERNANCE_ZDR : Tensor Dispatched (<= 0.85us)
    
    STATE_ESTOP_MELTDOWN --> STATE_GOVERNANCE_ZDR : ASIL-D Meltdown Tripped
    
    STATE_GOVERNANCE_ZDR --> STATE_STANDBY : 2-Pass ZDR Complete (0.00MB) & WORM Sealed
```

### 2.4 Safety Boundaries & Hardware Defense Castle
```mermaid
graph LR
    subgraph QuantizationDefense ["Ternary Precision & Numerical Defense"]
        S1["Ternary Weights {-1, 0, +1}: 1.58-Bit Precision Invariant"]
        S2["Zero Floating-Point Multipliers: Addition / Subtraction Only"]
        S3["Dynamic AbsMax Clamping with 1.35x Quantization Damping"]
    end

    subgraph HardwareDefense ["ASIL-D & Memory Safety Castle"]
        S4["Latency SLA <= 0.85 us (SRAM Cache Target)"]
        S5["50GB VRAM ASIL-D E-STOP Hard Meltdown Governor"]
        S6["Memory Footprint Reduction > 85% vs FP16"]
    end

    subgraph GovernanceAudit ["Audit & Zero-Residual Defense"]
        S7["2-Pass ZDR Memory Scramble: 0xAA -> 0x00 (0.00 MB Residual)"]
        S8["Cryptographic WORM Receipt (SHA-256 Ledger Lock)"]
    end

    QuantizationDefense --> HardwareDefense --> GovernanceAudit
```

---

## 3. Defense Matrix Reference

Refer to the complete specifications detailed in `docs/TABLE_01_DEFENSE_MATRIX.md`.

---

## 4. Source Code Pointers & Dual-Track Contracts

All file references are verified physically on disk:
- State Machine Runner: `src/runner.py`
- Ternary Addition Kernel: `src/kernels/ternary_gemm_addition_kernel.py`
- Ternary Inference Engine: `src/engine/ternary_inference_engine.py`
- Unit Closure Test Suite: `tests/test_closure.py`
- Visual Cover Asset: `assets/cover_image.png`
- Audit Storage: `assets/audit_receipts/`

---

## 5. Five Hard Gates Verification Specifications

1. `[TEST 1] Nominal Latency Gate`: Validates integer addition latency against `<= 0.85 us`.
2. `[TEST 2] 50GB VRAM Hard Meltdown Gate`: Asserts hard E-STOP triggers if memory allocation breaches `50.0 GB`.
3. `[TEST 3] 1.35x Quantization Damping Gate`: Verifies damping scaling factor is `>= 1.35x` on saturation.
4. `[TEST 4] 2-Pass ZDR Purge Gate`: Confirms memory zeroing (`0xAA -> 0x00`) yields exactly `0.00 MB` residual memory.
5. `[TEST 5] Deliverable & Typography Audit`: Validates `assets/cover_image.png` presence, pure ASCII docs, and zero dangling code pointers.
