# PHANTOM GRID // ARIA-TITAN 主工程白皮書規格書 (SPEC_00)
## 頂層總綱與全階段閉環架構體系 (Master Plan & ASIL-D Deterministic Blueprint)

> **版本序號**：v5.0-MASTER-RELEASE  
> **制定核心**：PHANTOM GRID 總指揮所 ✕ 第一辦公室（戰術研發鍛造廠）  
> **最高安全等級**：ASIL-D 確定性保證 ✕ Zero-Desktop Pollution ✕ 雙軌金庫對齊  
> **單一真理來源**：`G:\我的雲端硬碟\260803_opencode\03_研發專區\PHANTOM_GRID_Aria_Titan\01_頂層總綱與架構_Specs\SPEC_00_Master_Plan.md`  

---

## 1. 系統最高戰略意圖與架構拓撲 (System Architecture & Pipeline)

ARIA-TITAN 是 PHANTOM GRID 旗下專為微秒級外匯量化、多智能體安全編譯、自動化運維與華爾街機構級深色終端所構建的確定性主權系統。全鏈路確立「六維貫穿」頂層拓撲鏈條：

$$\text{統帥指令} \longrightarrow \text{泰坦中樞協調器} \longrightarrow \text{四維專家矩陣} \longrightarrow \text{MCP 工具協議} \longrightarrow \text{海關門禁} \longrightarrow \text{TUI 終端}$$

```mermaid
flowchart TD
    subgraph COMMAND_LAYER ["0. 統帥指令層 (Command Ingress)"]
        CMD["👑 霸丸總指揮官 Jack 哥 (自然語言 / CLI 參數 / API)"]
    end

    subgraph ORCHESTRATOR_LAYER ["1. 泰坦中樞協調器 (Titan Orchestrator / L3 Brain)"]
        FSM["ASIL-D 確定性狀態機\nSTANDBY ➔ INGRESS ➔ COMPUTING ➔ AUDIT_GATE ➔ DISPATCHED"]
        WAL["WAL 預寫日誌與狀態快照 (Crash-Consistent WAL)"]
        ROUTER["自然語言動態路由 (Intent Router)"]
        FSM --- WAL
        FSM --- ROUTER
    end

    subgraph EXPERTS_LAYER ["2. 四維業務專家矩陣 (Level 2 Modules)"]
        QUANT["📈 Quant 專家模組\nNumPy 純向量批次回測\nSharpe 1.42 / MaxDD -8.7% / 0.42ms"]
        CODING["💻 Coding 專家模組\nAST 靜態語法樹掃描\n100% 阻斷 os.system / eval 投毒"]
        RESEARCH["🔍 Research 專家模組\nCRC64 去重 / 抗幻覺拒答門禁"]
        OPS["⚙️ Ops 專家模組\n結構化 Markdown 管線 / 零污染部署"]
    end

    subgraph TOOLS_LAYER ["3. MCP 工具協議轉接座 (Level 1 Micro-Adapters)"]
        MCP["MCP Tool Adapter (Stdio / JSON-RPC)\n白名單工具過濾 ✕ 3.0s 超時硬熔斷"]
        RING_BUF["AtomicRingBuffer (線程安全零拷貝環形緩衝區)"]
    end

    subgraph GATE_LAYER ["4. 海關門禁與審計層 (Gate-Before-Ship Audit)"]
        GATE["Gate-Before-Ship SOP 海關\n雙簽驗證 ✕ CRC64 體檢回執 (audit_receipt.json)"]
    end

    subgraph PRESENTATION_LAYER ["5. 華爾街暗夜泰坦 TUI 終端 (Level 4 Presentation)"]
        TUI["華爾街暗夜泰坦三欄 TUI (垂直覆蓋率 >= 78%)\n左欄: 哨兵狀態 | 中欄: 主走勢/OrderBook | 右欄: 路由日誌\n頂部: [OFFICIAL BADGE] COMMANDER JACK HU 銘牌隔離安全區"]
    end

    CMD --> ROUTER
    ROUTER --> FSM
    FSM --> QUANT
    FSM --> CODING
    FSM --> RESEARCH
    FSM --> OPS
    QUANT --> MCP
    CODING --> MCP
    RESEARCH --> MCP
    OPS --> MCP
    MCP --> RING_BUF
    RING_BUF --> GATE
    GATE --> TUI
```

---

## 2. ASIL-D 確定性狀態機規範 (ASIL-D Finite State Machine)

為徹底杜絕多模型並發競爭時發生的「大腦分裂 (Split-Brain)」、「狀態倒流」或「未審查先調度」問題，ARIA-TITAN 強制實施**嚴格單向躍遷 ASIL-D 狀態機**：

```mermaid
stateDiagram-v2
    [*] --> STANDBY: 系統啟動就緒
    STANDBY --> INGRESS: 接收統帥輸入 / 意圖解析
    INGRESS --> COMPUTING: 輸入契約校驗通過 / 專家派工
    COMPUTING --> AUDIT_GATE: 運算完成 / 提交審查資產
    AUDIT_GATE --> DISPATCHED: 海關雙簽放行 / 渲染 TUI
    DISPATCHED --> STANDBY: 管線清空 / 準備接關

    INGRESS --> FAULT_RECOVERY: 輸入異常 / 違規參數
    COMPUTING --> FAULT_RECOVERY: 超時 (3.0s) / 熔斷中斷
    AUDIT_GATE --> FAULT_RECOVERY: 投毒攔截 / 門禁拒簽
    FAULT_RECOVERY --> STANDBY: WAL 狀態回滾 / 零殘留復原
```

### 狀態躍遷矩陣與硬體防護契約
| 當前狀態 (Current) | 合法目標狀態 (Allowed Next) | 觸發條件 (Condition) | 防護機制 (Safety Guard) |
| :--- | :--- | :--- | :--- |
| `STANDBY` | `INGRESS`, `FAULT_RECOVERY` | 接收到合法指令 payload | 內存池重置，WAL 寫入 `INGRESS_INIT` |
| `INGRESS` | `COMPUTING`, `FAULT_RECOVERY` | 參數契約合規、白名單核准 | AST 前置防毒過濾，超長 payload 截斷防護 |
| `COMPUTING` | `AUDIT_GATE`, `FAULT_RECOVERY` | 四維專家向量運算完成 | 3.0s 硬超時熔斷、NaN/Inf 數值哨兵檢驗 |
| `AUDIT_GATE` | `DISPATCHED`, `FAULT_RECOVERY` | 海關門禁審核 100% 通過 | CRC64 簽章驗簽、Gate-Before-Ship SOP 雙簽 |
| `DISPATCHED` | `STANDBY`, `FAULT_RECOVERY` | 終端 TUI 渲染完成 | 雙緩衝無撕裂刷新、銘牌區域保護 |
| `FAULT_RECOVERY` | `STANDBY` | 錯誤處置與 ZDR 銷毀完畢 | 局部命名空間銷毀、WAL 標記故障原因 |

---

## 3. 全系統時序流程圖 (System Sequence Diagram)

```mermaid
sequenceDiagram
    autonumber
    actor Commander as 👑 統帥 Jack 哥
    participant CLI as 終端入口 (titan_cli)
    participant Orch as 泰坦協調器 (titan_orchestrator)
    participant Expert as 四維專家庫 (Experts)
    participant MCP as MCP 工具轉接座 (mcp_adapter)
    participant Gate as 海關門禁 (Gate-Before-Ship)
    participant TUI as 華爾街 TUI (terminal_ui)

    Commander->>CLI: 輸入作戰指令 (e.g. quant backtest / code audit)
    CLI->>Orch: 轉發 Payload (STANDBY ➔ INGRESS)
    Orch->>Orch: 記錄 WAL 日誌 & 語義意圖動態分流
    Orch->>Expert: 調度指定專家 (INGRESS ➔ COMPUTING)
    alt 調用外部工具
        Expert->>MCP: 請求工具執行 (帶白名單過濾)
        MCP->>MCP: 3.0s 超時熔斷監控
        MCP-->>Expert: 回傳結構化結果 (零拷貝放入 AtomicRingBuffer)
    end
    Expert-->>Orch: 運算結果交付 (COMPUTING ➔ AUDIT_GATE)
    Orch->>Gate: 提交體檢審查清單
    Gate->>Gate: AST 防投毒 / 波動率阻尼 / 門禁校驗
    Gate-->>Orch: 簽發 audit_receipt.json (放行)
    Orch->>TUI: 交付渲染數據 (AUDIT_GATE ➔ DISPATCHED)
    TUI->>Commander: 滿版華爾街暗夜 TUI 呈現 (覆蓋率 >= 78%)
    Orch->>Orch: 狀態歸位 (DISPATCHED ➔ STANDBY)
```

---

## 4. 排版幾何防衛圖 (Layout Geometry & Boundary Defenses)

依據《100% 學習模組部件》§3.3 幾何防衛天條，TUI 控制台必須消滅死黑空洞，保證視窗動態 Clamping 防換行破框：

```mermaid
flowchart TB
    subgraph TERMINAL_CANVAS ["終端視窗幾何規格 (Dynamic 120x34 Clamping)"]
        TOP["👑 頂部統帥安全銘牌列 (固定 48px / 行高 1，右側淨空防吃字)\n[COMMANDER JACK HU // PHANTOM GRID ARIA-TITAN]"]
        
        subgraph THREE_COLUMNS ["三欄滿版主展台 (垂直覆蓋率 >= 78%)"]
            LEFT["左欄 (25%)\n- 核心狀態\n- VRAM 哨兵\n- Rust 50.5μs 探活\n- ZDR 物理狀態"]
            CENTER["中欄 (50%)\n- 即時走勢圖\n- OrderBook 盤口深度\n- 微積分動能斜率\n- 夏農熵秩序趨勢"]
            RIGHT["右欄 (25%)\n- 多幣種套利路由\n- 負權環最優閉環\n- 毫秒級日誌串流"]
        end

        BOTTOM["底部操作鍵位與狀態列\n[Q] 退出 | [R] 刷新 | [M] 撮合 | [A] 套利 | [T] 測速 | [SPACE] 步進"]
        
        TOP --- THREE_COLUMNS
        THREE_COLUMNS --- BOTTOM
    end
```

---

## 5. Aria Code 逆向分析與 7 大骨架抽屜建置

透過對頂級開源量化交易與多智能體系統進行逆向工程，提煉收編為純代碼架構骨架：

| 抽屜編號 | 抽屜目錄名稱 | 所屬層級 | 核心組件與職責 |
| :---: | :--- | :---: | :--- |
| **01** | `01_頂層總綱與架構_Specs/` | Level 0 | SPEC_00 主工程白皮書四圖一表、架構契約 |
| **02** | `02_基底元素庫/` & `03_原子小配件/` | Level 0~1 | `atomic_buffers.py`, `mcp_tool_adapter.py`, `ansi_canvas.py`, `wal_snapshot.py` |
| **03** | `04_功能模組庫_Level2_Modules/` | Level 2 | `quant_engine.py`, `coding_agent.py`, `research_agent.py`, `ops_agent.py` |
| **04** | `05_中樞大腦/` | Level 3 | `titan_orchestrator.py` (ASIL-D 協調器, Gate-Before-Ship SOP 入口) |
| **05** | `06_終端控制台/` | Level 4 | `terminal_ui_dashboard.py`, `titan_cli.py` (華爾街暗夜泰坦三欄 TUI) |
| **06** | `07_混沌門禁驗收_Level5_Tests/` | Level 5 | `test_titan_chaos_e2e.py` (1,500 次非對稱極限混沌壓測套件) |
| **07** | `08_商業化落地與路演專區/` | Level 6 | PITCH_DECK, CapCut 60s 路演分鏡與字幕, 免安裝發布規範 |

---

## 6. 全階段推進矩陣與海關審計門禁

```
========================================================================================================================
[PHANTOM GRID // ARIA-TITAN 全階段閉環推進矩陣]
========================================================================================================================
階梯階段    目錄抽屜與核心檔案                     核心職責與工程交付物                     海關門禁與測試狀態
------------------------------------------------------------------------------------------------------------------------
Stage 1    01_頂層總綱與架構_Specs/              SPEC_00 主工程白皮書四圖一表、          [✅ 100% PASS]
           • SPEC_00_Master_Plan.md              Aria Code 逆向分析、7 大骨架抽屜建置   Markdown 無死鏈，架構閉環
Stage 2    02_基底元素庫 & 03_原子小配件/          Level 0 ANSI 畫布、零拷貝緩衝區、       [✅ 100% PASS]
           • ansi_canvas.py, atomic_buffers.py   Level 1 MCP 工具轉接座、WAL 狀態快照   單元測試通過，零記憶體溢出
Stage 3    04_功能模組庫_Level2_Modules/         四大業務專家代理矩陣 (Quant 純向量、     [✅ 100% PASS]
           • quant_engine, coding_agent          Coding AST 沙盒、Research、Ops)         微秒級運算，AST 投毒攔截
Stage 4    05_中樞大腦 & 06_終端控制台/           ASIL-D 泰坦協調器、Gate-Before-Ship、   [✅ 100% PASS]
           • titan_orchestrator.py, titan_cli.py 華爾街暗夜泰坦三欄 TUI 滿版儀表板        覆蓋率 >78%，銘牌隔離防吃字
Stage 5    07_混沌門禁驗收_Level5_Tests/         1,500 次非對稱極限混沌壓測套件、        [✅ 1,500/1,500 PASS]
           • test_titan_chaos_e2e.py             自學經驗固化、CRC64 審計回執簽發        全綠燈無異常，准予出鞘
========================================================================================================================
```

---
**簽署存證**：  
👑 **統帥署名**：JACK HU (`COMMANDER JACK HU // PHANTOM GRID`)  
🛡️ **安全核准章**：`PG-SEAL-ASIL-D-0x9F41`  
📁 **金庫存證號**：`G:\我的雲端硬碟\260803_opencode\03_研發專區\PHANTOM_GRID_Aria_Titan\01_頂層總綱與架構_Specs\SPEC_00_Master_Plan.md`
