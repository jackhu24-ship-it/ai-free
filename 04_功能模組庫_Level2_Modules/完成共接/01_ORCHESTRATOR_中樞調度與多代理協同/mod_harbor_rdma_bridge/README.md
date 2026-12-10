# PG-MOD-104-HARBOR-RDMA-BRIDGE (mod_harbor_rdma_bridge)

Apple Harbor MLX x Thunderbolt 5 RDMA Heterogeneous Compute Bridge.
Tier: SS-TIER | Version: v2.0-SS | Domain: ORCHESTRATOR

Turns a Thunderbolt 5 peer mesh into one auditable inference fabric inside
PHANToM Grid: elect RDMA-capable ranks, split the model by unified-memory
capacity, run a real ring all-reduce, damp fabric congestion at 1.35x, dispatch
through MLX Metal or a deterministic CPU reference, then destroy the transient
slab with a 3-Pass ZDR wipe and emit a SHA-256 WORM receipt.

## Hard gates

- Ingress frame guard at or below 1.85 us with rank, dtype, NaN and tag bans.
- Per-node VRAM hard fuse at 50.0 GB (capacity weighted shard shares).
- 1.35x rigid damping on congestion pressure 0.85 or at the 33 / 66 checkpoints.
- Ring all-reduce rank parity: every rank must agree bit for bit.
- 3-Pass ZDR wipe (0xAA -> 0x55 -> 0x00), residual 0.00 MB, SHA-256 receipt.

## Drawer topology

| Drawer | Purpose |
| :--- | :--- |
| `docs/` | Spec-first whitepaper and defense matrix |
| `diagrams/` | Four pure-ASCII Mermaid charts |
| `src/` | Track A runner plus Track B engines and kernel |
| `tests/` | Gate 1 whitebox closure and Gate 2 black-box chaos |
| `assets/` | Rule 65 1920x1080 cover and WORM audit vault |
| `config/` | Hard gates and RTM traceability |
| `act1_make_drawers.py` | Idempotent drawer anchor |
| `act2_write_specs.py` | SPEC regenerator |

## Runtime surface

| Component | Role |
| :--- | :--- |
| `src/runner.py` | Four-phase deterministic state machine orchestrator |
| `src/kernels/rdma_fabric_kernel.py` | Frame guard, 50 GB fuse, damping, ZDR |
| `src/engine/fabric_topology_planner.py` | Peer election and RING / TREE topology |
| `src/engine/shard_planner.py` | Tensor and pipeline partition planning |
| `src/engine/collective_engine.py` | Ring reduce-scatter plus all-gather |
| `src/engine/mlx_dispatch_bridge.py` | MLX probe, damped matmul, rank balancer |

## Verification

```bash
python tests/test_closure.py
python tests/run_test_task.py
```

Both suites are dependency free and run on CPython 3.9 or newer.
