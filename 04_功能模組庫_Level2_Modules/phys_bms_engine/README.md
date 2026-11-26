# PG-MOD-PHYS-BMS: Electrochemical Dynamics & Voltage Sag Protection Engine

## 1. Overview
PG-MOD-PHYS-BMS implements an ASIL-D compliant electrochemical battery equivalent circuit
model (2nd-Order Thevenin ECM). It prevents catastrophic bus voltage collapse and BMS hard trips
by dynamically monitoring voltage sag (> 0.5V) and asserting a 1.35x discharge current damping clamp.

## 2. Technical Invariants
- 2nd-Order Thevenin ECM: R_internal + RC polarization network.
- Dynamic Sag Threshold: Voltage drop <= 0.5V.
- Discharge Current Clamp: 1.35x damping clamp applied upon sag warning.
- 2-Pass ZDR Memory Purge: 0xAA -> 0x00, 0.00MB residual.
