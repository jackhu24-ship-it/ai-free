# FCC 圖形工作台：四圖一表主架構藍圖（DOJO 2.0）

## 結論先行（BLUF）

VS Code 圖形工作台是 DOJO 2.0 裡的新模組外殼：統帥只下標題與方向，AI（Claude Code／fcc）寫程式產出 zip 回流，統帥在圖形介面驗收，AntiGravity／OpenCode 正式落地。開發階段才用攝像頭與麥克風（沿用七吋戰情室雙感儀），開發完成後全部改用 UI 監管數據；生命週期六階為開發 → SIL → 燒錄 → HIL 監讀 → DEBUG → 調參數，循環回到開發。模型選單全上架，以 🔴未審／🟢審過／🟠待重審顏色標示審核狀態；回流記錄正本在 CLAUDE.md §6，以 RB 編號＋zip SHA-256 與 handoff.md 對帳搭接。

**喚醒關鍵語**：統帥說「**開FCC圖形介面**」→ 開啟本目錄 `fcc_visual_config.html` 圖形頁面；說「**開FCC圖形介面全套**」→ 連同 VS Code `phantom_visual.code-workspace` 工作台一併開啟。

## 圖一：系統總體拓撲圖（graph TD）

```mermaid
graph TD
    CMD["統帥\n下標題與方向 / 驗收放行"]
    VS["VS Code 圖形工作台\nphantom_visual.code-workspace\nDOJO 2.0 主工作區"]
    Q["PHANTOM_QUEUE.md\n審核佇列 + Mermaid 看板"]
    CL["CLAUDE.md\n交辦守則 §1-5 + 回流記錄 §6（RB正本）"]
    MAKER["Maker：Claude Code / fcc\nWSL fcc-lab 格內 11 agents"]
    ZIP["_phantom_review/\n_external / _internal\n新模組 zip 回流（不解壓審核）"]
    DUAL["雙平台裁決方\nAntigravity + OpenCode\n正式落地 / 清 .bak"]
    LIB["Level 2 模組庫（G槽）\n正式模組 SSOT"]
    MODEL["模型選單與顏色狀態\n🟢審過 / 🔴未審 / 🟠待重審"]
    SIL["SIL 位置\n模擬執行 + UI 數據監管"]
    FLASH["燒錄（預留轉接）\n腳位固定 / 晶片型號可換"]
    CHIP["控制板晶片\n程式本體保留燒錄執行"]
    HIL["HIL 位置\n唯讀監讀控制板數據"]
    HAND["handoff.md\n雙平台內部交接 SSOT\n引用同一 RB 編號對帳"]

    CMD -->|下標題方向| VS
    VS --> CL
    VS --> Q
    VS --> MAKER
    MAKER -->|產出 zip 回流| ZIP
    ZIP -->|登錄 RB 記錄| CL
    CMD -->|圖形介面驗收勾 x| Q
    Q -->|待落地交辦| DUAL
    DUAL -->|dry-run + SHA 複驗落地| LIB
    DUAL --> HAND
    MODEL --> MAKER
    SIL -->|測過轉綠回寫狀態| MODEL
    LIB -->|定版編譯 binary| FLASH
    FLASH --> CHIP
    CHIP -->|CAN / 遙測數據| HIL
    HIL -->|證據回寫同一 RB| CL
```

## 圖二：全生命週期時序圖（sequenceDiagram，編號步驟）

```mermaid
sequenceDiagram
    participant C as 統帥
    participant V as VS Code 工作台
    participant M as Maker (Claude/fcc)
    participant D as 雙平台 (Antigravity/OpenCode)
    participant H as SIL/HIL 台架
    C->>V: 1. 下標題與方向（開發期可用麥克風語音+攝像頭判讀）
    V->>M: 2. CLAUDE.md 交辦守則授權範圍內派工
    M->>M: 3. 寫程式並自測，產出 zip
    M->>V: 4. zip 回流 + CLAUDE.md 新增 RB 記錄（待驗）
    C->>V: 5. 看壓縮包清單驗收（不用解壓）
    alt 驗收不通過
        C->>M: 退回修正（重新壓 zip 新版）
    else 驗收通過勾 x
        V->>D: 6. 待落地交辦（CLAUDE.md 記錄 + handoff 引用同一 RB）
        D->>D: 7. 開工對帳 RB/SHA，dry-run 預覽
        D->>H: 8. SIL 模擬測 → 燒錄 → HIL 監讀
        H-->>D: 9. 數據證據（異常轉 DEBUG / 數值轉調參數）
        D->>D: 10. 複驗通過正式落地，CLAUDE.md 與佇列改已落地
    end
```

## 圖三：狀態轉移圖（stateDiagram-v2）

```mermaid
stateDiagram-v2
    [*] --> 已回流待驗: Maker 壓 zip 登錄 RB
    已回流待驗 --> 已驗收待落地交辦: 統帥圖形介面驗收通過勾 x
    已回流待驗 --> 已退回: 驗收不通過
    已退回 --> 已回流待驗: Maker 修正重新壓 zip
    已驗收待落地交辦 --> 已落地: 雙平台複驗 SHA 後落地
    已落地 --> [*]

    state "模型審核狀態" as M {
        [*] --> 未審紅: 新模型上架
        未審紅 --> 審核過綠: SIL/HIL 實測通過
        未審紅 --> 待重審橙: 第一次未過
        待重審橙 --> 審核過綠: 重測通過
        待重審橙 --> 待重審橙: 再測未過（記錄原因）
    }
```

## 圖四：安全邊界、熔斷與清零圖（graph LR）

```mermaid
graph LR
    WREQ["Maker 產出或執行請求"]
    SCOPE{"範圍檢查<br/>僅 _phantom_review 可寫"}
    ALLOW["草稿允許區<br/>zip 回流 + 測試證據"]
    DENY["紅區攔截<br/>模組庫直寫 / 自改核准狀態"]
    VCODE{"VS Code 環境守門<br/>VSCODE_PID 偵測"}
    HANDOFF["交辦待落地<br/>等雙平台開工執行"]
    LANDOK["雙平台落地<br/>dry-run + SHA 複驗"]
    BAK["覆蓋前 .bak 備份<br/>確認正常才清理"]
    HILG{"HIL 准入<br/>僅 🟢 綠色模型 + 唯讀監讀"}
    AV{"AV 迴路<br/>僅開發階段開攝像頭麥克風"}
    CLOUD{"機敏資料<br/>禁止送雲端模型"}
    WORM["RB 記錄 + SHA-256 憑證<br/>CLAUDE.md 與 handoff 對帳"]

    WREQ --> SCOPE
    SCOPE -->|範圍內| ALLOW
    SCOPE -->|越界| DENY
    ALLOW --> VCODE
    VCODE -->|未授權環境| HANDOFF
    VCODE -->|雙平台/統帥授權| LANDOK
    LANDOK --> BAK
    ALLOW --> HILG
    HILG -->|綠燈 RELAY 唯讀| WORM
    AV -->|開發期| ALLOW
    AV -->|開發後| DENY
    CLOUD -->|機敏| DENY
    BAK --> WORM
```

## 表一：防禦矩陣（Defense Matrix）

| 階段 | 資源規格（凍結來源） | 致命失效模式 | 硬門禁（裁決方持有） | 修正策略 |
| :--- | :--- | :--- | :--- | :--- |
| 開發（僅此階用攝像頭／麥克風） | CLAUDE.md §1-6、七吋戰情室雙感儀、fcc 格內 agents | Maker 越界直寫模組庫、自改核准狀態、語音誤觸派錯工 | 路徑白名單；RB 記錄 append-only；maker 禁改狀態 | 攔截越界產出；退回重做並留稽核記錄 |
| SIL 模擬測 | 模擬器、同版 binary/原始碼、模型選單顏色狀態 | 假 PASS、模型未審就當正式證據 | exit 0 不算通過，查產出內容與雜湊；紅燈模型只准測不能當證據定版 | 改橙待重審；修正迭代後再測 |
| 燒錄（預留轉接） | 固定腳位、晶片型號選單、定版 binary SHA | 燒錯晶片型號、燒錯版、假裝燒成功 | 二次確認 SHA+型號；readback 複驗一致才亮燈 | 失敗停燒保留 log；換型號只換轉接設定 |
| HIL 監讀 | 控制板實體、CAN/USBCAN、HIL 設定選單 | AI 直接控制設備、未審模型上台架、機敏數據出雲端 | 僅 🟢 綠色可選；數據唯讀監看；控制需統帥/雙平台放行 | 降回唯讀監看；異常轉 DEBUG 工單 |
| DEBUG 診斷 | HIL log 回放、比對表、晶片探針、binary SHA 版次 | 對錯版除錯、探針誤操作 | 先確認燒錄版次 SHA；實體探針由人在場執行 | 回開發修正後整段重測，不局部跳階 |
| 調參數 | 參數表（範圍/單位）、參數組版號、上一組回復點 | 超限寫入、無紀錄亂改參數、改完沒複驗 | 範圍 clamp；每次變更記舊值新值與證據；AI 只建議、統帥確認 | 一鍵回復上一組；參數組與 RB record 綁版 |
| 落地收尾 | PHANTOM_QUEUE、sync_phantom_land.py、handoff 對帳 | zip 審核未過就落地、漏登錄遺失、.bak 誤清 | [x] 且未落地才搬；SHA 全符才移來源；雙平台更新 CLAUDE.md 與佇列 | 保留來源待查；對帳差異報備不默默略過 |

## 檔案索引表（查閱用）

| 關鍵字 | 檔案 | 位置 |
| :--- | :--- | :--- |
| 交辦守則、授權邊界、回流記錄正本 | `CLAUDE.md` | DOJO 根目錄 §1-6 |
| 佇列、待審、放行、落地目標 | `PHANTOM_QUEUE.md` | DOJO 根目錄 |
| VS Code 四區、Tasks、模式按鈕 | `phantom_visual.code-workspace` | DOJO 根目錄 |
| 落地腳本、dry-run、SHA、清 .bak | `tools/sync_phantom_land.py` | DOJO 根目錄 tools/ |
| [19] 啟動工作台 | `bat/phantom_land.bat`、`dojo_master.py` [19] | DOJO 根目錄 bat/、主選單 |
| 圖形草圖（瀏覽器看板） | `fcc_visual_config.html` | DOJO 根目錄 |
| 模型顏色、審核狀態 | 本文件 圖三＋下方模型選單小節 | 本文件 |
| 六階段、SIL、HIL、DEBUG、調參數 | 本文件 圖二＋表一 | 本文件 |
| 雙平台交接對帳 | `handoff.md`（引用同一 RB 編號） | 母艦根目錄 |
| 燒錄預留、腳位固定 | 本文件 圖四＋`fcc_visual_config.html` 燒錄預留區 | 本文件／草圖 |
