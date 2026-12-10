# Table 01: Quad-Physical Foundation Defense Matrix

| Phase | Core Operators & Modules | Resource Spec | Anti-Pattern | Hard Defense Gate | Damping & Recovery Strategy |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress (Energy BMS)** | Electrochemical BMS Model | 2nd-Order Thevenin ECM, cell delta sampling | Voltage sag collapse, low-temp bus failure | Bus voltage sag <= 0.5V, SOC error <= 2.0% | Engage 1.35x maximum dynamic discharge current damping clamp |
| **Phase 2: Staging (Thermal Loop)** | Foster/Cauer RC Thermal Loop | 3D thermal impedance grid, coolant pump PWM | Heat conduction lag ignored, IGBT thermal breakdown | Junction temp Tj <= 105C, prediction error <= 1.0C | Coolant pump 100% duty + 1.35x torque derating damping |
| **Phase 3: Compute (Vibra-Fatigue)** | Vibration & Fatigue Engine | 3-axis accel sampling, adaptive notch filter | Motor harmonics trigger mechanical resonance, weld crack | Avoid natural resonant freq (+/- 5Hz window), G <= 5.0G | Auto-inject harmonic elimination notch and smooth torque step |
| **Phase 4: Governance (Anti-Tamper)** | SRAM PUF & Active Tamper Zeroize | 2-Pass overwrite (0xAA -> 0x00), chassis loop | Enclosure probed by oscilloscope, chip reverse-engineering | Immediate microsecond hardware zeroize on breach, residual = 0.00MB | Optical isolator and dual relay trip, WORM audit locked |
