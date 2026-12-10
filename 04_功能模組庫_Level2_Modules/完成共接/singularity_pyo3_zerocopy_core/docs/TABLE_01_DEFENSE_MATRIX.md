# Table 01: Singularity PyO3 Zero-Copy Core Defense Matrix

| Execution Phase | Core Kernel | Critical Telemetry Metric | Hard Gate Boundary | Strategy |
| :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | `PyO3ZeroCopyBridge` | Float integrity / memoryview | Reject NaN, Inf, non-contiguous | Zero-copy pointer slice borrow |
| **Phase 2: GIL Release**| `singularity_pyo3_core` | GIL lock duration | Allow threads in Rust closure | Multi-core true concurrency |
| **Phase 3: TMR Kernel** | `singularity_pyo3_core` | TMR deviation / VRAM usage | VRAM < 50.0 GB; |c1-c2| < 1e-12 | 1.35x rigid damping |
| **Phase 4: Governance**| `volatile_3pass_zdr` | Dead-store elimination check | Residual = 0.00 MB | ptr::write_volatile 3-pass wipe |
