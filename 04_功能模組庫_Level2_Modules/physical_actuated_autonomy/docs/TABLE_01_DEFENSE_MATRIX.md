# Table 01: Physical Autonomous Self-Learning & Healing Defense Matrix

| Phase | Module / Kernel | Resource Spec | Anti-Pattern | Hard Defense Gate | Damping & Recovery Strategy |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | Wear & Degradation Probe | PTP 1000Hz sampling, Timing budget <= 1.85us | Thermal drift ignored, loss of step synchronization | Residual accuracy <= 0.5%, Zero corrupted frames | Engage previous cycle Kalman extrapolation compensation |
| **Phase 2: Staging** | Zero-Alloc Edge Sampler | Circular slice scratchpad, Capacity <= 512KB | Dynamic allocation causes GC pauses or SRAM fragmentation | Strictly zero dynamic allocation | Force static pre-allocated workspace arrays |
| **Phase 3: Self-Learn** | On-Device Physics-LoRA | Ultra-lightweight rank r=4, alpha=8, Size <= 2.0MB | Edge compute explosion, gradient divergence | Online backprop <= 20 steps, Loss < 0.05 | Discard divergent matrix, fallback to baseline conservative model |
| **Phase 4: Actuation** | Microsecond Edge Healer & ZDR | Dynamic feedforward voltage injection, 2-Pass purge | Overshoot causes current oscillation, residual leakage | Actuation latency <= 50.0us, Residual = 0.00MB | Inject 1.35x torque damping and trigger physical disconnect |
