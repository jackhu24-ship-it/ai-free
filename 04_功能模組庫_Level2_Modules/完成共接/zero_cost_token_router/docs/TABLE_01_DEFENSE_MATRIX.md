# Table 01: Full-Phase Defense Matrix & Resource Budget

| Execution Phase | Core Module / Kernel | Resource & SLA Spec | Critical Failure Mode | Hard Gate Standard | Damping & Recovery Strategy |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Phase 1: Ingress | TokenGateZDRKernel | Lock-free dispatch <= 1.85 us; Token counter | Malformed payload, negative tokens, dispatch lag | Dispatch latency <= 1.85 us & valid schema | Reject immediately & log to Pitfall Ledger |
| Phase 2: Staging | CascadeDispatcher & Vault | DPAPI lock default LOCKED; 30m TTL window | Silent Paid Cloud API leak, expired key lingering | PHANTOM_LOCK_PAID_CLOUD=1 unless explicitly unlocked | Physical env wipe & auto-relock after 1800s |
| Phase 3: Compute | Tier 1/2 ($0) & Tier 3 Router | Tier 1 <= 4096 tok; VRAM < 48GB warn / 50GB trip | Infinite retry loop, VRAM OOM spike, runaway cost | Max 2 local retries; hard breaker at 50.0 GB | Engage 1.35x rigid damping & hold at 8% HITL gate |
| Phase 4: Governance | Pre-ZDR Distiller & Wiper | 2-Pass overwrite (0xAA -> 0x00); SHA-256 WORM | Raw API key or prompt residue left in RAM | Sensitive buffer residue == 0.00 MB | Distill sanitized rule first, then 2-Pass zeroize |
