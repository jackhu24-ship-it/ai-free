# PHANToM Grid :: 全域 Level 2 模組白皮書「四圖一表」與標準 7 大抽屜規範手冊
> **立憲版本**：`v3.0.0-SOVEREIGN-SSOT`  
> **最高立憲統帥**：🎖️ Jack Hu (霸丸哥) ✕ 指揮官小米  
> **母庫真理源依據**：《100%學習模組部件》✕ §3.4.38 白皮書四圖一表無損完整落盤天條 ✕ LAW-ENG-09 母庫真身轉移律  

---

## 🏛️ 一、四圖一表標準定義（Spec-First 先行規範）

凡 PHANToM Grid 技術規格白皮書（`SPEC_XX.md`）落盤，必須 100% 包含完整「四圖一表」，嚴禁任何閹割版或省略版：

| 項目編號 | 名稱與核心語法 | 核心涵蓋內容與工程規範 | 範例圖表類型 |
| :---: | :--- | :--- | :---: |
| **圖一** | **系統總體架構與拓撲圖**<br>`graph TD` | 描繪從 Ingress 輸入校驗、Phase 1~4 流水線、雙軌算子到 OutputSink 與 ZDR 銷毀的總體拓撲與依賴關係。 | 拓撲圖 (Mermaid) |
| **圖二** | **全生命週期時序圖**<br>`sequenceDiagram` | 標註步驟序號（`autonumber`），定義最高統帥/AI 大腦、算子核心、記憶體緩衝區與 WORM 審計庫之間的非同步調用與時間戳生命週期。 | 時序圖 (Mermaid) |
| **圖三** | **動態數值與阻尼狀態圖**<br>`stateDiagram-v2` | 描述系統自初始化、參數鎖定、核心運算、異常檢測（1.35x 剛性幾何/帶寬阻尼介入）到 ZDR 清零的狀態轉移條件。 | 狀態圖 (Mermaid) |
| **圖四** | **安全邊界、顯存熔斷與排版隔離圖**<br>`graph LR` | 刻劃系統資源限制（如 VRAM 警戒線、延遲閾值、合約校驗）、硬熔斷器（Circuit Breaker / E-STOP）與 2-Pass ZDR 清零邏輯。 | 邊界熔斷圖 (Mermaid) |
| **表一** | **系統資源調配、臨界邊界與防禦矩陣表**<br>`TABLE_01_DEFENSE_MATRIX.md` | 橫跨 Phase 1（Ingress）、Phase 2（Staging）、Phase 3（Compute）、Phase 4（Governance），列出算子規格、致命失效模式、硬門禁標準與阻尼修正策略。 | Markdown 矩陣表 |

---

## 🗂️ 二、標準模組抽屜檔案結構（Sovereign Module Directory Tree）

所有全域 Level 2 授權功能模組均採用標準 7 大實體抽屜拓撲結構，確保無懸空指標並相容國際賽事標準：

```plaintext
<module_root_directory>/
├── docs/
│   ├── SPEC_XX_MODULE_NAME.md              # 滿血四圖一表白皮書 (Full Sovereign Whitepaper)
│   └── TABLE_01_DEFENSE_MATRIX.md          # 資源調配、臨界邊界與防禦矩陣表 (表一)
├── diagrams/
│   ├── 01_system_topology.mmd              # 圖一：系統總體拓撲圖 (Mermaid)
│   ├── 02_lifecycle_sequence.mmd           # 圖二：全生命週期時序圖 (Mermaid)
│   ├── 03_state_transition.mmd             # 圖三：動態數值與阻尼狀態圖 (Mermaid)
│   └── 04_safety_boundaries.mmd            # 圖四：安全邊界與顯存熔斷圖 (Mermaid)
├── config/
│   └── task_spec.yaml                      # 任務與執行環境邊界規格宣告 (Schema v1.0)
├── configs/
│   └── [domain_spec].json                  # 專案/硬體特定規格設定 (如 pcb_spec.json, harness_spec.json)
├── src/
│   ├── __init__.py
│   ├── runner.py                           # 軌道 A：外殼狀態機與全階段編排器 (Outer State Machine)
│   ├── engine/
│   │   ├── __init__.py
│   │   └── core_operator.py                # 軌道 B：核心計算引擎與領域算子
│   └── kernels/
│       ├── __init__.py
│       └── hard_gate_kernel.py             # 零容忍硬熔斷與阻尼核心算子
├── tests/
│   ├── __init__.py
│   ├── test_closure.py                     # 第三動：四大門禁原子閉環驗收腳本
│   └── run_test_task.py                    # 第四動：雙場景連續黑盒壓測執行器
└── assets/
    ├── cover_image.png                     # Rule 65: 官方 16:9 封面佔位圖 (1280x720)
    └── audit_receipts/
        └── .gitkeep                        # 不可篡改 WORM 審計收執保險庫
```

---

## 🧭 三、實體路徑雙軌定位規範 (LAW-ENG-09)

1. **本地沙盒作業路徑**：
   - `C:\Users\User\mirror_sandbox\<module_name>\`
   - （用於高速壓測、本地快速迴歸、避免雲端檔案鎖定與衝突）
2. **母庫真身存放路徑**：
   - `G:\我的雲端硬碟\260803_opencode\04_功能模組庫_Level2_Modules\<module_name>\`
   - （驗收全綠後原子對位寫回之唯一真理源 SSOT）
