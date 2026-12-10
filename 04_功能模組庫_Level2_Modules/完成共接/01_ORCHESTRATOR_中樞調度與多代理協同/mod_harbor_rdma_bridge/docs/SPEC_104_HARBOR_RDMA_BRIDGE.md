# SPEC :: PG-MOD-104-HARBOR-RDMA-BRIDGE :: Thunderbolt 5 RDMA Heterogeneous Compute Bridge

> Module Identification: PG-MOD-104-HARBOR-RDMA-BRIDGE (mod_harbor_rdma_bridge)
> Tier: SS-TIER | Compliance: Sec 3.4.38 Spec-First | Sec 3.4.24 Pure ASCII | LAW-ENG-09 Sandbox Isolation

---

## 1. Executive Architectural Mandate

Apple Harbor demonstrated that a cluster of Apple silicon machines can act as one
inference host when MLX is paired with RDMA over Thunderbolt 5. This module turns
that demonstration into a deterministic, audit-ready operator inside PHANToM Grid.
It does not vend a model. It vendors the contract that makes distributed inference
safe to hand to an autonomous agent: which peers are trusted, how the model is
split, how the collective is ordered, when the pressure valve engages, and how the
transient tensor is destroyed afterwards.

The data plane is modeled as an 80 Gbps symmetric Thunderbolt 5 fabric with 120
Gbps bandwidth boost headroom and a 4096 byte RDMA MTU. Those constants are
declared once in `src/kernels/rdma_fabric_kernel.py` and are never hard-coded in
the planner or the runner, so a future Thunderbolt 6 profile only edits one file.

### 1.1 Why the fuse is per node, not per cluster

A cluster-wide 50 GB budget is meaningless when four machines each own a 512 GB
unified memory pool. The fuse must therefore be evaluated on the node that would
actually allocate the shard. `src/engine/shard_planner.py` computes capacity
weighted shares and raises `VRAMCircuitBreakerError` the moment any single node
crosses 50.0 GB. Heterogeneous capacity is handled by proportional slicing, not by
blind equal division, so a 512 GB Ultra and a 64 GB Max do not receive the same
tensor slice.

### 1.2 Why damping is bound to congestion pressure

The original workflow attached the 1.35x damping factor to the 33 percent and 66
percent step checkpoints alone. An RDMA fabric can saturate between checkpoints,
so the valve is now also driven by measured pressure: any congestion ratio at or
above 0.85 engages the same 1.35x factor. The effective pressure reported to the
caller is the measured pressure divided by the factor, which keeps the observable
state monotone and prevents a feedback loop from over-damping.

### 1.3 Collective correctness

`src/engine/collective_engine.py` implements the classical ring all-reduce, not a
decorative loop: reduce-scatter over ranks minus one steps, then all-gather over
the same count. Every addition is rounded back to IEEE-754 binary32, and all ranks
must agree bit for bit before the result is released. A divergence raises instead
of silently returning rank zero's view.

### 1.4 Destruction before disclosure

Before the WORM receipt is issued, the ring slab is overwritten three times with
0xAA, then 0x55, then 0x00, and every byte is verified after each pass. The
receipt records a SHA-256 digest of the task identifier and the pass sequence, so
the audit line proves intent even after the payload is gone. Residual is reported
as exactly 0.00 MB, measured by scanning the buffer, not by assertion.

---

## 2. Chart 1: System Topology and RDMA Flow (graph TD)

```mermaid
graph TD
    A["Sovereign Caller / Inference Client"] --> B["Phase 1 Ingress Guard<br/>rank 1..8 / dtype whitelist / NaN-Inf veto"]
    B --> C["Fabric Topology Planner<br/>TB5 peer election / RING-TREE"]
    C --> D["Shard Planner<br/>tensor x pipeline partition / per-node fuse"]
    D --> E["Thunderbolt 5 RDMA Data Plane<br/>80 Gbps symmetric / MTU 4096 B"]
    E --> F["Ring All-Reduce Engine<br/>reduce-scatter + all-gather / fp32"]
    F --> G["1.35x Congestion Damping<br/>33 pct and 66 pct critic checkpoints"]
    G --> H["MLX Dispatch Bridge<br/>METAL_MLX or REFERENCE_CPU"]
    H --> I["Phase 4 Governance<br/>3-Pass ZDR 0xAA to 0x55 to 0x00"]
    I --> J["WORM Receipt Vault<br/>SHA-256 audit line"]
```

## 3. Chart 2: End-to-End Lifecycle Sequence (sequenceDiagram)

```mermaid
sequenceDiagram
    participant C as Client
    participant H as Head Rank
    participant W as Worker Ranks
    participant F as TB5 RDMA Fabric
    participant G as Governance
    C->>H: submit shard request
    H->>H: Phase 1 frame guard within 1.85 us
    H->>W: fabric probe and rank election
    W-->>H: TB5 peers and unified memory map
    H->>H: Phase 2 shard plan and 50 GB fuse
    H->>F: reduce-scatter chunk wave 1 to n-1
    F->>W: partial reductions
    H->>F: all-gather chunk wave 1 to n-1
    F-->>W: fully reduced vector
    H->>H: apply 1.35x damping on pressure storm
    H->>G: hand over transient ring slab
    G->>G: 3-Pass ZDR wipe to 0.00 MB
    G-->>C: WORM receipt and output digest
```

## 4. Chart 3: Damping and Fault State Machine (stateDiagram-v2)

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> FABRIC_PROBE: request accepted
    FABRIC_PROBE --> SHARD_PLANNED: RDMA peers verified
    FABRIC_PROBE --> FAULT_LOCKED: no RDMA peer or bad frame
    SHARD_PLANNED --> RDMA_EXCHANGE: per-node VRAM below 50 GB
    SHARD_PLANNED --> FAULT_LOCKED: VRAM fuse tripped
    RDMA_EXCHANGE --> NOMINAL_1_00X: pressure below 0.85
    RDMA_EXCHANGE --> DAMPED_1_35X: checkpoint or pressure storm
    NOMINAL_1_00X --> ZDR_PURGE
    DAMPED_1_35X --> ZDR_PURGE
    FAULT_LOCKED --> ZDR_PURGE
    ZDR_PURGE --> COMPLETED
    COMPLETED --> [*]
```

## 5. Chart 4: Security Boundaries and VRAM Fuse (graph LR)

```mermaid
graph LR
    U["Untrusted Peer Frame"] --> G1["Ingress Whitelist<br/>rank / dtype / tag ban"]
    G1 --> G2["Per-Node VRAM Fuse<br/>50.0 GB hard limit"]
    G2 --> G3["Rigid Damping<br/>1.35x pressure valve"]
    G3 --> G4["Sandbox Boundary<br/>LAW-ENG-09 isolation"]
    G4 --> G5["3-Pass ZDR Vault<br/>0xAA to 0x55 to 0x00"]
    G5 --> G6["WORM Ledger<br/>SHA-256 immutable"]
    G1 -.-> X["Fault Lock plus purge"]
    G2 -.-> X
    G3 -.-> X
```

## 6. Table 1: Full-Lifecycle Resource Allocation and Defense Matrix

| Phase | Control | Threshold | Damping | ZDR | Evidence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| P1 Ingress | Frame guard | rank 1..8, dtype in fp16/bf16/fp32 | 1.00x | none | latency us log |
| P1 Ingress | Tag firewall | 4 forbidden tags hard block | 1.00x | none | FabricIngressError |
| P1 Ingress | Finite guard | NaN or Inf veto, abs value 1e6 cap | 1.00x | none | FabricIngressError |
| P2 Staging | VRAM fuse | per-node 50.0 GB hard trip | 1.00x | none | VRAMCircuitBreakerError |
| P2 Staging | Ring slab | 4096 B pre-allocated, zero filled | 1.00x | none | slab digest |
| P2 Staging | Shard plan | capacity weighted, imbalance 1.35 max | 1.35x | none | per_node table |
| P3 Compute | Collective | 2..8 ranks, length multiple of ranks | 1.00x | none | rank parity check |
| P3 Compute | Congestion valve | pressure 0.85 trip, 33 pct 66 pct critic | 1.35x | none | damping scalar |
| P3 Compute | Link budget | TB5 80 Gbps, MTU 4096 B, hop model | 1.35x | none | wire ms field |
| P3 Compute | Backend bridge | METAL_MLX else REFERENCE_CPU | 1.35x | none | backend field |
| P4 Governance | ZDR wipe | 0xAA to 0x55 to 0x00, residual 0.00 MB | 1.00x | 3-Pass | residual bytes |
| P4 Governance | WORM vault | SHA-256 receipt per task | 1.00x | 3-Pass | receipt id |
| P4 Governance | Ledger | one JSON line per crossing | 1.00x | 3-Pass | crossing_log lines |
| Fault Path | Degraded route | exclude non-RDMA peer, keep rank set | 1.35x | 3-Pass | excluded list |
| Fault Path | Fault lock | purge slab then re-raise | 1.00x | 3-Pass | zero slab scan |

---

## 7. Traceability and Verification

| Gate | Assertion | Owner |
| :--- | :--- | :--- |
| Gate 0 | 9 drawers, 4 Mermaid charts, defense table, 1920x1080 cover, Pure ASCII | tests/test_closure.py |
| Gate 1 | Warm-path ingress latency at or below 1.85 us | tests/test_closure.py |
| Gate 2 | Per-node 50.0 GB VRAM fuse trips and purges | tests/test_closure.py |
| Gate 3 | 1.35x damping at the 33 percent critic checkpoint | tests/test_closure.py |
| Gate 4 | Degraded peer route plus NaN frame veto | tests/test_closure.py |
| Gate 5 | 3-Pass ZDR residual 0.00 MB and all-zero slab | tests/test_closure.py |
| Gate 6 | Immutable source baseline, zero residue | tests/test_closure.py |
| Gate 7 | 50 golden cycles, 6 chaos scenarios, ledger parity | tests/run_test_task.py |

### 7.1 Operational envelope

The module is honest about its own boundaries. Metal execution is probed with
`importlib.util.find_spec` and never imported speculatively; when MLX is absent
the bridge reports `REFERENCE_CPU` and continues on a deterministic reference
kernel. The bandwidth figures are a declared model, not a hardware benchmark, and
the specification says so. Nothing in the receipt claims a measured wire speed
that the harness did not observe.
