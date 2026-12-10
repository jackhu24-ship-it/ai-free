# PHANToM Grid :: Specification Whitepaper
# MOD_PG_48_HUMANOID_SAFETY_CAGE: 人形機器人 1000Hz 全身動力學 (WBC) 確定性物理安全圍欄與防摔熔斷模組

> **規格版本**：`v1.0.0-ASIL-D-HUMANOID-SAFETY`  
> **模組代號**：`PG-MOD-48-HUMANOID-SAFETY-CAGE` (`humanoid_safety_cage`)  
> **最高總導師**：🎖️ 全軍唯一最高統帥 Jack Hu (Solo Architect)  
> **主權授權**：依據 Rule 200 / Rule 199 由指揮官小米自主立項研發，築起中層 VLA 動作策略與底層 1000Hz 關節馬達之間的確定性硬即時安全防護罩。

---

## 1. 系統拓撲與定位 (System Topology)
本模組專職負責在人形機器人中層運動皮層（Diffusion Policy / VLA, 10~50Hz）與底層伺服驅動（Joint FOC, 1000Hz）之間，建立獨立於神經網路之外的**確定性微秒級安全圍欄（Safety Cage）**：
- **上游輸入**：VLA/Diffusion 生成之關節目標位置、速度與預期力矩（Action Tokens）。
- **感測回授**：IMU 6-DOF 姿態角速度、腳底 6 維力矩感測器（FT Sensor）、雙手靈巧手觸覺接觸力矩、各關節編碼器電流/溫度。
- **核心職責**：
  1. **摩擦錐邊界檢測 (Friction Cone Guard)**：計算左右腳底接觸力向量，若接觸力超出地面摩擦錐（$\mu < 0.20$ 或水平力/法向力 $> \mu$），即刻在 $\le 1\text{ms}$ 內觸發側向捕獲步態（Capture Point / Push Recovery）或阻尼抱閘。
  2. **奇異點與超限位熔斷 (Singularity & Limit Meltdown)**：雅可比矩陣行列式 $\det(J) \to 0$ 或關節角速度突波超標時，強制啟動 $1.35\times$ 剛性幾何阻尼，消除機械臂抖動與關節衝擊。
  3. **防摔安全姿態 (Fall Mitigation Safe-State)**：若質心傾角不可逆發散（$\theta_{tilt} > 35^\circ$），主動切斷行走動力，微秒切換至全身防摔折疊吸能姿態，保護頭部高價感測器與周遭人員。

---

## 2. 四圖一表規格矩陣 (Four Diagrams & One Table)

### 2.1 四圖一覽
- **Fig 1**: [01_system_topology.mmd](../diagrams/01_system_topology.mmd) - 快慢雙系統（System 1 / 2）與 1000Hz Safety Cage 全身拓撲。
- **Fig 2**: [02_agent_sequence.mmd](../diagrams/02_agent_sequence.mmd) - VLA 動作輸入、摩擦錐檢測、1ms 硬即時接管與阻尼時序。
- **Fig 3**: [03_fsm_state_machine.mmd](../diagrams/03_fsm_state_machine.mmd) - Ingress ➔ Staging ➔ Compute ➔ Governance 狀態機。
- **Fig 4**: [04_security_boundary.mmd](../diagrams/04_security_boundary.mmd) - 50GB VRAM 熔斷、1.35x 阻尼抱閘與 2-Pass ZDR 清零防護邊界。

### 2.2 一表：人形機器人全身動力學安全圍欄矩陣表 (Table 01: Humanoid Safety Cage Matrix)

| 關鍵安全指標 | 標稱標準 | 警報臨界點 | 硬熔斷紅線 | 防禦阻尼機制 | ASIL 等級 |
| :--- | :---: | :---: | :---: | :--- | :---: |
| **Safety Cage 決策延遲** | $\le 0.50\text{ ms}$ | $0.85\text{ ms}$ | $> 1.00\text{ ms}$ | 硬體看門狗直接切斷伺服使能 | ASIL-D |
| **腳底摩擦錐邊界比值** | $F_{tan} / F_{norm} \le 0.35$ | $0.55$ | $\ge 0.75$ | 啟動 $1.35\times$ 阻尼，降速並下壓重心配重 | ASIL-D |
| **質心傾角 (CoM Tilt)** | $\le 8.0^\circ$ | $15.0^\circ$ | $> 35.0^\circ$ | 觸發防摔安全折疊吸能姿態 | ASIL-D |
| **關節力矩超限 (Torque)** | $\le 85\text{ Nm}$ | $110\text{ Nm}$ | $\ge 140\text{ Nm}$ | $1.35\times$ 剛性阻尼，限制電流環輸出 | ASIL-D |
| **全域顯存佔用 (VRAM)** | $\le 4.0\text{ GB}$ | $45.0\text{ GB}$ | $\ge 50.0\text{ GB}$ | E-STOP 硬熔斷抱閘鎖死 | ASIL-D |
| **記憶體殘留清理 (ZDR)** | $0.00\text{ MB}$ | $> 0.0001\text{ MB}$ | 任何殘留未置零 | 2-Pass (0xAA -> 0x00) 覆寫 | ASIL-D |

---

## 3. 雙軌工程實施架構 (Dual-Track Architecture)
- **Track A (外殼狀態機 `runner.py`)**：四階段生命週期管理、7 吋遙測中樞通報、WORM 審計憑證簽署。
- **Track B (微內核算子 `wbc_safety_kernel.py` / `safety_cage_engine.py`)**：1000Hz 剛性物理求解、摩擦錐力學計算、關節角速度與力矩突波防衛。
