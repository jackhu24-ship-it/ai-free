# Table 01: BMS Electrochemical Defense Matrix
| Phase | Operator | Target | Anti-Pattern | Hard Gate | Damping & Recovery |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Phase 1: Ingress | Voltage Sag Monitor | Bus drop <= 0.5V | Bus collapse trips BMS | Drop <= 0.5V | 1.35x current clamp |
| Phase 2: Compute | Thevenin ECM | SOC estimation error <= 2% | Cell over-discharge | Min cell V >= 3.0V | Dynamic discharge reduction |
| Phase 3: Governance | 2-Pass ZDR | Memory residual = 0.00MB | Battery parameter leak | 0xAA -> 0x00 | WORM-BMS audit token |
