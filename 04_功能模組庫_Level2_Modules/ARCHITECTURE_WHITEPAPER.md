# PHANToM Grid :: 04_功能模組庫 Level 2 頂層架構白皮書 (四圖一表)

> **庫體定級**：`LEVEL-2-SOVEREIGN-OPERATOR`（六大架構主權抽屜制・215 尊神兵共接母庫）
> **庫體規模**：六閣 **215** 模組 ✕ **7,379** 檔 ✕ **275** 份全域技能 ✕ 四本總帳全量登錄
> **驗收成果**：三軸盤查 `BOTH 215/215` ✕ `SKILL-ONLY 0` ✕ `DOJO 215/215` ✕ 斷鏈 849+3 處修復 ✕ 五批殘影 161 目錄清剿零損失 ✕ 大入庫 `6cc3c58`
> **立憲原則**：奉行 `Rule 209` 核心資產防護 ✕ `Rule 122` 四圖一表母版 ✕ 無大腦終極法（大腦只派工單、只收回執）。

---

## 🏛️ 一、六大架構主權領域對齊矩陣 (Six Sovereign Domains)

| 領域編號 | 主權領域板塊 (Domain) | 模組數 / 檔案數 | 職責邊界與實裝特徵 |
| :---: | :--- | :---: | :--- |
| **01** | **`ORCHESTRATOR`**<br>(中樞調度與多代理協同) | **54** / 1,546 | 全軍工單派發、雙軌流管線、Harbor RDMA 異構算橋、swarm 與 Agent 戰情中樞 |
| **02** | **`ZDR_GOVERNANCE`**<br>(零殘留資安與查核門禁) | **30** / 1,368 | 3-Pass DoD ZDR、WORM 審計、幻覺防護 V3、遙測熔斷、MOD_77 ROLE-GATE 哨兵 |
| **03** | **`EDGE_PHYSICS`**<br>(邊緣硬實時與具身物理) | **51** / 1,367 | 1000Hz MuJoCo 物理橋、STM32 HIL、NCNN 視覺串流、回授穩定器、Triton/CUDA 微內核 |
| **04** | **`FACTORY_KNOWLEDGE`**<br>(自學演化與模組工廠) | **23** / 1,232 | 認知演化 MOD-40、rStar MCTS、JEPA 世界模型、自適應語言塑型與睡眠防坑免疫 |
| **05** | **`CAD_DIGITAL_TWIN`**<br>(工程圖面與機構硬體) | **18** / 695 | AutoCAD 線束製圖、KiCad EDA、三軌 CAD 總裝、911976 圖塊 BOM 與數位孿生 |
| **06** | **`HUD_PITCH_PROVOST`**<br>(影視劇院與簡報看板) | **39** / 1,171 | 1440P/4K 視效、ACES 2.0、無頭渲染 V3、七關質檢、奪冠簡報與 7 吋戰情台 |

---

## 🧭 二、四圖一表架構白皮書

### 圖一・系統總體拓撲圖 (`graph TD`)

```mermaid
graph TD
    subgraph SOVEREIGN["最高統帥與指揮鏈"]
        SUPREME["🎖️ 統帥 Jack Hu<br/>頂層定奪與驗收"]
        COMMAND["👩‍💼 小米 Command Post<br/>調度・海關雙簽・WORM 審計"]
    end

    subgraph LEDGERS["四本全域總帳 (SSOT)"]
        MATRIX["comprehensive_module_matrix.yaml<br/>213 模組"]
        ROUTER["intent_alias_router.yaml<br/>55 意圖路由"]
        ACT["global_module_activation.yaml<br/>196 啟用條目"]
        REG["GLOBAL_ELEMENTS_REGISTRY.md<br/>全域元素註冊表"]
    end

    subgraph LIBRARY["04_功能模組庫 Level2 (215 模組 / 7,379 檔)"]
        D01["01 ORCHESTRATOR<br/>54 模組"]
        D02["02 ZDR_GOVERNANCE<br/>30 模組"]
        D03["03 EDGE_PHYSICS<br/>51 模組"]
        D04["04 FACTORY_KNOWLEDGE<br/>23 模組"]
        D05["05 CAD_DIGITAL_TWIN<br/>18 模組"]
        D06["06 HUD_PITCH_PROVOST<br/>39 模組"]
    end

    subgraph SKILLS["技能與百科層"]
        SKILLDIR[".agents/skills/<br/>275 份 SKILL.md"]
        DOJO["PHANTOM_SOVEREIGN_DOJO_2.0<br/>dojo_skills_atlas.html<br/>215/215 全對接"]
    end

    subgraph GOV["治理與驗收"]
        AUDIT["三軸盤查器 audit_global.py<br/>BOTH/SKILL-ONLY/DOJO"]
        GUARD["handoff_guard 雙閘<br/>--check-git / --check-constitution"]
    end

    SUPREME --> COMMAND
    COMMAND -->|"派工單・收回執"| LEDGERS
    MATRIX --> LIBRARY
    ACT -->|"global_skill: true"| SKILLDIR
    ROUTER -->|"觸發語命中"| D01
    ROUTER -->|"觸發語命中"| D02
    ROUTER -->|"觸發語命中"| D03
    ROUTER -->|"觸發語命中"| D04
    ROUTER -->|"觸發語命中"| D05
    ROUTER -->|"觸發語命中"| D06
    SKILLDIR --> DOJO
    DOJO -->|"模組名觸發語"| AUDIT
    AUDIT -->|"全綠回執"| GUARD
    GUARD --> COMMAND
    REG -->|"元素註冊"| LIBRARY
```

---

### 圖二・模組全生命週期時序圖 (`sequenceDiagram`)

```mermaid
sequenceDiagram
    autonumber
    actor Supreme as 統帥 / 中樞
    participant Lib as 功能模組庫 (六閣抽屜)
    participant Ledger as 四本總帳 (matrix/router/act/registry)
    participant Skill as .agents/skills (275)
    participant Dojo as DOJO 百科 (atlas)
    participant Audit as 三軌盤查器
    participant Git as Git 雙閘 (handoff_guard)

    Supreme->>Lib: 1. 新模組落盤 (抽屜制, 完成共接/六閣/<ID>)
    Lib->>Ledger: 2. 四本總帳登錄 (鍵後插入 + yaml.safe_load 斷言)
    Ledger-->>Lib: 回歸通過 (只增不減, 0 deletions)
    Lib->>Skill: 3. 全域技能 SKILL.md 產出 (trigger_phrases)
    Skill->>Dojo: 4. CURATED 對接 + 重建 atlas HTML
    Dojo-->>Skill: 215/215 模組名全命中

    Supreme->>Audit: 5. 三軸盤查 (盤查日)
    Audit->>Ledger: 讀四總帳 → 交叉比對
    Audit->>Skill: 掃 275 技能 → 比對 module_id
    Audit->>Dojo: 比對 atlas 收錄
    Audit-->>Supreme: BOTH 215 / SKILL-ONLY 0 / DOJO 215/215

    alt 斷鏈偵測 (broken flat-path)
        Audit->>Lib: 停靠路徑不存在
        Audit-->>Supreme: 斷鏈清單 → 修復器 apply
        Lib->>Ledger: 路徑回填 (849+3 處)
    end

    Supreme->>Git: 6. 收工過河 (雙閘預檢)
    Git->>Git: --check-git + --check-constitution
    Git-->>Supreme: 兩閘 PASS → 一次大入庫 commit
    Git-->>Supreme: 6cc3c58 (R5116/A860/D181, 零新增 blob)
```

---

### 圖三・模組動態狀態與自癒轉移圖 (`stateDiagram-v2`)

```mermaid
stateDiagram-v2
    [*] --> SCRATCH: 新模組誕生 (沙盒/工作樹)

    SCRATCH --> SKILL_ONLY: 只有技能、四本總帳未登錄
    SKILL_ONLY --> BOTH: 補登錄 (鍵後插入 + 回歸斷言)
    BOTH --> DOCKED: DOJO CURATED 對接 + 重建百科

    DOCKED --> BROKEN_REF: 搬移/改名造成斷鏈
    BROKEN_REF --> BOTH: 斷鏈修復器 (849+3 處, 路徑回填)
    BROKEN_REF --> GHOST: 實體不存在 (幽靈條目)
    GHOST --> [*]: 待統帥裁示除帳

    BOTH --> FLAT_RESIDUE: 殘影留在庫外/根目
    FLAT_RESIDUE --> DOCKED: 五批清剿 (161 目錄, 683 檔回填)

    DOCKED --> STRESSED: 二軌壓測 (路由軌 + 總帳軌)
    STRESSED --> BLACKBOX: 黑盒驗收 (輸入→輸出契約)
    BLACKBOX --> SEALED: 全綠封箱
    SEALED --> [*]: 過河 commit + handoff 章節存證

    note right of SKILL_ONLY
        盤查基線: SKILL-ONLY 4 → 0
    end note
    note right of GHOST
        現存幽靈 4 筆:
        PG-MOD-42 / statutory_lookback
        controller_operation / controller_schedule
    end note
    note right of FLAT_RESIDUE
        根目模組殘留 11 → 0
        庫外殘影 161 → 0
    end note
```

---

### 圖四・安全邊界與多層防禦隔離圖 (`graph LR`)

```mermaid
graph LR
    subgraph L1["L1: 核心資產禁區 (Rule 209)"]
        FORBID1["00_👑 霸丸專用特區"]
        FORBID2["00_Command_HQ"]
        FORBID3["00_System"]
        CONSTITUTION["憲法四件套<br/>AGENTS*.md / handoff.md / pitfalls.md"]
    end

    subgraph L2["L2: 沙盒與模組隔離"]
        DRAWER["抽屜制隔離<br/>完成共接/六閣/<ID>/"]
        SANDBOX["C: mirror_sandbox<br/>(編譯/重活專用)"]
        NO_ROOT["根目零全域清洗<br/>僅限子目錄作業"]
    end

    subgraph L3["L3: Git 與入庫防禦"]
        GUARD1["handoff_guard --check-git<br/>章節零遺失"]
        GUARD2["handoff_guard --check-constitution<br/>10 憲法標記"]
        TREEGATE["大檔樹閘 >100MB<br/>R100 同 blob 判定"]
        STALE["index.lock 死鎖清除<br/>0B/無持有者才動"]
    end

    subgraph L4["L4: 環境與硬體紅線"]
        FUSE["VRAM 硬熔斷 < 50GB"]
        ZDR["3-Pass ZDR 殘留 0.00 MB"]
        NOCLOUD["Rule 257<br/>G: 禁 cargo/npm 編譯"]
        PAID["Rule 273<br/>PAID_CLOUD = TRIPPED"]
    end

    subgraph Fallback["L5: Fallback 備援軌"]
        DRIVEFS["DriveFS 故障 →<br/>重啟 GoogleDriveFS 行程"]
        MIRROR["G: git 重活 →<br/>C: pg_git 鏡像"]
        BACKUP["總帳寫前備份 →<br/>ledger_backup_YYYYMMDD"]
    end

    L1 -->|"未授權禁寫"| L2
    L2 -->|"雙閘全綠"| L3
    L3 -->|"入庫成功"| L4
    L4 -.->|"故障時切換"| Fallback
    Fallback -.->|"恢復後回歸"| L3
```

---

### 表一・全階段資源調配臨界邊界與 Fallback 防禦矩陣

| 階段 (Phase) | 資源 / 臨界邊界 | 正常路徑 (Nominal) | 觸發條件 | Fallback 防禦動作 | 狀態 |
| :--- | :--- | :--- | :--- | :--- | :---: |
| **Ingress**<br/>入庫與搬移 | 單檔 > 100 MB；目錄數 > 1,000 | 全量 `git add` → 一次 commit | 樹閘攔到大檔 | 查 HEAD 同 blob → `R100` 判定不增重，否則擋下呈裁 | **PASS** |
| **Ingress**<br/>殘影清剿 | 來源檔 ≠ 目標檔 | 比對後刪除 + manifest JSON | 內容不同 | 先回填再刪除（683 檔回填零損失） | **PASS** |
| **Staging**<br/>總帳登錄 | YAML 解析失敗；鍵衝突 | `yaml.safe_load` + 鍵後插入 | 冒號/縮排地雷 | 寫前備份 → 修復引號/縮排 → 集合級回歸（只增不減） | **PASS** |
| **Staging**<br/>totals 一致性 | `totals == len(modules)` | 六個計數器同步 bump | 計數漂移 | 斷言中止 + 從備份還原 | **PASS** |
| **Compute**<br/>路由觸發 | 觸發語命中率 < 100% | router 55 路由 → 模組命中 | 誤報/漏報 | 二軌壓測（2,000 請求）+ 黑盒負例驗證 | **PASS** |
| **Compute**<br/>DOJO 對接 | 百科收錄 < 215 | CURATED 對接 + 重建 atlas | 模組名未入 HTML | 補錄觸發語含字面模組名 → 重建 → 複審 | **PASS** |
| **Compute**<br/>斷鏈偵測 | 停靠路徑不存在 | 審計器正則掃四總帳+275 技能 | 幽靈條目 | 可修者回填路徑；幽靈者呈裁除帳（現存 4 筆） | **4 幽靈待裁** |
| **Governance**<br/>過河閘 | 章節遺失 / 憲法標記缺 | `handoff_guard` 雙閘 → commit | 任一閘紅 | 禁止 commit，先修復聯集 | **PASS** |
| **Governance**<br/>index.lock | lock 存在 | 無鎖直接寫入 | 殘留死鎖（0B・無持有者） | 確認無 git 行程後清除；有持有者則中止 | **PASS** |
| **Governance**<br/>DriveFS 環境 | G: 讀取 `Incorrect function` | DriveFS 正常串流 | 驅動楔死 | 殺 `GoogleDriveFS` 行程重生（統帥裁示）→ 復活驗證 | **PASS** |
| **Governance**<br/>G: 端重 I/O | 並行大批讀寫 | 讀寫走 G:、git 重活走 C: 鏡像 | DriveFS 抖動 | 端點切換 C:\Users\user\pg_git | **STANDING** |

---

## ✅ 三、驗收成果總帳 (Acceptance Ledger)

| 指標 | 修復前 | 修復後 | 證據 |
| :--- | :---: | :---: | :--- |
| 全域設定 ✕ 技能 BOTH | 211/215 | **215/215** | `audit_global.py` |
| SKILL-ONLY（路由不到） | 4 | **0** | 四總帳補登錄 `+3 matrix / +4 router / +4 activation / +3 registry` |
| DOJO 百科對接 | 186/215 | **215/215** | CURATED `+25` 筆、atlas 132 KB 重建 |
| 斷鏈引用 | 159 模組 | **4 幽靈待裁** | 修復 849+3 處；餘 PG-MOD-42 / statutory_lookback / controller ×2 |
| 根目模組殘留 | 11 | **0** | MOD_77 → 02_ZDR |
| 庫外殘影 | 161 目錄 | **0** | 五批清剿、683 檔回填、manifest JSON 存證 |
| git 大入庫 | 4,908 D 懸空 | **`6cc3c58`** | R5116 / A860 / D181 / M17，雙閘＋大檔閘全綠 |

---

*PHANToM Grid :: Level-2 Module Library Top-Level Whitepaper (四圖一表) :: 2026-12-11 :: Rule 122 母版合規*
