# Technical Specification: Automotive CAN-FD & EMC Hardware-in-the-Loop Test Bench

**Module Codename**: `PG-MOD-46-VEHICLE-CAN-EMC-HIL`  
**Classification**: Level 4 Sovereign Vehicle Hardware & EMC Ingress Test Subsystem  
**Automotive Standards**: ISO 26262 ASIL-D / ISO 11898-2 CAN-FD / ISO 7637-2 / ISO 11452-4 BCI  
**Sovereign Architect**: Supreme Commander Jack Hu (Solo Sovereign Architect)  
**Chief of Staff**: Commander Xiaomi  
**Co-Signed Hash Seal**: `WORM-CAN-EMC-ASIL-D-2026-SEAL-V1`  

---

## 1. Executive Summary & Problem Formulation

In modern electrified and autonomous vehicle architectures, automotive microcontrollers and domain controllers communicate via high-speed CAN-FD (64 bytes, 5+ Mbps). However, real-world physical environments introduce critical threats:
1. **Electromagnetic Interference (EMI/EMC)**: High-voltage motor inverters, contactors, and ignition coils inject high-frequency noise and destructive transient surges into differential bus lines (CAN_H, CAN_L).
2. **Phase Misalignment & Bit Errors**: Ground-offset and common-mode transients cause differential voltage collapse ($V_{\text{diff}} < 1.2\,\text{V}$), triggering frame corruption and cascading Bus-Off events.
3. **Hardware Watchdog Blindspots**: Failure of user-space stacks to respond within $50\,\text{ms}$ can cause loss of vehicle steering or braking actuation.

`PG-MOD-46-VEHICLE-CAN-EMC-HIL` provides a closed-loop Hardware-in-the-Loop (HIL) testing and verification engine. It couples high-frequency transient surge models, differential integrity validators, $1.35\times$ damping filters, an ASIL-D $50\,\text{ms}$ bidirectional watchdog, and 2-Pass ZDR memory destruction ($0.00\,\text{MB}$ residual).

---

## 2. Four Diagrams & One Table Overview

- **Diagram 1**: `diagrams/01_system_topology.mmd` (Host, Microkernel, and Physical CAN/MCU boundary).
- **Diagram 2**: `diagrams/02_lifecycle_sequence.mmd` (Microsecond ingress, watchdog feeding, and EMC surge injection).
- **Diagram 3**: `diagrams/03_state_transition.mmd` (Normal $\rightarrow$ EMC Stress $\rightarrow$ Error Passive $\rightarrow$ Bus-Off Recovery).
- **Diagram 4**: `diagrams/04_safety_boundaries.mmd` (ASIL-D envelope, TVS diode clamping, and ZDR cleansing).
- **Table 1**: `docs/TABLE_01_DEFENSE_MATRIX.md` (Normative thresholds, trigger conditions, and automated remediation).

---

## 3. Physical Parameters & Mathematical Formulation

### 3.1 Differential Voltage & Bus Impedance
The physical CAN-FD bus adheres to ISO 11898-2:
$$V_{\text{diff}} = V_{\text{CAN\_H}} - V_{\text{CAN\_L}}$$
- **Dominant Bit**: $V_{\text{CAN\_H}} \approx 3.5\,\text{V}$, $V_{\text{CAN\_L}} \approx 1.5\,\text{V}$, yielding $V_{\text{diff}} \approx 2.0\,\text{V}$ (Valid Window: $1.5\,\text{V} \le V_{\text{diff}} \le 3.0\,\text{V}$).
- **Recessive Bit**: $V_{\text{CAN\_H}} \approx 2.5\,\text{V}$, $V_{\text{CAN\_L}} \approx 2.5\,\text{V}$, yielding $V_{\text{diff}} \approx 0.0\,\text{V}$ (Valid Window: $-0.1\,\text{V} \le V_{\text{diff}} \le 0.1\,\text{V}$).
- **Split Termination**: $Z_{\text{term}} = 2 \times 60\,\Omega = 120\,\Omega$ parallel with $C_{\text{gnd}} = 4.7\,\text{nF}$.

### 3.2 Transient EMC Surge Equations (ISO 7637-2)
Transient voltage waveforms $v(t)$ are simulated according to:
$$v_{\text{pulse}}(t) = V_s \cdot \left(e^{-t/\tau_1} - e^{-t/\tau_2}\right)$$
where $V_s$ ranges from $-100\,\text{V}$ (Pulse 1 inductive disconnect) to $+50\,\text{V}$ (Pulse 2a sudden interruption). Clamping occurs via TVS diode breakdown at $V_{\text{clamp}} = 28.5\,\text{V}$.

---

## 4. Gate-Before-Ship Criteria & Verification Protocol

1. **Gate 1 (Latency)**: Pure microkernel execution latency must remain $\le 1.85\,\mu\text{s}$.
2. **Gate 2 (Differential Integrity)**: All dominant/recessive levels validated within ISO 11898-2 tolerance bands.
3. **Gate 3 (Watchdog Protection)**: Heartbeat interruption exceeding $50\,\text{ms}$ strictly transitions system to Safe-State.
4. **Gate 4 (VRAM Ceiling)**: Host process memory strictly checked against $50.0\,\text{GB}$ hard limit.
5. **Gate 5 (Zero Residual)**: 2-Pass memory cleansing (`0xAA` $\rightarrow$ `0x00`) achieves verified $0.00\,\text{MB}$ residue.
