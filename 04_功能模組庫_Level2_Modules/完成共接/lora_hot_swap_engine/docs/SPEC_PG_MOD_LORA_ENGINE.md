# SPEC - PG-MOD-LORA-ENGINE
> **Module ID**: `PG-MOD-LORA-ENGINE`  
> **Module Name**: Sovereign LoRA Hot-Swap & Zero-Copy IPC Shared Memory Engine  
> **Drawer Path**: `04_Level2_Modules/lora_hot_swap_engine/`  
> **Standard**: ASIL-D / Pydantic v2 / POSIX /dev/shm IPC <= 50us / 50GB VRAM E-STOP / 2-Pass ZDR (0.00MB)  

---

## 1. System Topology (Diagram 1)
Source: `diagrams/01_system_topology.mmd`

```mermaid
graph TD
    CloudBrain([Cloud Sovereign: Gemini x NotebookLM]) -->|Compile LoRA Weights| LoRA_Vault[(LoRA Vault: models/adapters/)]

    subgraph PG_MOD_LORA_ENGINE [PG-MOD-LORA-ENGINE Local Sovereign Sandbox]
        LoRA_Vault -->|Dynamic Hot-Swap Adapter 20~50MB| OllamaEngine[Ollama Base Engine: Base LLM/Vision]
        
        ArbiterCore[LocalBrainArbiter VRAM and Watchdog Arbiter] -->|KV Cache Dynamic Ballooning| OllamaEngine
        ArbiterCore -->|ASIL-D Meltdown and Microsecond Priority| RustKernel[Rust Real-Time Microkernel]

        OllamaEngine -->|Inference Output Token Stream| PydanticBridge[PG-MOD-26 Structured Contract Bridge]
        PydanticBridge -->|Binary Serialization| IPC_SHM[(/dev/shm Zero-Copy Ring Buffer)]
        IPC_SHM -->|Microsecond Direct Pointer Mapping <= 50us| RustKernel

        RustKernel -->|Anomaly / Edge Case Packaging| HandoffVault[Pawn Register: handoff.md]
    end

    HandoffVault -->|Auto Incremental Sync to SSOT| CloudBrain
    RustKernel -->|Task Terminate Trigger 2-Pass Wipe| ZDR_Purge[0.00MB Residue ZDR Purge]
```

---

## 2. Full Lifecycle Sequence (Diagram 2)
Source: `diagrams/02_lifecycle_sequence.mmd`

```mermaid
sequenceDiagram
    autonumber
    participant Arbiter as Local Arbiter and Watchdog Core
    participant LoRAMgr as LoRA Dynamic Orchestrator
    participant Ollama as Ollama Inference Engine
    participant Bridge as Pydantic Contract Bridge
    participant SHM as POSIX Shared Memory (/dev/shm)
    participant Rust as Rust Real-Time Tensor Kernel
    participant WORM as WORM Audit Signer

    Arbiter->>LoRAMgr: Issue Task Context (e.g., Automotive Wire Spec)
    LoRAMgr->>Ollama: Mount Dedicated Low-Rank Matrix (automotive_contract_lora.bin)
    Ollama->>Bridge: Stream Structured Token Stream
    Bridge->>Bridge: Execute Pydantic v2 Strong-Typed Schema Validation
    Bridge->>SHM: Direct Zero-Copy Write into SHM Pointer (Ring Buffer)
    SHM->>Rust: Microsecond Binary Read (Raw Pointer Deref <= 50us)
    Rust->>Rust: Execute High-Speed SIMD Tensor Operations (64-byte Aligned)
    alt Detect Anomaly or New Edge Case
        Rust->>LoRAMgr: Tag Edge Case Features
        LoRAMgr->>WORM: Push to handoff.md Register, Sign Receipt
    end
    Rust->>SHM: Task Complete, Execute 2-Pass (0xAA -> 0x00) Memory Zeroing
    WORM-->>Arbiter: Issue 0.00MB Residue Guarantee
```

---

## 3. Dynamic State Transition (Diagram 3)
Source: `diagrams/03_state_transition.mmd`

```mermaid
stateDiagram-v2
    [*] --> LORA_STANDBY : System Standby, Base Model Resting
    
    LORA_STANDBY --> ADAPTER_MOUNTING : Task Signal Received (Task Ingress)
    
    state ADAPTER_MOUNTING {
        [*] --> Check_VRAM_Budget
        Check_VRAM_Budget --> Select_Adapter : Available VRAM >= 1.5GB
        Select_Adapter --> Load_Low_Rank_Matrix : Inject r=16, alpha=32 Matrix
    }

    ADAPTER_MOUNTING --> ZERO_COPY_INFERENCE : Adapter Mounted, Establish /dev/shm Mapping
    
    state ZERO_COPY_INFERENCE {
        [*] --> Stream_Tokens
        Stream_Tokens --> Schema_Gate : Structural Integrity Check
        Schema_Gate --> Stream_Tokens : 100% Format Match
        Schema_Gate --> Damping_Trip : Format Drift, Trigger 1.35x Rigid Damping
    }

    ZERO_COPY_INFERENCE --> HARD_STRESS_EVICTION : Rust Triggers P0 High-Stress Signal
    HARD_STRESS_EVICTION --> KV_CACHE_SHRINK : Dynamically Shrink KV Cache to 512 Tokens
    KV_CACHE_SHRINK --> ZERO_DATA_RETENTION : Task Done or Session Termination
    ZERO_DATA_RETENTION --> LORA_STANDBY : Execute 2-Pass Wipe, 0.00MB Residue Receipt
```

---

## 4. Safety Boundaries & Meltdown (Diagram 4)
Source: `diagrams/04_safety_boundaries.mmd`

```mermaid
graph LR
    TaskRequest[Task Request: Mount LoRA / Inference] --> VRAMGuard{Local Available VRAM >= 1.5GB?}
    VRAMGuard -->|Pass| IPCGuard{/dev/shm Buffer 64-byte Aligned?}
    VRAMGuard -->|Insufficient| Ballooning[Trigger KV-Cache Ballooning, Free 70% VRAM]
    Ballooning --> IPCGuard
    
    IPCGuard -->|Pass| RunEngine[Execute Zero-Copy Memory Inference]
    IPCGuard -->|Unaligned| Realign[Auto Reallocate Aligned Buffer]
    Realign --> RunEngine
    
    RunEngine --> OutputCheck{Contract Validation 100% Schema Compliant?}
    OutputCheck -->|Pass| DispatchToRust[Direct Stream into Rust Microkernel]
    OutputCheck -->|Anomaly / Drift| CircuitBreaker[Trigger ASIL-D E-STOP Meltdown]
    CircuitBreaker --> WIPE[2-Pass ZDR Physical Overwrite (0.00MB Residue)]
    DispatchToRust --> SignReceipt[Sign WORM Encrypted Audit Receipt]
```

---

## 5. Defense Matrix (Table 1)
See `docs/TABLE_01_DEFENSE_MATRIX.md`.

---

## 6. Verification Assertions
1. Pydantic v2 Contract Validation: 100% schema alignment on `SpecializedControlPayload`.
2. Zero-Copy IPC Shared Memory: Direct pointer mapping latency <= 50.0 microseconds.
3. 2-Pass ZDR Physical Purge: 0xAA -> 0x00 pattern wipe with exactly 0.00 MB residual.
4. Dynamic VRAM Headroom: KV-Cache context eviction frees 70% VRAM under high-load burst.
