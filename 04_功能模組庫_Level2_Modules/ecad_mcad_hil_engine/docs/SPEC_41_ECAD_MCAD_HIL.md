# SPEC_41_ECAD_MCAD_HIL: ECAD x MCAD Co-Design & Real-Hardware HIL Solver
> Module Authority: PG-MOD-41-ECAD-MCAD-HIL (Stage 2 Capability Evolution)
> Hard Invariants: ISO 26262 ASIL-D, Trip Latency <= 1.85us, Clearance >= 1.5mm, ZDR 0.00MB
> Compliance: Strictly Pure ASCII Compliant per Section 3.4.24

---

## 1. System Overview & Physical Grounding

PG-MOD-41-ECAD-MCAD-HIL unifies printed circuit board layout constraints (KiCad PCB 3D),
mechanical chassis boundary geometry (SolidWorks / STEP envelope), multi-physics electro-thermal
coupling (Joule heat dissipation & junction temperature), and physical Hardware-in-the-Loop (HIL)
real-time surge current interruption.

```mermaid
graph TD
    ECAD["KiCad PCB 3D Netlist<br/>Trace Impedance & Component Z-Height"] --> SOLVER["ECAD-MCAD Co-Solver<br/>Spatial Interference & Thermal Network"]
    MCAD["MCAD SolidWorks STEP<br/>Chassis Inner Cavity & Wall Clearance"] --> SOLVER
    SOLVER --> THERM["Electro-Thermal Solver<br/>Joule Heat Q=I^2*R & Tj < 105C"]
    SOLVER --> SPATIAL["Spatial Clearance Gate<br/>delta_Z >= 1.5mm Invariant"]
    THERM --> DAMP["1.35x Rigid Damping<br/>Dynamic Current Derating"]
    HIL["Real Hardware HIL Bridge<br/>SocketCAN / 500+ fps Telemetry"] --> TRIP["Surge Breaker <= 1.85us<br/>Overcurrent > 180.0A Hard E-STOP"]
    TRIP --> WORM["WORM Cryptographic Receipt<br/>2-Pass ZDR (0.00MB Purge)"]
```

---

## 2. Dynamic Spatial & Thermal Sequence

The sequence enforces clearance checking before electro-thermal simulation and HIL actuation.

```mermaid
sequenceDiagram
    autonumber
    participant ECAD as KiCad PCB Profile
    participant MCAD as MCAD Chassis Enclosure
    participant Engine as Co-Design Engine
    participant HIL as SocketCAN Hardware Target
    participant Gov as Governance & ZDR

    ECAD->>Engine: Feed component heights & trace resistance (R)
    MCAD->>Engine: Feed cavity ceiling & wall clearance (Z_chassis)
    Engine->>Engine: Verify spatial clearance (delta_Z >= 1.5mm)
    alt Interference Detected (< 1.5mm)
        Engine->>Engine: Raise SPATIAL_COLLISION_FAULT (Auto-adjust layout)
    else Clearance Valid
        Engine->>Engine: Compute junction temperature Tj = T_amb + I^2 * R * R_th
        opt Tj >= 105C
            Engine->>Engine: Inject 1.35x thermal damping scalar (derate current)
        end
    end
    Engine->>HIL: Inject current waveform & monitor bus jitter
    opt Surge Current > 180A
        HIL-->>Engine: Overcurrent trip event
        Engine->>Engine: Interrupt in <= 1.85us (Hardware E-STOP)
    end
    Engine->>Gov: Execute 2-Pass ZDR (0xAA -> 0x00) & emit WORM receipt
```

---

## 3. Finite-Element Electro-Thermal Network Topology

The thermal resistance network connects copper traces, component packages, and ambient chassis.

```mermaid
graph LR
    P_JOULE["Joule Heat Gen<br/>P = I^2 * R_trace"] --> R_JC["Theta_JC<br/>Junction-to-Case Res"]
    R_JC --> T_CASE["Case Surface<br/>T_case Temp Node"]
    T_CASE --> R_CS["Theta_CS<br/>Thermal Interface Pad"]
    R_CS --> T_SINK["Heatsink / Chassis<br/>T_chassis Temp Node"]
    T_SINK --> R_SA["Theta_SA<br/>Convection to Air"]
    R_SA --> T_AMB["Ambient Air<br/>T_amb (40C Nom)"]
```

---

## 4. ASIL-D Breaker & Fault Recovery State Machine

```mermaid
stateDiagram-v2
    [*] --> Standby: Init Co-Design Context
    Standby --> CheckingClearance: Ingest ECAD / MCAD Profiles
    CheckingClearance --> ThermalSolving: delta_Z >= 1.5mm (PASS)
    CheckingClearance --> SpatialFault: delta_Z < 1.5mm (COLLISION)
    SpatialFault --> Standby: Geometry Auto-Compensated
    ThermalSolving --> HilStreaming: Tj < 105C (Nominal Heat)
    ThermalSolving --> ThermalDerating: Tj >= 105C (Apply 1.35x Damping)
    ThermalDerating --> HilStreaming: Derated Current Stabilized
    HilStreaming --> HilBreakerTripped: Current > 180A (Trip in <= 1.85us)
    HilBreakerTripped --> ZdrPurge: Safe State Latched
    HilStreaming --> ZdrPurge: Routine Verification Complete
    ZdrPurge --> [*]: 2-Pass ZDR Purge (0.00MB Residual)
```

---

## 5. Engineering Boundaries & 4-Layer BOM (TABLE_01)

| Parameter Key | Specification Invariant | Tolerance / Threshold | Verification Method |
| :--- | :--- | :--- | :--- |
| `spatial_clearance_min` | Minimum clearance between PCB & enclosure | >= 1.5 mm | 3D Ray-cast bounding box check |
| `max_junction_temp_c` | Peak allowable junction temperature | < 105.0 deg C | Thermal node matrix solver |
| `thermal_damping_scalar` | Rigid damping multiplier on thermal stress | 1.35x | Derating lookup attenuation |
| `hil_overcurrent_trip_a` | Maximum safe continuous bus current | > 180.0 A | Hardware comparator interrupt |
| `hil_trip_latency_us` | Maximum allowable breaker trip latency | <= 1.85 us | Timestamped hardware log delta |
| `bus_jitter_max_us` | Maximum allowable CAN-FD frame jitter | < 50.0 us | IEEE 802.1AS gPTP synchronization |
| `zdr_memory_residual_mb` | Post-session volatile memory residual | Exactly 0.00 MB | 2-Pass ZDR (0xAA -> 0x00) verification |

### Four-Layer Industrial BOM Formulation:
1. **Layer 1: Structural MCAD**: Extruded 6061-T6 Aluminum Enclosure (Cavity Height 18.5mm, Wall 2.0mm).
2. **Layer 2: ECAD Substrate**: 4-Layer FR-4 PCB (TG170, 1.6mm thickness, 2oz Copper).
3. **Layer 3: Thermal Interface**: High-conductivity Silicone Gap Filler (4.5 W/m-K, 1.0mm uncompressed).
4. **Layer 4: Real-Hardware HIL**: ISO 11898-2 CAN-FD Transceiver + MCU High-Speed Shunt Comparator.
