# Table 01: Environment-to-Chassis & Sensor Defense Arbitration Matrix

| Channel | Upstream Metric | Hard Gate | Target Modules | Control Action | ASIL Level |
| :--- | :--- | :--- | :--- | :--- | :---: |
| Route 01 | Optical Transmittance $T$ | $T < 0.35$ | `PG-MOD-16-TURBO`, `PG-MOD-18-EYE` | Radar Priority & Mie Decoupling | ASIL-D |
| Route 02 | Effective Friction $\mu$ | $\mu < 0.25$ | `PG-MOD-35-CHASSIS-ECU`, `PG-MOD-29-MOTOR` | 1.35x Damping & 85Nm Torque Clamp | ASIL-D |
| Route 03 | Wind $\|U\|$ / Bend $\theta$ | $\|U\| > 55$ or $\theta > 0.7854$ | `PG-MOD-PHYS-QUAD-TITAN`, `PG-MOD-08-VAULT` | Yaw Compensation & Lock PPM Vault | ASIL-D |
| Governance | Scratch Buffer | Every Cycle | `zdr_governance` | 2-Pass Wipe (`0.00 MB`) + WORM Seal | ASIL-D |
