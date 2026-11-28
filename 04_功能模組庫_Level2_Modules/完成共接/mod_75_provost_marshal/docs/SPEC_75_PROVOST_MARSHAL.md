# PHANToM Grid :: MOD_75_PROVOST_MARSHAL 白皮書
> **模組代號**：`MOD_75_PROVOST_MARSHAL`  
> **模組全稱**：PHANToM Grid Provost Marshal & Hollywood Cine-Standard Hard Gate Auditor（憲兵糾察隊暨好萊塢影視工程硬門禁模組）  
> **主責單位**：指揮所海關總署 ✕ 第三辦公室 (小馬指揮官 ✕ 先鋒官小開)  
> **防護等級**：ASIL-D 形式化驗證門禁 / 50GB 顯存硬熔斷 / 2-Pass ZDR (0xAA->0x00) 物理清零

---

## 一、 模組定位與戰略立憲背景

在傳統極限研發或商業競賽中，文件破損、格式混亂、字級失控、展示影片像大學生期末簡報錄影，根本原因在於缺乏一套具備法律效力的「最高審查憲章」。
`MOD_75_PROVOST_MARSHAL` 作為全軍最高憲兵執法中樞，全面承載兩大核心法典：
1. **《文書天卷》最高法典 (`SOVEREIGN_SCRIPTURE_OF_DOCS.md`)**：管死全域排版、Mermaid 閉合、表格管道符剛性對齊與代碼指針實體存在。
2. **《好萊塢影視工程標準》(`HOLLYWOOD_CINE_SPEC.md`)**：管死 4 分鐘三幕式特種作戰分鏡、80% Title Safe 安全框、下三分動態字模與 -14 LUFS 廣播級聲音工程。

---

## 二、 系統總體架構拓撲

```mermaid
graph TD
    RawArtifacts([專案全域產物: MD文檔 / 代碼 / 影視分鏡 / 字幕 / 音訊]) --> IngressGate[Phase 1: Ingress 憲兵哨口]

    subgraph MOD_75_PROVOST_ENGINE [MOD_75 憲兵糾察與影視工程核心中樞]
        IngressGate --> DualStreamRouter{雙軌審計路由器}
        
        subgraph Stream_A [軌道一：文書天卷硬稽核流]
            DualStreamRouter -->|文件/代碼| FileExistence[檔案實體與 >500字 殭屍防衛]
            FileExistence --> ASTLinter[Markdown / Mermaid 語法編譯]
            ASTLinter --> TableAligner[表格垂直管道符 | 剛性對齊]
            TableAligner --> PointerCrossCheck[代碼指針與路徑 100% 存在校驗]
        end

        subgraph Stream_B [軌道二：好萊塢影視工程流]
            DualStreamRouter -->|分鏡/視聽| CineTimeline[好萊塢三幕式分鏡節奏鎖死]
            CineTimeline --> SafeTitleZone[Title Safe 80% / Action Safe 90% 框]
            SafeTitleZone --> TypographyKernel[動態字模: 兩行上限/黃金留白/無襯線]
            TypographyKernel --> AudioGovernor[音訊響度 -14 LUFS / 峰值 -1 dBTP 限制]
        end

        PointerCrossCheck --> HardGate{憲兵四大門禁裁決核}
        AudioGovernor --> HardGate
    end

    HardGate -->|100% 合規| GreenLight[Phase 4: 簽發 PG-RECEIPT-PROVOST 固化金鑰]
    HardGate -->|違規任意項| HardEstop[ASIL-D 硬中斷 E-STOP & 列印違規行號與音畫座標]
```

---

## 三、 全生命週期時序互動流向

```mermaid
sequenceDiagram
    autonumber
    participant CICD as CI/CD 流程 / 本機 Git Hook
    participant Runner as 軌道 A: 憲兵狀態機 (ProvostRunner)
    participant Linter as 軌道 B: 文書天卷稽核核 (ScriptureLinter)
    participant Cine as 軌道 B: 好萊塢導演核 (CineDirector)
    participant Gate as 零容忍硬門禁 (ProvostHardGate)

    CICD->>Runner: execute_audit_pipeline(target_dir)
    Runner->>Runner: _phase1_ingress() 盤點所有 .md, .py, .mp4, .srt 檔案清單
    Runner->>Linter: _phase2_staging() 啟動《文書天卷》語法樹解析
    Linter->>Gate: 回傳文檔字數、表格排版與路徑指針狀態
    Runner->>Cine: _phase3_compute() 啟動好萊塢分鏡、音軌與字模分析
    Cine->>Gate: 回傳三幕式節奏、字幕安全框與 -14 LUFS 響度指標
    alt 全數門禁 100% 達標
        Gate-->>Runner: PROVOST_ALL_CLEAR
        Runner->>CICD: _phase4_governance() 簽發最高審計收執，放行提交
    else 任一排版破損 / 影音越界 / 檔案缺失
        Gate-->>Runner: HARD_INTERRUPT (違規詳情)
        Runner->>CICD: 拋出例外，物理阻斷 Commit / Deploy！
    end
```

---

## 四、 狀態轉移與安全邊界

```mermaid
stateDiagram-v2
    [*] --> INGRESS_SCANNING : 觸發稽核巡邏
    INGRESS_SCANNING --> SCRIPTURE_INSPECTION : 檔案清單就緒
    
    state SCRIPTURE_INSPECTION {
        [*] --> Empty_Check : 檢查是否為 0-byte 或 <500 字殭屍檔
        Empty_Check --> Mermaid_Compile : 驗證圖表語法
        Mermaid_Compile --> Table_Grid_Lock : 驗收表格管道符排版
        Table_Grid_Lock --> Pointer_Resolution : 驗證代碼指針實體
    }

    SCRIPTURE_INSPECTION --> HOLLYWOOD_CINE_INSPECTION : 文書審查過關
    
    state HOLLYWOOD_CINE_INSPECTION {
        [*] --> Act_Structure : 驗收三幕式時序 (Hook -> Demo -> Biz -> Tech)
        Act_Structure --> Safe_Margins : 檢查下三分字幕是否超出安全框
        Safe_Margins --> Audio_Normalization : 檢查背景音樂與旁白 -14 LUFS
    }

    HOLLYWOOD_CINE_INSPECTION --> HARD_ESTOP : 發現任何破版、語法死穴或音畫超標
    HARD_ESTOP --> [*] : 中斷終端並印出除錯坐標

    HOLLYWOOD_CINE_INSPECTION --> PROVOST_SEALED : 文武雙全，全項滿分通過
    PROVOST_SEALED --> [*] : 永久固化收執
```

---

## 五、 四圖一表檔案對應矩陣

- **圖一：系統總體拓撲**：`01_system_topology.mmd`
- **圖二：生命週期時序**：`02_lifecycle_sequence.mmd`
- **圖三：狀態移轉圖**：`03_state_transition.mmd`
- **圖四：安全邊界圖**：`04_safety_boundaries.mmd`
- **表一：防禦矩陣表**：`TABLE_01_DEFENSE_MATRIX.md`
- **實體入口代碼指針**：`src/runner.py`
