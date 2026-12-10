# Table 01: PUF Anti-Tamper Defense Matrix
| Phase | Operator | Target | Anti-Pattern | Hard Gate | Damping & Recovery |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Phase 1: Ingress | Chassis Loop | Detection latency <= 10us | Oscilloscope probing | Circuit loop resistance < 10 ohm | Instant interrupt trip |
| Phase 2: Compute | SRAM PUF Engine | Hamming match 100% | Clone or replay attack | Master PUF match | Zeroize on mismatch |
| Phase 3: Governance | Hardware Zeroize | Key residual = 0.00MB | Key extraction | 0xAA -> 0x00 | Permanent WORM lock |
