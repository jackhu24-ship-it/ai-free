# TABLE 01 :: Full-Lifecycle Resource Allocation and Defense Matrix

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
