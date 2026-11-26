# SPEC-44: PG-MOD-44-ARDUINO-CAN-BRIDGE Dual-Mode Hardware Abstraction Layer
> **Module ID**: `PG-MOD-44-ARDUINO-CAN-BRIDGE`  
> **Evolution Axis**: SIL_MOCK -> ARDUINO_SERIAL (0-5V Ratiometric ADC) -> CAN_BUS (SocketCAN / MCP2515 / STM32 / AURIX)  
> **Compliance**: ISO 26262 ASIL-D Guard-Band Diagnostics | MCP 2026-07-28 1:1 stdio Isolation | Pure ASCII (Section 3.4.24) | 2-Pass ZDR (0.00 MB)

---

## 1. Diagram 01: Dual-Mode Hardware Topology

```mermaid
graph TD
    Ard["Arduino Uno/Nano (A0/A1 0-5V ADC)<br/>115200 bps USB Serial"] --> HAL["Unified HAL Bridge (ArduinoCanUnifiedBridge)"]
    Can["CAN / MCP2515 / SocketCAN (can0)<br/>11-bit / 29-bit CAN Frames"] --> HAL
    Sil["SIL_MOCK Deterministic Generator"] --> HAL

    HAL --> Frame["UnifiedVehicleFrame (Strict Typed Contract)"]
    Frame --> ZDR["2-Pass ZDR Wipe (0xAA -> 0x00, 0.00MB)"]
    ZDR --> Nexus["PG-MOD-39 Nexus (:9091/trigger) & 7-Inch HUD"]
    Frame --> MCP["MCP 2026-07-28 stdio Server (hardware://vehicle/sensor_frame)"]
```

---

## 2. Diagram 02: Sensor Ingress & Guard-Band Lifecycle

```mermaid
sequenceDiagram
    autonumber
    participant HW as Arduino / CAN Hardware
    participant HAL as ArduinoCanUnifiedBridge
    participant ZDR as 2-Pass ZDR Wiper
    participant HUD as PG-MOD-39 Nexus (:9091/hud)

    HW->>HAL: 1. Stream Raw ADC (0-1023) or CAN Payload
    HAL->>HAL: 2. Check Guard Band (<0.25V / >4.75V) & Dual-Channel |V1 - 2*V2| <= 0.15V
    HAL->>ZDR: 3. Emit UnifiedVehicleFrame & Overwrite Raw Buffer (0xAA -> 0x00)
    ZDR->>HUD: 4. POST Sanitized Telemetry to :9091/trigger (or Offline WORM Receipt)
```

---

## 3. Diagram 03: ASIL-D Guard-Band State Machine

```mermaid
stateDiagram-v2
    [*] --> NOMINAL_WINDOW : 0.50V <= V <= 4.50V (damping = 1.0x)
    NOMINAL_WINDOW --> FAULT_SHORT_GND : V < 0.25V (SHORT_TO_GND_OR_OPEN, 1.35x)
    NOMINAL_WINDOW --> FAULT_SHORT_5V : V > 4.75V (SHORT_TO_5V, 1.35x)
    NOMINAL_WINDOW --> FAULT_DUAL_CH : |V1 - 2*V2| > 0.15V (DUAL_CH_MISMATCH, 1.35x)
    NOMINAL_WINDOW --> FAULT_CAN_BUS_OFF : bus_off = True (CAN_BUS_OFF, 1.35x)
    FAULT_SHORT_GND --> ZDR_PURGE
    FAULT_SHORT_5V --> ZDR_PURGE
    FAULT_DUAL_CH --> ZDR_PURGE
    FAULT_CAN_BUS_OFF --> ZDR_PURGE
    ZDR_PURGE --> [*] : 0.00 MB Residual
```

---

## 4. Diagram 04: MCP 2026-07-28 1:1 Hardware Isolation Boundary

```mermaid
graph LR
    Swarm["26-Agent Swarm"] -->|"JSON-RPC 2.0 (stdio)"| MCP["mcp_hardware_server.py (protocolVersion 2026-07-28)"]
    MCP -->|"Read-Only URI"| Res["hardware://vehicle/sensor_frame"]
    Res -->|"Zero Direct Raw Bus Access"| HW["Arduino / CAN Bus"]
```

---

## 5. Table 01: Dual-Mode Hardware Defense Matrix

| Mode | Physical Interface | Valid Envelope | Fault Trigger | Safe-State Action |
| :--- | :--- | :--- | :--- | :--- |
| **ARDUINO_SERIAL** | USB COM (`115200 bps`, 10-bit ADC) | `0.50V ~ 4.50V`, `|V1 - 2*V2| <= 0.15V` | `<0.25V`, `>4.75V`, mismatch | `damping = 1.35x`, 2-Pass ZDR `0.00 MB` |
| **CAN_BUS** | SocketCAN / MCP2515 (`500 kbps`) | Valid 11/29-bit frame (`len >= 2`) | `bus_off = True` or truncated frame | `CAN_BUS_OFF`, `damping = 1.35x`, ZDR `0.00 MB` |
| **SIL_MOCK** | Deterministic Sandbox Simulator | Synthetic golden & chaos waveforms | Injected fault suite | Automated 2-Stage black-box gate verification |
