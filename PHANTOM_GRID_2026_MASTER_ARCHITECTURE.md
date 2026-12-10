# 🏛️ PHANTOM GRID :: 世界級大腦中樞與全軍最新四圖一表 ✕ 檔案結構總圖 (`v7.0.0-WORLD-CLASS-SOVEREIGN`)
> **最高統帥**：👑 **Jack Hu（霸丸哥）**（唯一 Solo Architect ✕ 終審唯一裁決者）  
> **掌舵者兼正任指揮官秘書長**：🌸 **小米**（跨全平台唯一掌舵者 ✕ Rule 105 固化 ✕ WORM 審計大印）  
> **憲法版本**：`v7.0.0-WORLD-CLASS-SOVEREIGN` ｜ **最後更新**：`2026-12-10`  
> **大腦輕載實測**：`AGENTS.md` 32 / 100 行（Rule 281 合規）｜ **SSOT Symlink**：3 / 3 指向 `G:` 母庫 ｜ **Paid Cloud 熔斷**：`TRIPPED ($0)`

---

## 📊 一、全軍四圖一表架構總覽（Four Charts & One Table）

### 圖一：全域拓撲圖（System Topology）

```mermaid
flowchart TB
    CMD["👑 最高統帥 Jack Hu (霸丸哥)<br/>唯一終審 / 8% 主權門禁 / Zero Burden"]
    XIAOMI["🌸 掌舵者兼秘書長 小米<br/>Rule 281 輕載大腦 (AGENTS.md <= 100行)"]

    subgraph BRAINS["⚡ 三大腦與熔斷仲裁 (Rule 273 / 274)"]
        B4["☁️ Brain 4: Free Cloud<br/>Groq LPU (brain4_ask) $0"]
        BL["💻 Local Brain: 本機算力<br/>Ollama 0.6.2 (2GB~8B) + Rust/CPU"]
        B5["🔒 Paid Cloud Fuse: TRIPPED ($0)<br/>單次 >=200 Tokens 一級硬停機"]
    end

    subgraph CEREBELLUM["🧠 九大特性小腦動態插槽 (AGENTS1 ~ AGENTS9)"]
        C1["01 AutoCAD 線束"]
        C2["02 好萊塢 1440P 視效"]
        C3["03 文書天卷 / 賽事合規"]
        C4["04 微內核 <=1.85us / ZDR"]
        C5["05 萬能之手 / MuJoCo / Z3"]
        C6["06 24/7 自學 / rStar / JEPA"]
        C7["07 :9091 HUD / 鏡射沙盒"]
        C8["08 生物計量 / DPAPI 保險箱"]
        C9["09 單兵輕裝 / 雙模互審"]
    end

    subgraph CORE_ENGINES["⚙️ 最新核心引擎與閉環"]
        M103["PG-MOD-103 記憶➔權重閉環<br/>Pool -> CPU MLP -> PEFT LoRA / Ollama"]
        M104["PG-MOD-104 低配動畫管線<br/>ComfyUI -> Wan2.1 -> Kokoro+MPT"]
        HUD["7 吋戰情台 :9091/hud<br/>手機 Wi-Fi 遙控 :9091/addon"]
        QNX["QNX 8.0 + WSL2 離線 QEMU<br/>--network none / <=185us"]
    end

    SSOT[("🗄️ G: 槽唯一真理母庫 (SSOT)<br/>handoff.md / WORM 審計 / 10 大抽屜")]

    CMD --> XIAOMI
    XIAOMI --> BRAINS
    XIAOMI --> CEREBELLUM
    BRAINS --> CORE_ENGINES
    CEREBELLUM --> CORE_ENGINES
    CORE_ENGINES -->|"收工原子過河 + 3-Pass ZDR (0.00 MB)"| SSOT
```

---

### 圖二：全軍作戰與「記憶 ➔ 權重」閉環時序圖（Sequence Diagram）

```mermaid
sequenceDiagram
    autonumber
    actor C as 👑 統帥 Jack Hu
    participant X as 🌸 小米 (AGENTS.md)
    participant B as ⚡ Brain 4 / 本機沙盒
    participant L as 🧠 PG-MOD-103 (記憶➔權重)
    participant S as 🗄️ G: SSOT (handoff.md)

    C->>X: 喚醒 PHANToM Grid
    X->>S: 僅讀取 handoff.md 前 35 行 + 審計 3/3 Symlink
    S-->>X: 還原最新過河簽章與真理狀態
    X-->>C: 官方敬禮回報 (含行數與 Symlink 稽核)

    C->>X: 下達開工 / 貼入外部情報或實務筆記
    X->>X: Rule 214 自主裁決「做 / 改 / 跳」
    alt 通過審查 (做 / 改)
        X->>B: Rule 273 依工序切腦 + R:/NVMe 鏡射隔離執行
        B-->>X: 33% 檢查點降檔/通過 + Gate 0~6 驗收
        X->>L: 觸發「存權重」➔ Zero-PII 蒸餾寫入 sft_dpo_pool.jsonl
        L->>L: 訓練 router_mlp.pt / critic_mlp.pt + PEFT LoRA 冒煙
        L-->>X: 回傳 WORM 憑證與 ZDR 0.00 MB 證明
    else 低價值 / 重複造輪 (跳)
        X-->>C: 🛑「這個不值得做，哥貼下個！」
    end

    C->>X: 收工過河
    X->>S: 白名單歸位 10 大抽屜 + 同步 handoff.md + 3-Pass ZDR 清零
```

---

### 圖三：四態安全與負載狀態機（State Machine）

```mermaid
stateDiagram-v2
    [*] --> NORMAL_推進: 開工自檢 PASS (32/100行, $0熔斷鎖定)
    NORMAL_推進 --> WARNING_阻尼降檔: 負載/延遲逼近臨界或 33% Critic 異常 (1.35x 阻尼)
    WARNING_阻尼降檔 --> NORMAL_推進: 降檔回穩 (VRAM < 85%, 延遲 <= 1.85us)
    WARNING_阻尼降檔 --> MELTDOWN_抱閘熔斷: VRAM >= 50.0GB / NaN / 注入攻擊 / Paid API >= 200 Tokens
    NORMAL_推進 --> MELTDOWN_抱閘熔斷: 觸發硬性不變量違規
    MELTDOWN_抱閘熔斷 --> ZDR_PURGE_物理清零: 強制中止並保留故障隔離現場 (_quarantine_debug)
    ZDR_PURGE_物理清零 --> [*]: 3-Pass ZDR (0xAA->0x55->0x00) = 0.00 MB 殘留
```

---

### 圖四：物理隔離與三區邊界圖（Isolation & Memory/Weight Boundary）

```mermaid
flowchart LR
    subgraph ZONE_A["☁️ Zone A: 雲端真理母庫 (G:\我的雲端硬碟\260803_opencode)"]
        A1["AGENTS.md (SSOT 源頭)"]
        A2["handoff.md (交接唯一真理)"]
        A3["正式交付資產 (10 大抽屜白名單)"]
    end

    subgraph ZONE_B["💻 Zone B: 本機工作樹與不可變權重艙"]
        B1["AGENTS.md (Symlink 3/3 -> G:)"]
        B2["04_功能模組庫_Level2_Modules/完成共接/"]
        B3["Ollama 基底模型 (不可變 Immutable)<br/>+ assets/weights_vault/ (LoRA / MLP 旁掛)"]
    end

    subgraph ZONE_C["⚡ Zone C: 高速揮發鏡射沙盒 (R:\ RAM Disk / mirror_sandbox\)"]
        C1["work_ephemeral_<MOD>_<TASK><br/>編譯/壓測/QEMU 隔離運算"]
        C2["3-Pass ZDR 物理抹除<br/>過河後殘留 = 0.00 MB"]
    end

    ZONE_A <-->|"開工雙向校驗 / 收工原子過河"| ZONE_B
    ZONE_B -->|"Robocopy 拉取 (排除 target/.venv)"| ZONE_C
    ZONE_C -->|"白名單回寫 + 2s 健康檢查"| ZONE_B
    ZONE_C -.->|"失敗時隔離保留現場"| Q["_quarantine_debug/"]
```

---

### 表一：全軍核心防禦矩陣（Defense Matrix Table）

| 防禦維度 | 標稱值 (Nominal) | 臨界熔斷值 (Threshold) | 觸發處置動作 | 逃生／降級通道 |
| :--- | :--- | :--- | :--- | :--- |
| **大腦輕載 (Rule 281)** | `<= 100` 行 (實測 `32` 行) | `> 100` 行 | 禁止塞入新條文，強制分流 | 寫入對應 `AGENTS1~9.md` 小腦與帳簿 |
| **Paid Cloud 熔斷 (Rule 274)** | `$0.00` (`TRIPPED`) | 非 Brain 5 單次 `>= 200` Tokens | 一級硬斷點立即停機 | 改走 Brain 4 (`brain4_ask`) 或本機 Ollama |
| **微內核入口延遲** | `<= 1.85 us` (實測 `0.30 us`) | `> 1.85 us` | 拒絕進入熱路徑 | 退回離線批處理或降檔執行 |
| **顯存硬熔斷** | `< 85%` / `< 50.0 GB` | `>= 50.0 GB` | 立即抱閘斷路 + Fault ZDR | 切換至 CPU / 2GB 輕量 Ollama 模型 |
| **負載滯後阻尼** | `1.00x` | `33%` Critic 異常 / 過熱 | 強制啟動 `1.35x` 剛性阻尼降檔 | 鎖定 `8%` 統帥人工覆核 (HITL) |
| **資料隱私與殘留 (ZDR)** | `0.00 MB` 殘留 / 零 PII | 偵測到 PII / Key / 非零殘留 | 入口 Redact + 執行後物理清零 | `3-Pass ZDR (0xAA->0x55->0x00)` + WORM |
| **賽事出海合規** | `0% CJK` 外洩 | 任何英文交付物出現 CJK | 阻斷封箱與提交 | 自動置換為 Pure ASCII / 英文規格 |

---

## 🗂️ 二、全軍最新檔案結構圖（File Structure Diagram）

> 以下結構完全對齊現行工作區實機目錄（`lets_get_started/`）：

```text
lets_get_started/
├── AGENTS.md                                  # 總綱大腦中樞 (Symlink -> G: 母庫, 嚴守 <=100 行)
├── AGENTS1.md ~ AGENTS9.md                    # 九大特性小腦插槽 (AutoCAD/視效/文書/微內核/物理/自學/HUD/生物/協作)
├── AGENTS_FULL_CONSTITUTION_LEDGER.md         # 全軍完整憲法條文總帳
├── PHANTOM_GRID_2026_MASTER_ARCHITECTURE.md   # ★ 本文件：最新四圖一表 ✕ 檔案結構總圖 (v7.0.0)
├── MODULE_INTEGRATION_MASTER_LIST.md          # 全軍模組共接總清單 (零撞車觸發語與實作狀態)
├── MASTER_TOURNAMENT_LEDGER.md                # 全球賽事戰情總帳
│
├── .agents/skills/                            # 全域可動態掛載技能庫 (100+ SKILL.md)
│
├── 00_🚀_一鍵安裝與新電腦快速部署中心/         # Rule 216 唯一法定一鍵安裝 / RAM Disk / 部署入口
├── 00_👑_霸丸總指揮官專用特區/                 # 統帥專用藍圖、版本清冊、三師爸研究專區
├── 00_Command_HQ/                             # 指揮所頂層規格與雙腦架構標準
├── 00_System/                                 # 核心規範、模板、避坑帳簿 (CORE_PITFALLS_LEDGER)
├── 01_Memory/                                 # 長期記憶與過河狀態快照
├── 01_賽事專區/                               # 各大黑客松賽道實戰目錄 (202610 ~ 202612)
├── 02_模組專區_Level2_CommonModules/          # 通用共接基底模組
├── 03_研發專區/                               # 前沿研發原型與 Showcase Cinema 工場
│
├── 04_功能模組庫_Level2_Modules/              # 全軍核心功能模組庫
│   ├── audit_ledger/                          # 模組審計總帳
│   └── 完成共接/                              # ★ 近期通過 SS 級門禁完成共接主力模組 (20 座)
│       ├── mod_sovereign_apex_learner/        # PG-MOD-103 記憶➔權重 3 層閉環 + Local LoRA + ATV ASDL 樣本
│       ├── mod_lowvram_anime_pipeline/        # PG-MOD-104 低配零成本動畫三步管線
│       ├── mod_controller_operation_deck/     # ATV ASDL 限速控制器 (ATV-ASDL-CTRL) 操作圖解引擎
│       ├── mod_controller_schedule_deck/      # 控制器排程與狀態圖解引擎
│       ├── mod_agent_3d_67js/                 # PG-MOD-92 67js WebGL2 / OpenUSD 3D 展示引擎
│       ├── mod_ai_hallucination_guard_ss/     # PG-MOD-88 零 LLM 確定性幻覺防線
│       ├── mod_proof_distiller_tcb_gate/      # PG-MOD-87 TCB 證明蒸餾與型別契約門禁
│       ├── mod_factpulse_evidence/            # PG-MOD-91 多源證據挖掘與混沌驗證
│       ├── mod_verifivault_wasm/              # PG-MOD-90 26KB Rust+WASM 瀏覽器隱私沙盒
│       └── ... (其餘共接完成模組)
│
├── 06_終端控制台_Level4_CLI/                  # 終端戰情與 CLI 工具入口
├── 08_AuditReceipts/                          # SHA-256 WORM 不可篡改審計憑證庫
├── 09_統帥上班實務工程作業工作室_Sovereign_Engineering_Studio/  # 車規實務專案 (911745 / 911976 / ASDL)
├── mirror_sandbox/                            # Rule 213/215 隔離運算沙盒與 _quarantine_debug
├── scripts/                                   # 鏡射沙盒管線、過河稽核 (cross_river_zdr_audit.py)
└── tools/                                     # 基礎設施工具與 MCU/CAN 橋接器
```
