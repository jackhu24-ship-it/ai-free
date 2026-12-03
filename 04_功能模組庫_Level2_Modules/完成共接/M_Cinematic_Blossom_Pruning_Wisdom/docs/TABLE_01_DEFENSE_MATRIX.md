# TABLE_01_DEFENSE_MATRIX :: M_Cinematic_Blossom_Pruning_Wisdom

| Phase | Core Responsibility | Resource Budget / Threshold | Fallback Defense |
| :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | Tensor shape, contiguity, finiteness check | Zero NaN/Inf, float32 contiguous | Raise ValueError immediately |
| **Phase 2: Staging** | Zero-realloc static staging arena | VRAM <= 50.0 GB hard ceiling | Trip VRAMFuseTrippedError |
| **Phase 3: Compute** | 4D damping, Steel PBR, Petal SSS & advection | Max angular vel 1.8 rad/s; 33%/66% Critic | Apply 1.35x damping + offline deterministic fallback |
| **Phase 4: Governance** | 3-Pass DoD ZDR, weakref GC, SHA-256 WORM | 0.00 MB residual; 10K delta < 512 KB | Force gc.collect() + 0xAA/0x55/0x00 overwrite |
