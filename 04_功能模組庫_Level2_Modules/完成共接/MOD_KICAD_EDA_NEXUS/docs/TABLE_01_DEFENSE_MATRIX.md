# TABLE 01 :: SYSTEM DEFENSE AND RESOURCE ALLOCATION MATRIX

| Phase | Module / Kernel | Resource Spec | Anti-Pattern | Hard Gate | Damping & Recovery |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | `NetlistContractParser` | YAML/JSON Pinout Matrix | Dangling Pins, Undefined Voltage | 100% Closed Pinout Loop | Auto-inject Pull-up/down Resistors |
| **Phase 2: Staging** | `SExprNetlistCompiler` | S-Expression AST Compiler | Bracket Mismatch, Non-ASCII Labels | 100% Pure ASCII & Valid S-Expr | Strip CJK & Re-wrap Tree |
| **Phase 3: Compute** | `PcbDrcGuardKernel` | Routing Engine & 3D STEP | Trace Short, Clearance < 0.20mm | DRC Violations = 0, Drop <= 0.5V | 1.35x Rigid Trace Width Expansion |
| **Phase 4: Governance**| `ZDRPcbAudit` | 2-Pass ZDR Memory Eraser | Cache Residual, Hash Mismatch | Memory Residual = 0.00MB | Overwrite 0xAA->0x00 & Sign WORM |
