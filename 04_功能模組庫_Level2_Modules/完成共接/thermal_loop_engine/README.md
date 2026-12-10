# PG-MOD-THERMAL-LOOP: Global Thermal Dynamics & Fluid Cooling Loop Engine

## 1. Overview
PG-MOD-THERMAL-LOOP models power electronics thermal diffusion via a Foster/Cauer RC network.
It predicts IGBT/SiC junction temperatures (Tj <= 105C), modulates active fluid coolant pumps
(30% -> 75% -> 100% PWM), and triggers 1.35x torque derating damping to eliminate thermal breakdown.

## 2. Technical Invariants
- Thermal Impedance Network: R_th (0.15 K/W) + C_th (120 J/K).
- Maximum Junction Temperature: Tj <= 105C (over-temp trips 100% pump + 1.35x torque damping).
- Active Pump Modulation: 30% (<75C), 75% (75~105C), 100% (>105C).
- 2-Pass ZDR Memory Purge: 0xAA -> 0x00, 0.00MB residual.
