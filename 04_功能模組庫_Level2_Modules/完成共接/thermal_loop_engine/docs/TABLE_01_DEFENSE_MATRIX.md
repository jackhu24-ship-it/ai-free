# Table 01: Thermal Loop Defense Matrix
| Phase | Operator | Target | Anti-Pattern | Hard Gate | Damping & Recovery |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Phase 1: Ingress | Power Loss Ingress | Precision <= 0.5% | Sudden loss surge | P_w <= 500W | Smooth temporal filter |
| Phase 2: Compute | Foster RC Model | Tj prediction <= 1.0C | Thermal breakdown | Tj <= 105C | 1.35x torque damping |
| Phase 3: Governance | 2-Pass ZDR | Residual = 0.00MB | Heat signature leak | 0xAA -> 0x00 | WORM-THERM receipt |
