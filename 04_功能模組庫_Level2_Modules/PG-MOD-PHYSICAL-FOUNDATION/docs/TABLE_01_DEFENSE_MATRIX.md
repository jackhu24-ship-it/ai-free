# Table 01: System Resource Allocation & Defense Matrix

| Phase | Core Operators & Modules | Resource & Parameter Targets | Failure Modes | Hard Defense Gates | Damping & Recovery Strategy |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | Sensor PTP Stream (PG-MOD-SENSOR) | 1000Hz sampling, Timing budget <= 50us | Packet loss, clock drift, lock loss | Jitter <= 50.0us, Zero corrupted frames | Engage 1.35x time window geometric extrapolation damping |
| **Phase 2: Staging** | Harness & Routing (PG-MOD-27) | 3D spatial topology, conductor impedance matrix | Floating harness, bend radius breach | Voltage drop <= 0.5V, Zero geometric interference | Apply 1.35x conductor cross-section & insulation compensation |
| **Phase 3: Compute** | KiCad HIL & FOC (PG-MOD-28/29) | CAN-FD bus, Clarke/Park coordinates | Motor overload, CAN Bus-Off | Torque <= 85Nm, HIL latency <= 50us | Engage torque-limit damping and safe-state fallback |
| **Phase 4: Governance** | ZDR Physical Overwrite | 2-Pass overwrite (0xAA -> 0x00) | Buffer residual, sensor data leak | Residual strictly = 0.00MB, WORM signed | Force physical purge and disconnect driver nodes |
