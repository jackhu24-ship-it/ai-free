# Table 01: Vibration & Fatigue Defense Matrix
| Phase | Operator | Target | Anti-Pattern | Hard Gate | Damping & Recovery |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Phase 1: Ingress | IMU 3-Axis Stream | Bandwidth 0~5000Hz | Sampling aliasing | Sampling rate >= 10kHz | Anti-aliasing filtering |
| Phase 2: Compute | Resonance Notch | Attenuation >= 70% | Solder joint micro-crack | G <= 5.0G | Adaptive notch filter |
| Phase 3: Governance | 2-Pass ZDR | Residual = 0.00MB | Vibration profile leak | 0xAA -> 0x00 | WORM-VIBRA receipt |
