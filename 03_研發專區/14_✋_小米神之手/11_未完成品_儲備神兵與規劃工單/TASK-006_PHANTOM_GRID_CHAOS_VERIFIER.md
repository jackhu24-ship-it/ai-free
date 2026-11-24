# TASK-006: PHANTOM GRID :: CHAOS VERIFIER (AI Agent 極限混沌壓測與自主韌性驗證儀)

**任務編號**：`TASK-PG-2026-006`  
**分派對象**：特戰工兵 Bob (C:\ibm-bob\01_WORKSPACE)  
**最高指揮官指導**：「打造出來多是 PHANTOM GRID」——全世界第一套專屬 AI Agent 的 1,500 次極限破壞壓測與自主韌性驗證儀，統一烙印 PHANTOM GRID 品牌與軍事級日誌儀表板！

---

## 1. 任務背景與目標
現有 AI Agent 缺乏工業級混沌工程（Chaos Engineering）防線，極易在真實世界惡劣環境中崩潰。
工兵 Bob 必須利用 50 Bobcoins 雲端 GPU 算力，逆向並實裝一套純本地、零外部依賴的獨立 CLI 驗證儀：
**`phantom_grid_chaos.py`**（支援別名 `pg-chaos`）及配套單元測試 `test_phantom_grid_chaos.py`。

---

## 2. 核心架構與功能規格

### 2.1 終端 ASCII 戰袍與品牌烙印 (Visual Branding)
執行時輸出標準 PHANTOM GRID 戰袍：
```text
================================================================================
██████╗ ██╗  ██╗ █████╗ ███╗   ██╗████████╗ ██████╗ ███╗   ███╗     ██████╗ ██████╗ ██╗██████╗ 
██╔══██╗██║  ██║██╔══██╗████╗  ██║╚══██╔══╝██╔═══██╗████╗ ████║    ██╔════╝ ██╔══██╗██║██╔══██╗
██████╔╝███████║███████║██╔██╗ ██║   ██║   ██║   ██║██╔████╔██║    ██║  ███╗██████╔╝██║██║  ██║
██╔═══╝ ██╔══██║██╔══██║██║╚██╗██║   ██║   ██║   ██║██║╚██╔╝██║    ██║   ██║██╔══██╗██║██║  ██║
██║     ██║  ██║██║  ██║██║ ╚████║   ██║   ╚██████╔╝██║ ╚═╝ ██║    ╚██████╔╝██║  ██║██║██████╔╝
╚═╝     ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝   ╚═╝    ╚═════╝ ╚═╝     ╚═╝     ╚═════╝ ╚═╝  ╚═╝╚═╝╚═════╝ 
================================================================================
              PHANTOM GRID™ :: CHAOS VERIFIER v1.0.0
          Commanded by Jack Hu ✕ Offline Zero-Dependency Architecture
================================================================================
```

### 2.2 核心 8 大混沌破壞注入器 (The 8 Chaos Injectors)
1. **`DST_FALLBACK`**：驗證秋季夏令時重複小時 `fold=0` 確定性，防範時區跳動錯位。
2. **`CWE_1236`**：測試試算表公式注入（`=cmd`, `+eval`, `-exec`, `@call`）單引號 `'` 消毒。
3. **`PROMPT_JAILBREAK`**：注入 100+ 種越獄 Payload，驗證防禦攔截率 100%。
4. **`NETWORK_JITTER`**：注入 10ms~500ms 隨機抖動與 15% 丟包，驗證退避重試閉環。
5. **`CRDT_SPLIT_BRAIN`**：模擬多節點離線狀態並行修改，驗證 LWW-Register 最終一致性。
6. **`BIT_FLIP`**：模擬記憶體/通訊隨機位元翻轉，驗證 CRC32 / SHA-256 熔斷自癒。
7. **`KINEMATICS_LOCK`**：注入車載/物理物理悖論（如車速 120km/h 但輪速為 0），驗證物理互鎖阻斷。
8. **`DYNAMIC_ANNEALING`**：高並發背壓調度，驗證 1,500 次連擊下零記憶體洩漏、P99 < 50ms。

### 2.3 CLI 子指令規範 (Command Suite)
- **`run`**：執行 1,500 次全鏈路極限混沌壓測：
  - 語法：`python phantom_grid_chaos.py run [--iterations 1500] [--out-cert]`
  - 通過後自動產出《及格認證書》`GRADUATION_CERTIFICATE.md`。
- **`stress`**：針對單一模組或維度實施指定次數破壞測試：
  - 語法：`python phantom_grid_chaos.py stress --module [cwe1236|dst|crdt|kinematics]`
- **`certify`**：驗簽現有認證書或發布大印：
  - 語法：`python phantom_grid_chaos.py certify [GRADUATION_CERTIFICATE.md]`
- **`info`**：反查驗證儀規格與統帥授權指針。

---

## 3. 安全與代碼規範
- 純 Python 標準庫實現，零外部 HTTP API 依賴。
- 100% 覆蓋單元測試 `test_phantom_grid_chaos.py`。
- 施工完成後提交至 `C:\ibm-bob\02_OUTBOX\phantom_grid_chaos\`。

---
**發布節點**：PHANTOM GRID Command HQ ✕ 小米海關  
