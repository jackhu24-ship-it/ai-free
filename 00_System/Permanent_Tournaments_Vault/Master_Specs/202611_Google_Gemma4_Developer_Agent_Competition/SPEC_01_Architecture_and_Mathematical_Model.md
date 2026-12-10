# 🏛️ SPEC_01 :: System Architecture Specification & Mathematical Model Whitepaper
> **Project Title**：PHANToM GRID :: Google - The Gemma 4 Developer Agent Competition  
> **Document Version**：`v1.0.0-SOVEREIGN` (Four Diagrams and One Table Dual-Track Tri-Standard Edition)  
> **Commanding Division**：Xiao-Liu (Agent 32) ✕ Xiao-Kai (Agent 04) ✕ Xiao-Ke (Agent 24)  
> **Executive Ratification**：🎖️ Supreme Sovereign Architect Jack Hu (Ba-Wan) ✕ 👩‍💼 Commander & Chief of StaffXiaomi

---

## 📐 I. Architecture Topology (System Topology)

```mermaid
graph TD
    A["Kaggle Official Runtime (Offline Kernel)"] --> B["PHANToM Grid Orchestration Engine"]
    B --> C["Track A: Outer Shell FSM (runner.py)"]
    B --> D["Track B: Core Algorithm (core.py)"]
    D --> E["50GB VRAM Hardware Circuit Breaker"]
    D --> F["ZDR 0.00MB Physical Memory Zeroing"]
    C --> G["Official Deliverable (submission.json containing task_id and patch mapped per task.)"]
```

---

## ⏱️ II. Sequence Flow (Sequence Flow)

```mermaid
sequenceDiagram
    autonumber
    participant K as Kaggle Runtime
    participant R as Runner (Track A)
    participant C as Core Engine (Track B)
    participant M as Memory Guard (50GB)
    participant Z as ZDR Purge

    K->>R: Load evaluation dataset (/kaggle/input/gemma-4-developer-agent-competition/tasks.jsonl (contains issue descriptions, repo commit hashes, and base worktrees across fastapi, rich, requests, httpx).)
    R->>M: Pre-flight VRAM ceiling check (< 50GB)
    R->>C: Dispatch inference task ticket
    C->>C: Execute neural reasoning and feature calculation
    C->>R: Return prediction results
    R->>K: Write standard submission deliverable (submission.json containing task_id and patch mapped per task.)
    R->>Z: Trigger ZDR 0xAA -> 0x00 physical purge
    Z-->>K: Confirm residual memory is 0.00 MB
```

---

## 🔄 III. State Machine Transitions (State Machine)

```mermaid
stateDiagram-v2
    [*] --> STANDBY: Core Initialization Complete
    STANDBY --> INGEST: Ingest Evaluation Data
    INGEST --> REASONING: Feature Extraction & Causal Reasoning
    REASONING --> FUSE_CHECK: Dynamic VRAM Monitoring
    FUSE_CHECK --> REASONING: Memory Nominal (< 50GB)
    FUSE_CHECK --> CIRCUIT_BREAKER: Memory Exceeded (>= 50GB)
    REASONING --> WRITE_SUBMISSION: Synthesize Submission Package
    WRITE_SUBMISSION --> ZDR_PURGE: 2-Pass Physical Memory Purge (0.00MB)
    ZDR_PURGE --> [*]: Mission Completed & Verified
```

---

## 🛡️ IV. Security Boundary & Defense Enclosure (Security Boundary)

```mermaid
flowchart LR
    subgraph HostEnv ["Kaggle Offline Isolated Sandbox"]
        Dataset["/kaggle/input/gemma-4-developer-agent-competition/tasks.jsonl (contains issue descriptions, repo commit hashes, and base worktrees across fastapi, rich, requests, httpx)."]
        SubmissionFile["submission.json containing task_id and patch mapped per task."]
    end
    subgraph PhantomShield ["PHANToM Grid Core Security Layer"]
        ASILD["ASIL-D Zero Brain-Split FSM"]
        VRAMGuard["50GB Hard Circuit Breaker"]
        ZDRDestructor["ZDR 2-Pass Memory Purger"]
    end
    Dataset --> ASILD
    ASILD --> VRAMGuard
    VRAMGuard --> ZDRDestructor
    ZDRDestructor --> SubmissionFile
```

---

## 📊 V. Table 1: Resource Defense & Performance Metrics Matrix (Resource Defense Matrix)

| metric_id | metric_name | target_limit | defense_level | action_on_breach |
| :---: | :--- | :---: | :---: | :--- |
| **M-01** | GPU Peak VRAM | <= 50.0 GB | Hard Circuit Breaker | Purge cache and terminate subprocess |
| **M-02** | Task Residual Memory | 0.00 MB (ZDR) | Physical Zeroing | 0xAA -> 0x00 overwrite double purge |
| **M-03** | Inference Time Limit | < 8.0 hr (Ceiling9hr) | Timeout Protection | 1.0 hr emergency packaging margin |
| **M-04** | Submission File Compliance | 100% FormatCompliant | Official Gate | Strict field validation or abort |
| **M-05** | Cost & Team Eligibility | $0.00 / SOLO Solo | Constitutional Invariant | Strictly zero cost and solo participation |
