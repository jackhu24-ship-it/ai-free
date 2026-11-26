# SPEC_14 :: Physical World 2.0 Self-Play Sandbox Specification
Full Spec-First Architecture Whitepaper (V-JEPA 2-AC & SRAM Energy Microkernel)

---

## 1. System Overall Topology Diagram (圖一：系統總體架構與拓撲圖 2.0)
```mermaid
graph TD
    subgraph IngressLayer ["Phase 1: Ingress & Nonce Sentinel"]
        CLI["User CLI / Real-world Sensor Ingress"] --> NONCE["Nonce & VRAM Pre-check Guard"]
        NONCE --> SRAM_STAGING["Pinned Host-to-Device SRAM Staging"]
    end
    subgraph SRAM_Microkernel ["Level 1: 1.85us SRAM Energy Microkernel"]
        SRAM_STAGING --> TRITON_SRAM["Triton Fused Energy Loss Microkernel"]
        TRITON_SRAM --> BANK_GUARD["Bank Conflict Zeroizer (<1.85us)"]
    end
    subgraph VJEPA_Engine ["Level 2: V-JEPA 2-AC Latent Energy Landscape"]
        BANK_GUARD --> V_ENC["V-JEPA 2-AC Latent Manifold Encoder (D=1024)"]
        V_ENC --> PREDICTOR["Action-Conditioned Latent Dynamics Predictor"]
        PREDICTOR --> SELF_PLAY["Energy Landscape Self-Play Arbiter (Alpha vs Beta)"]
    end
    subgraph DampingGovernor ["Phase 3: 1.35x Kinematic Damping Governor"]
        SELF_PLAY --> DRIFT_CHK{"Kinematic Drift or Joint Torque > 85Nm?"}
        DRIFT_CHK -- "Nominal" --> DAMP_NOM["Nominal Damping 1.00x"]
        DRIFT_CHK -- "Violation" --> DAMP_ACT["Active Damping Jump 1.35x"]
        DAMP_NOM --> ACTUATION["Real-world Actuation Stream"]
        DAMP_ACT --> ACTUATION
    end
    subgraph PhysicalSafety ["Phase 4: ASIL-D Meltdown & ZDR Vault"]
        ACTUATION --> VRAM_MONITOR{"VRAM >= 50GB?"}
        VRAM_MONITOR -- "Yes" --> HARD_ESTOP["ASIL-D Hardware E-STOP & Power Brake"]
        VRAM_MONITOR -- "No" --> PURGE["2-Pass ZDR Bitwise Purge (0xAA -> 0x00)"]
        PURGE --> WORM_VAULT["WORM Audit Receipt Engine (PG-RECEIPT-VJ2)"]
    end
```

---

## 2. Full Lifecycle Sequence Diagram (圖二：全生命週期時序圖 2.0)
```mermaid
sequenceDiagram
    autonumber
    actor Commander as Supreme Commander / Robot Hardware
    participant Sentinel as Ingress Sentinel (Phase 1)
    participant SRAM as Triton SRAM Energy Microkernel
    participant VJEPA as V-JEPA 2-AC Engine
    participant Governor as 1.35x Damping Governor (Phase 3)
    participant Vault as 2-Pass ZDR & WORM Vault (Phase 4)

    Commander->>Sentinel: Dispatch Telemetry & Kinematics Frame
    Sentinel->>Sentinel: Assert Ingress Nonce & VRAM (<50GB)
    Sentinel->>SRAM: Zero-Copy Load into L1 Shared SRAM Memory
    SRAM->>SRAM: Run Fused Energy Loss Microkernel (Latency <= 1.85us)
    SRAM->>VJEPA: Forward Pure Latent Tensor (D=1024)
    VJEPA->>VJEPA: Action-Conditioned Energy Rollout
    VJEPA->>Governor: Emit Predicted Next-State & Contact Torques
    alt Contact Torque > 85Nm or Dynamic Jitter Detected
        Governor->>Governor: Force Dynamic 1.35x Rigid Damping Jump
    else Nominal Stable Trajectory
        Governor->>Governor: Maintain Nominal 1.00x Damping
    end
    Governor->>Commander: Stream Real-World Actuation Signal
    Commander->>Vault: Batch Closure & Execution Complete
    Vault->>Vault: 2-Pass Bitwise Overwrite (0xAA -> 0x00)
    Vault-->>Commander: Sign Monotonic Receipt (WORM-VJ2-PASS)
```

---

## 3. Dynamic Values & Damping State Diagram (圖三：動態數值與阻尼狀態圖 2.0)
```mermaid
stateDiagram-v2
    [*] --> STATE_IDLE: System Boots & Hardware Pre-check
    STATE_IDLE --> STATE_SRAM_KERNEL: Ingress Frame Verified (VRAM < 50GB)
    STATE_SRAM_KERNEL --> STATE_SELF_PLAY: SRAM Latency <= 1.85us Verified
    STATE_SELF_PLAY --> STATE_DAMPED_THROTTLE: Overload / Torque Spike (>85Nm) (Damping = 1.35x)
    STATE_DAMPED_THROTTLE --> STATE_SELF_PLAY: Kinematic Energy Nominal (<45Nm)
    STATE_SELF_PLAY --> STATE_HARD_ESTOP: VRAM >= 50.0GB or Hardware Rupture
    STATE_SELF_PLAY --> STATE_ZDR_PURGE: Rollout Succeeded (Zero Drift)
    STATE_HARD_ESTOP --> STATE_ZDR_PURGE: Emergency Brake & Zeroize
    STATE_ZDR_PURGE --> [*]: Bitwise Clean (0x00) & WORM Sealed
```

---

## 4. Security Boundary & Meltdown Diagram (圖四：安全邊界與顯存熔斷圖 2.0)
```mermaid
graph LR
    subgraph Zone0_Nominal ["Zone 0: Nominal Zone"]
        N1["VRAM: 0.0 - 45.0 GB"]
        N2["SRAM Latency: <= 1.85 us"]
        N3["Predicted Torque: <= 45.0 Nm"]
        N4["Kinematic Damping: 1.00x"]
    end
    subgraph Zone1_Throttle ["Zone 1: Throttle Zone"]
        T1["VRAM: 45.0 - 50.0 GB"]
        T2["Contact Torque: 45.0 - 85.0 Nm"]
        T3["Damping Jump: 1.35x Active"]
    end
    subgraph Zone2_Meltdown ["Zone 2: ASIL-D Meltdown"]
        M1["VRAM: >= 50.0 GB (Hard E-STOP)"]
        M2["Contact Torque: > 85.0 Nm"]
        M3["FTTI Lock: <= 50.0 ms"]
        M4["2-Pass ZDR Purge"]
    end
    Zone0_Nominal --> Zone1_Throttle
    Zone1_Throttle --> Zone2_Meltdown
```

---

## 5. System Boundary & Defense Matrix (表一：系統防禦矩陣表 2.0)
| 關鍵安全指標 | 標稱標準 (Nominal) | 警報臨界點 (Warning) | 硬熔斷紅線 (Hard E-STOP) | 防禦阻尼 / 熔斷機制 (Defense SOP) | ASIL 等級 |
| :--- | :---: | :---: | :---: | :--- | :---: |
| **SRAM 微內核延遲** | <= 1.85 us | 3.50 us | > 10.0 us | 換頁阻斷，強制回退靜態快取分配 | ASIL-D |
| **全域顯存佔用 (VRAM)** | <= 28.0 GB | 45.0 GB | >= 50.0 GB | 立即觸發 HARD_MELTDOWN 抱閘鎖死 | ASIL-D |
| **V-JEPA 2-AC 能量損失漂移** | L <= 0.05 | L >= 0.15 | L >= 0.35 | 判定非物理幻覺，丟棄對弈軌跡並重採樣 | ASIL-B |
| **關節碰撞扭矩 (Torque)** | <= 45.0 Nm | 70.0 Nm | > 85.0 Nm | 切換 1.35x 剛性幾何阻尼 / ASIL-D 抱閘斷電 | ASIL-D |
| **記憶體殘留清理 (ZDR)** | 0.000000 MB | > 0.0001 MB | 任何弱引用未釋放 | 2-Pass (0xAA -> 0x00) 雙重物理覆寫 | ASIL-D |

---

## 附錄：模組目錄拓撲與檔案指針清冊 (Directory Mapping 2.0)
```text
G:\我的雲端硬碟\260803_opencode\04_功能模組庫_Level2_Modules\physical_world_vjepa\
│
├── 📜 README.md                                # 模組全景總綱 (V-JEPA 2-AC ✕ SRAM 2.0 規格)
├── ⚙️ pyproject.toml                           # 專案環境依賴 (Python >=3.10, PyTorch, Triton)
├── 📋 requirements.txt                         # 核心相依套件 (torch, triton, pydantic, pyyaml, pytest)
├── 🛠️ upgrade_to_v2.py                         # 統帥專屬極簡兩步走 2.0 一鍵升級建置器 (§3.4.37)
│
├── 📂 docs/                                    # 【Step 1：四圖一表規格白皮書天卷 (§3.4.38)】
│   ├── SPEC_14_VJepa_Physical_World.md         # 滿血四圖一表 2.0 白皮書 (含 V-JEPA 2-AC 能量矩陣)
│   ├── ARCHITECTURE_WHITEPAPER.md             # 廣播級具身智能與物理自對弈沙盒架構說明書
│   └── TABLE_01_DEFENSE_MATRIX.md             # 表一：系統資源調配、臨界邊界與防禦矩陣表 (VS Code 版)
│
├── 📂 diagrams/                                # 【好萊塢視覺 Mermaid 向量圖資原始檔抽屜】
│   ├── 01_system_topology.mmd                 # 圖一：系統總體架構與拓撲圖原始碼 (V-JEPA 2-AC 拓撲)
│   ├── 02_agent_sequence.mmd                  # 圖二：微秒級全生命週期時序原始碼 (能量地形圖時序)
│   ├── 03_fsm_state_machine.mmd               # 圖三：阻尼動態狀態圖原始碼 (1.35x 剛性跳轉狀態機)
│   ├── 04_security_boundary.mmd               # 圖四：安全邊界與顯存熔斷圖原始碼 (ASIL-D 50GB 熔斷)
│   └── 05_defense_matrix_table.mmd            # 表一：系統防禦矩陣圖原始碼
│
├── 📂 src/                                     # 【Step 2：雙軌代碼雙核心實體】
│   ├── __init__.py                             # 公開接口導出 (PhysicalWorldRunner 2.0)
│   ├── runner.py                               # 軌道 A 外殼狀態機 (Phase 1~4 全生命週期看門狗)
│   ├── kernels/                                # 底層硬體加速算子抽屜 (Track B)
│   │   ├── __init__.py
│   │   ├── sram_triton_kernel.py               # 軌道 B 核心 1：基礎單微秒 SRAM 融合算子 (<=1.85us)
│   │   └── sram_triton_energy_kernel.py        # 軌道 B 核心 1 (2.0)：Triton 單微秒原位能量損失微內核
│   └── engine/                                 # 具身動力學自對弈引擎抽屜 (Track B)
│       ├── __init__.py
│       ├── vjepa_selfplay_engine.py            # 軌道 B 核心 2：基礎潛在流形預測引擎
│       └── vjepa2_ac_energy_landscape.py       # 軌道 B 核心 2 (2.0)：V-JEPA 2-AC 動作條件能量地形圖引擎
│
├── 📂 tests/                                   # 【Step 3 & Step 4：黃金雙驗收套件】
│   ├── __init__.py
│   ├── task_spec.yaml                          # 【Step 4 邊界宣告】黑盒任務規格與混沌注入參數
│   ├── test_vjepa_closure.py                   # 【Step 3 2.0 原子閉環四大門禁 (§3.4.24 純 ASCII)】
│   └── run_test_task.py                        # 【Step 4 黑盒任務驗收】(Scenario A/B)
│
└── 📂 assets/                                  # 【沙盒數據庫、好萊塢視覺與 WORM 存證抽屜】
    ├── README_ASSETS.md                        # 資產清冊說明書
    ├── vjepa_sandbox_config.json               # 1024 維隱空間幾何常數與 SRAM 邊界常數 (2.0-AC)
    ├── nominal_trajectory_sample.json          # 60Hz 名義運動學基準軌跡樣本 (Baseline)
    ├── chaos_overload_sample.json              # 極限碰撞故障注入軌跡樣本 (>85Nm 觸發源)
    └── 📂 audit_receipts/                      # WORM 不可篡改審計收執保險庫
        ├── .gitkeep                            # Git 目錄保全佔位
        └── WORM-VJ2-XXXXXXXXXXXX.json          # 物理清零 (0xAA->0x00) 與微秒延遲認證收執
```
