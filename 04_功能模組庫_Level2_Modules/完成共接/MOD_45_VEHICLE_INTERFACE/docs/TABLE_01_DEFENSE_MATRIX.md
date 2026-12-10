# Table 01: All-Dimension Defense & Safety Invariants Matrix

| Invariant Identifier | Monitored Parameter | Operational Range | ASIL-D Trip Threshold | Corrective Action & Mitigation | Target Residual |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `INV_CAN_LATENCY` | Microkernel Ingress Latency | 0.40 us ~ 1.20 us | > 1.85 us | Switch to Lock-free Fast-path & Log | N/A |
| `INV_CAN_THROUGHPUT` | Frame Rate Ingress | 1,000 ~ 5,000 fps | Queue Fill > 85% | Trigger zero-copy drop-less drain | 0 Drop |
| `INV_PTP_JITTER` | Clock Skew vs Plant Model | -5.0 us ~ +5.0 us | Abs(Skew) > 50.0 us | Engage 1.35x geometric temporal damping | < 10.0 us |
| `INV_WATCHDOG_HEARTBEAT` | Agent Heartbeat Interval | 10.0 ms ~ 20.0 ms | Interval > 50.0 ms | Fallback to Safe-State Limp-Home mode | Locked |
| `INV_BUS_OFF_RECOVERY` | Transmit Error Counter (TEC) | 0 ~ 127 | TEC >= 256 | Execute 128x 11-bit recessive bus reset | TEC < 96 |
| `INV_MEMORY_CEILING` | System VRAM Allocation | 1.0 GB ~ 28.0 GB | Allocation >= 50.0 GB | Immediate ASIL-D Circuit Breaker E-STOP | Clamped |
| `INV_ZDR_SANITIZATION` | Post-Session Memory Buffer | Active Staging | Session Teardown | 2-Pass Hardware Overwrite (0xAA -> 0x00) | 0.000000 MB |
