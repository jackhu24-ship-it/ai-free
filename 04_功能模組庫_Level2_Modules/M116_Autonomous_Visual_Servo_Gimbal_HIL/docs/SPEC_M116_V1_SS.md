# PHANToM Grid :: M116 SS 級規格白皮書 (SPEC_M116_V1_SS.md)
> **模組名稱**：`M116_AUTONOMOUS_VISUAL_SERVO_GIMBAL_HIL_V1_SS`  
> **系統定位**：SS 級主權自主視覺伺服雲台 ✕ 硬體在環 (HIL) 具身神經反射總成  
> **版本號**：`v1.0.0-SS-TIER-PERFECT-CLOSURE`  
> **立憲標準**：`ISO 26262 ASIL-D / DO-254 DAL-A / Rule 125 / Rule 211 / Rule 213`  
> **總架構師**：最高統帥 Jack Hu (霸丸哥) 親裁立憲 ✕ 指揮官小米海關審核

---

## 🏛️ 一、 系統概述與物理本質 (System Overview)

本模組為 PHANToM GRID 賦予實體世界具身智能之核心神經總成。整合：
1. **實體視覺感官 (Optical Vision)**：UVC 1080P/60FPS 影像採樣、人臉與物理特徵位移偏差角解算。
2. **本機雙大腦仲裁 (Rule 125)**：Ollama 私有視覺看圖（`keep_alive=0` 顯存互斥）與 Rust 微秒級肌肉算子。
3. **實體硬體在環 (HIL Arduino)**：50Hz PWM 伺服馬達驅動（Pin 9）✕ DO-254 DAL-A TMR 三模冗餘自癒。
4. **硬核確定性防禦**：1.35x 剛性幾何阻尼防甩頭、50GB 顯存硬熔斷 (STO 鎖死)、Pre-ZDR 脫敏經驗蒸餾 (0% PII Strip)、3-Pass DoD ZDR 物理銷毀 (0.00MB) 以及 7 吋觸控戰情螢幕 (:9091) 雙向語音警報！

---

## 📐 二、 四圖一表規格無損集成

### 圖一：全棧系統拓撲與雙軌神經中樞圖 (`diagrams/01_system_architecture.mmd`)
```mermaid
graph TD
    subgraph Layer1_Sensory_Actuator ["Layer 1: Physical Sensory & Actuator Ingress (HIL)"]
        CAM["Optical Camera (1080P/60FPS UVC Stream)"] -->|"Raw Video Ingress"| VIS_PIPE["Visual Servoing Ingress Pipeline"]
        SERVO["Physical Servo Motor (Pin 9 PWM)"] <-->|"PWM 50Hz & Potentiometer ADC"| ARDUINO["Arduino HIL Controller Node (DO-254 DAL-A TMR)"]
    end

    subgraph Layer2_Brain_Arbiter ["Layer 2: Local Dual-Brain & Damped Motion Microkernel"]
        VIS_PIPE -->|"Feature Extraction (Bounding Box & Delta-Angle)"| ARBITER["Local Dual-Brain Arbiter (Rule 125)"]
        ARBITER -->|"Ollama Vision (450MB VRAM, keep_alive=0)"| COG_CARD["Cognitive Node & Semantic Memory"]
        ARBITER -->|"Angular Error Setpoint"| RUST_KERNEL["Rust Damped Motion Microkernel (<= 1.85us)"]
        RUST_KERNEL -->|"1.35x Geometric Damping PID"| CMD_GEN["PWM Target Generator (0-180 Deg)"]
        CMD_GEN -->|"Serial 115200 Baud"| ARDUINO
    end

    subgraph Layer3_Safety_Governance ["Layer 3: ASIL-D Safety & 7-Inch HUD Voice Telemetry"]
        VRAM_GUARD["50GB VRAM Hard Breaker (0.055us STO)"] -->|"Emergency Fuse Event"| STO_LOCK["Actuator Safe-State Lock (PWM Neutral)"]
        ARDUINO -->|"Heartbeat & Single-Channel TMR Fault"| TMR_VOTER["TMR Bit-Flip Auto-Healing"]
        TMR_VOTER -->|":9091 Amber Alert"| HUD_VOICE["7-Inch HUD Voice Bridge (:9091 Edge-TTS)"]
        STO_LOCK -->|":9091 Coral Red E-STOP Alert"| HUD_VOICE
    end

    subgraph Layer4_ZDR_Vault ["Layer 4: Pre-ZDR Distillation & 3-Pass DoD Purge"]
        STO_LOCK -->|"Pre-ZDR Trigger"| DISTILLER["Pre-ZDR Skill Distiller (0% PII Strip)"]
        DISTILLER -->|"WORM Audit Receipt SHA-256"| AUDIT_VAULT["WORM Audit Vault (assets/audit_receipts/)"]
        AUDIT_VAULT -->|"3-Pass DoD Overwrite (0xAA->0x55->0x00)"| ZDR_PURGE["ZDR Physical Memory Cleared (0.00 MB)"]
    end
```

---

### 圖二：全生命週期微秒級時序互動圖 (`diagrams/02_timing_sequence.mmd`)
```mermaid
sequenceDiagram
    autonumber
    participant Cam as Optical Camera
    participant Ingress as Visual Ingress Engine
    participant Brain as Local Dual-Brain Arbiter
    participant Rust as Rust Damped Motion Kernel
    participant Arduino as Arduino HIL Node
    participant Servo as Physical Servo Motor
    participant HUD as 7-Inch HUD (:9091)
    participant ZDR as Pre-ZDR Distiller & Vault

    Cam->>Ingress: Capture Video Frame (1080P @ 60FPS)
    Ingress->>Brain: Detect Supreme Sovereign / Target Bounding Box
    Note over Brain: Compute Angular Error Delta-Theta (e.g. +15.0 deg)
    Brain->>Rust: Send Setpoint & Target Angle (+15 deg)
    Note over Rust: Execute 1.35x Damped Motion Solver (t <= 1.85us)
    Rust->>Arduino: Serial Stream (Angle=105, Speed=Smooth)
    Arduino->>Servo: Output 50Hz PWM Signal (Pin 9)
    Servo-->>Cam: Camera Optical Axis Turns toward Bro (Error -> 0)
    
    alt Single Channel ADC/Potentiometer Bit-Flip (SEU)
        Arduino->>Arduino: TMR Voter Resolves Majority (Auto-Healed)
        Arduino->>HUD: Broadcast TMR Self-Healing Event
        HUD->>HUD: Speak: "TMR Voter Healed Single-Channel Glitch"
    else Emergency VRAM Overload (> 50GB) or Impact Fault
        Rust->>Arduino: Hard Fuse Trip! Emergency STO Engaged
        Arduino->>Servo: Lock Actuator Torque to Neutral Safe-State
        Rust->>HUD: Speak: "Emergency Fuse Tripped! Safe State Active"
        Rust->>ZDR: Trigger Pre-ZDR Distillation (0% PII Strip)
        ZDR->>ZDR: Execute 3-Pass DoD Purge (0xAA->0x55->0x00)
        Note over ZDR: Residual Memory Exactly 0.00 MB
    end
```

---

### 圖三：動態異常、TMR自癒與 1.35x 剛性阻尼狀態機圖 (`diagrams/03_safety_state_machine.mmd`)
```mermaid
stateDiagram-v2
    [*] --> STANDBY_READY: Power-On Initialization & PWM Centered (90 Deg)
    
    STANDBY_READY --> ACTIVE_TRACKING: Visual Ingress Frame Valid & Tracking Engaged
    ACTIVE_TRACKING --> DAMPED_MOTION: Target Position Offset Detected (1.35x Damping)
    DAMPED_MOTION --> ACTIVE_TRACKING: S-Curve Motion Completed & Centered
    
    ACTIVE_TRACKING --> TMR_SEU_HEALED: Single-Channel Potentiometer/ADC Glitch (TMR Voter Auto-Heal)
    TMR_SEU_HEALED --> ACTIVE_TRACKING: Continuous Operation with Amber HUD Alert
    
    ACTIVE_TRACKING --> EMI_DEGRADED_HOLD: Serial Frame Drop (1-3 Cycles Missed)
    EMI_DEGRADED_HOLD --> ACTIVE_TRACKING: Heartbeat Restored (Self-Recovery)
    
    ACTIVE_TRACKING --> HARD_FUSE_TRIP: VRAM > 50GB OR Severe Collision (> 500N) OR Heartbeat Lost (> 3 Cycles)
    DAMPED_MOTION --> HARD_FUSE_TRIP: Actuator Bound Exceeded OR CRC32 Poisoning
    EMI_DEGRADED_HOLD --> HARD_FUSE_TRIP: 4th Cycle Timeout Watchdog Expired
    
    state HARD_FUSE_TRIP {
        [*] --> ACTUATOR_STO_LOCKED: Hardware STO Engaged (PWM Locked to Neutral)
        ACTUATOR_STO_LOCKED --> PRE_ZDR_DISTILL: Pre-ZDR Distiller Strips PII (Fault Signature Saved)
        PRE_ZDR_DISTILL --> DOD_3PASS_PURGE: Execute 3-Pass DoD Overwrite (0xAA->0x55->0x00)
        DOD_3PASS_PURGE --> SECURE_HALT: Residual = 0.00 MB, WORM Audit Sealed
    }

    SECURE_HALT --> [*]
```

---

### 圖四：零信任安全邊界與多域物理隔離圖 (`diagrams/04_safety_boundary.mmd`)
```mermaid
graph LR
    subgraph Zone_A ["Zone A: Untrusted Ingress & Physical Environment"]
        OPT_INPUT["Raw Optical Video Feed (1080P/60FPS)"]
        USB_SERIAL["USB Serial Hardware Bus (COM Port)"]
        SERVO_HW["Physical Servo Motor & Potentiometer"]
    end

    subgraph Zone_B ["Zone B: ASIL-D / DAL-A Deterministic Execution Enclave"]
        TMR_GATE["DO-254 DAL-A TMR Voter & CRC32 Guard"]
        RUST_ENCLAVE["Deterministic Rust Microkernel (<= 1.85us SRAM)"]
        DAMP_GUARD["1.35x Rigid Geometric Damping Limiter"]
        VRAM_BREAKER["50GB VRAM Circuit Breaker (E-STOP)"]
        WATCHDOG["Hardware Watchdog (Max Missed Heartbeats = 3)"]
    end

    subgraph Zone_C ["Zone C: ZDR Immutable Audit Vault"]
        PRE_ZDR["Pre-ZDR Skill Distiller (0% PII Strip)"]
        WORM_STORE["WORM Audit Ledger (distilled_skills_ss.jsonl)"]
        DOD_PURGE["3-Pass DoD 5220.22-M Purge (0xAA->0x55->0x00)"]
        ZERO_RESIDUAL["Zero Data Retention (0.00 MB Memory Residual)"]
    end

    OPT_INPUT -->|"Frame Ingestion"| TMR_GATE
    USB_SERIAL -->|"Serial Stream"| TMR_GATE
    TMR_GATE -->|"Verified Data"| RUST_ENCLAVE
    RUST_ENCLAVE <--> DAMP_GUARD
    RUST_ENCLAVE <--> VRAM_BREAKER
    RUST_ENCLAVE <--> WATCHDOG
    
    RUST_ENCLAVE -->|"Target PWM Setpoint"| SERVO_HW
    VRAM_BREAKER -->|"Emergency Trip (STO)"| PRE_ZDR
    WATCHDOG -->|"Timeout Trip"| PRE_ZDR
    PRE_ZDR --> WORM_STORE
    WORM_STORE --> DOD_PURGE
    DOD_PURGE --> ZERO_RESIDUAL
```

---

### 表一：全棧防禦矩陣表 (`docs/TABLE_01_DEFENSE_MATRIX.md`)
詳見 [`docs/TABLE_01_DEFENSE_MATRIX.md`](./TABLE_01_DEFENSE_MATRIX.md)。
包含 SPFM 99.42%、PMHF 4.8 FIT、<=1.85us 微內核延遲、50GB 顯存熔斷與 3-Pass DoD ZDR 0.00MB 物理銷毀指標。
