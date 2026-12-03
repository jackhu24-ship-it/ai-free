# ARCHITECTURE DIAGRAMS: PG-MOD-77 ROLE-LEVEL TOOL BINDING & IMMUTABILITY SENTINEL

## Diagram 1: System Architecture Topology Diagram
```mermaid
flowchart TD
    subgraph ORCHESTRATION ["PHANToM Grid Orchestration Engine"]
        DISPATCH["Role Dispatcher & Task State Machine"]
        POLICY["Role Policy Whitelist Config<br/>(role_policy_whitelist.yaml)"]
    end

    subgraph TOOL_LAYER ["Physical Tool Binding Layer"]
        SCHEMA_FILTER["Tool Binding Matrix<br/>(tool_binding_matrix.py)"]
        EXPOSED_SCHEMA["Filtered Active Tool Schema"]
        BLOCKED_TRAP["Schema Hard Block Trap<br/>(Tool Not Found Interceptor)"]
    end

    subgraph AGENT_EXECUTION ["Active Agent Context"]
        AGENT["Running Specialist Agent<br/>(Spec / Impl / Verification)"]
    end

    subgraph GATE_LAYER ["Deterministic Immutability Gate"]
        GATEKEEPER["Deterministic Gatekeeper<br/>(deterministic_gatekeeper.py)"]
        PRE_SNAP["Pre-Stage Baseline Snapshot<br/>(Git Status + SHA-256 Tree)"]
        RAM_DISK["RAM Disk Sentinel<br/>(R:\ or Memory-Mapped Temp)"]
        POST_CHECK{"Post-Stage Diff Audit<br/>(git diff --name-only)"}
        ROLLBACK["Scoped Path Rollback<br/>(git checkout -- <scoped_dir>)"]
        ZDR["3-Pass ZDR Shredder<br/>(0xAA -> 0x55 -> 0x00, 0.00MB)"]
    end

    DISPATCH --> POLICY
    POLICY --> SCHEMA_FILTER
    SCHEMA_FILTER --> EXPOSED_SCHEMA
    SCHEMA_FILTER -.-> BLOCKED_TRAP
    EXPOSED_SCHEMA --> AGENT

    DISPATCH --> GATEKEEPER
    GATEKEEPER --> PRE_SNAP
    GATEKEEPER --> RAM_DISK
    AGENT --> GATEKEEPER
    GATEKEEPER --> POST_CHECK
    POST_CHECK -->|"Unauthorized Mutation"| ROLLBACK
    POST_CHECK -->|"Immutability Intact"| ZDR
```

---

## Diagram 2: Four-Phase State Machine Transition Sequence
```mermaid
sequenceDiagram
    autonumber
    participant D as Dispatcher (Orchestrator)
    participant TBM as Tool Binding Matrix
    participant AG as Assigned Agent
    participant GK as Deterministic Gatekeeper
    participant RAM as RAM Disk Sentinel
    participant GIT as Scoped Git Workspace

    Note over D, GIT: Phase Transition Triggered
    D->>TBM: Bind Role Policy (Phase Whitelist)
    TBM-->>D: Return Whitelisted Schema (Disallowed Excluded)
    D->>GK: Initialize Pre-Stage Baseline
    GK->>GIT: Query git status --porcelain (Scoped Path)
    GK->>RAM: Mount Temporary Sandbox (R:\ or Virtual Memory)
    D->>AG: Launch Agent with Bound Tools & TMP=RAM
    AG->>AG: Execute Analysis / Tests
    AG-->>D: Task Completed Signal
    D->>GK: Trigger Post-Stage Immutability Verification
    GK->>GIT: Audit git diff --name-only (Scoped Path)
    alt Unauthorized File Mutation Detected
        GK->>GIT: Execute git checkout -- <scoped_path>
        GK-->>D: Raise SECURITY_VIOLATION & Block Progression
    else Workspace Clean & Immutable
        GK->>RAM: Execute 3-Pass ZDR DoD Cleansing (0.00MB)
        GK-->>D: GATE_PASSED (Handoff Approved)
    end
```

---

## Diagram 3: Pre/Post Immutability & Rollback State Machine
```mermaid
stateDiagram-v2
    [*] --> PRE_SNAPSHOT: Stage Init
    PRE_SNAPSHOT --> AGENT_EXECUTION: Baseline SHA-256 Recorded
    
    state AGENT_EXECUTION {
        [*] --> TOOL_INTERCEPTION
        TOOL_INTERCEPTION --> ALLOWED_EXEC: Whitelisted Tool
        TOOL_INTERCEPTION --> REJECTED_EXEC: Disallowed Tool (Schema Error)
        ALLOWED_EXEC --> [*]
        REJECTED_EXEC --> [*]
    }
    
    AGENT_EXECUTION --> POST_DIFF_AUDIT: Agent Output Done
    POST_DIFF_AUDIT --> SCOPED_ROLLBACK: Diff Detected in Read-Only Area
    POST_DIFF_AUDIT --> ZDR_CLEANSE: Diff == Empty (100% Immutable)
    
    SCOPED_ROLLBACK --> SECURITY_ALERT: git checkout -- <scoped>
    SECURITY_ALERT --> [*]: Task Halted / Fail-Closed
    
    ZDR_CLEANSE --> HANDOFF_SEAL: 0.00MB Residue Asserted
    HANDOFF_SEAL --> [*]: Advance to Next Phase
```

---

## Diagram 4: Physical Defense & RAM Disk Circuit Breaker Gate
```mermaid
flowchart TD
    START["Trigger Read-Only Verification Gate"] --> SENSE_RAM{"Detect R:\ Drive?"}
    
    SENSE_RAM -->|"R:\ Available"| USE_R["Set TMP=R:\phantom_gate_tmp<br/>Lock RAM Disk Volatile IO"]
    SENSE_RAM -->|"R:\ Absent"| FALLBACK_MEM["Allocate OS Memory-Mapped Temp<br/>prefix='phantom_mem_'"]
    
    USE_R & FALLBACK_MEM --> RUN_TESTS["Execute Test Task via Subprocess<br/>Isolate Temp Env Vars"]
    
    RUN_TESTS --> CAPTURE_DIFF{"Inspect Git & Hash Diffs<br/>Scoped Path Inspection"}
    
    CAPTURE_DIFF -->|"Clean (0 Changes)"| SHRED["3-Pass ZDR Memory Shredding<br/>Pass 1: 0xAA | Pass 2: 0x55 | Pass 3: 0x00"]
    CAPTURE_DIFF -->|"Mutations Found"| FORCE_REVERT["Execute Scoped Rollback<br/>git checkout -- <scoped_path>"]
    
    FORCE_REVERT --> AUDIT_LOG["Log SECURITY_VIOLATION Event<br/>Emit Audit Trajectory & Abort"]
    SHRED --> EMIT_PASS["Emit GATE_PASSED Verification Certificate<br/>Zero Residuals Asserted (0.00 MB)"]
```
