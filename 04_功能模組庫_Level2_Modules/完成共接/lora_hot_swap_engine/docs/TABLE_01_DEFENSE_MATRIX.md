# TABLE 01 - Full Lifecycle Defense Matrix

| Execution Phase | Core Kernel and Module | Resource and Parameter Config | Anti-Pattern and Failure Mode | Gate Guard and Defense Standard | Damping and Recovery Strategy |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Phase 1: Ingress | LoRA Dynamic Registry | Rank r=8~16, alpha=32, Weight size <= 50MB | Fingerprint mismatch, version drift, illegal adapter | SHA-256 integrity check 100% pass | Auto fallback to base universal model for safe inference |
| Phase 2: Staging | Paged KV-Cache & Ballooning | Dynamic VRAM balloon, minimum guaranteed quota 1.5GB | Preempting Rust VRAM, triggering GPU CUDA OOM | VRAM watermark < 85%, Rust priority at P0 top | Force KV Cache context window truncation to 512 tokens |
| Phase 3: Compute | POSIX SHM IPC Bridge | Shared memory mapping (/dev/shm), 64-byte alignment | HTTP JSON serialization latency too high (> 20ms) | End-to-end latency <= 50us, zero-copy pointer deref | Rebuild ring mapping pointer and realign boundary |
| Phase 4: Governance | 2-Pass ZDR Memory Purge | 2-Pass physical overwrite (0xAA -> 0x00) | Sensitive tensor residual, unreleased SHM segment | Sensitive data residue = 0.00MB, WORM audit receipt | Physical overwrite and forced unmap (munmap) |
