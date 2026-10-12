# PHANToM Grid 逆向工程與全自主模組施工白皮書 (REVERSE_ENGINEERING_ARCHITECTURE_SPEC.md)

================================================================================
【系統定型宣告】
- 系統架構代號：PHANToM Grid 4D Spatio-Temporal Control Engine
- 核心指揮搭檔：小米 (PHANToM Grid Architecture Core)
- 交付結案認證：[ ALL 4 TASKS PASSED - PRODUCTION READY ]
- 研發治理模式：三辦全包重運算產出，一辦極簡 4 點核對蓋章 (Token 節流版)
- 認知與存儲架構：三層大腦 (皮質 / 運動 / 深核) × 三層記憶 (SRAM / Pinned / Git Audit)
================================================================================

## 【第一章】頂層架構「四圖一表」施工圖紙

### 圖一：系統總體架構與三辦公室拓撲圖 (graph TD)
```mermaid
graph TD
    subgraph Office_1 [第一辦公室：接入門禁與審計治理 (理性皮質層)]
        ClientPayload["任務合約 Task Payload"] --> PydanticGuard["四元數與時序單調驗證器"]
        PydanticGuard --> MultisigEnclave["WO2 雙邊 2-of-2 Ed25519 多簽門禁 (MultisigGate)"]
        MultisigEnclave --> RedisQueue["Task Stream 佇列"]
        ZDRModule["ZDR zero_ 物理抹除"] --> GitSeal["Git Commit Hash & SHA-256 存證"]
    end

    subgraph Office_2 [第二辦公室：調度與硬體邊界 (小腦運動中樞)]
        RedisQueue --> VRAMGuard{"AdaptiveVRAMGuard 水位嗅探 < 50GB"}
        VRAMGuard -- "正常水位" --> MinSnapSolver["DirectorAgent 7 階樣條平滑"]
        MinSnapSolver --> CPUPrecompute["7D 視錐體投影與高斯偏置草本"]
        VRAMGuard -- "水位 >= 50GB" --> CircuitBreaker["熔斷掛起並降級排隊"]
    end

    subgraph Office_3 [第三辦公室：幾何神經執行引擎 (深層神經核團)]
        CPUPrecompute --> AlbumParser["AlbumAnchorParser 視覺相冊錨定"]
        AlbumParser --> GaussianBias["GaussianPartitionBiasEngine 空間偏置隔離"]
        GaussianBias --> ReverseAnalyzer["ReverseVideoAnalyzer 好萊塢成片逆向"]
        ReverseAnalyzer --> VideoEncoder["BT.601 YUV420p 渲染輸出"]
    end

    VideoEncoder --> ZDRModule
```

### 表一：全階段資源調配、臨界邊界與防禦矩陣表

| 階段別與職能 | 監控核心指標 | 正常作業規格 (Green Line) | 異常臨界邊界 (Red Line) | 自主防禦動作與 Fallback 逃生路徑 |
| :--- | :--- | :--- | :--- | :--- |
| **Phase 1: 接入與驗證** | 四元數範數、時序單調性、多簽憑證 | $\|\|q\|\| = 1.0 \pm 1e-4$；$\Delta t > 0$；2-of-2 雙簽通過 | $\|\|q\|\| \ne 1.0$；時戳逆流；簽名缺失 | Gateway 拋出 HTTP 422 或 401 Unauthorized 阻斷 |
| **Phase 2: 基建與調度** | 實體顯存 (VRAM) 水位、相機運動平滑度 | 顯存動態水位 $< 45\text{ GB}$；運鏡四階連續可導 | 顯存水位 $\ge 50.0\text{ GB}$（或 $> 82\%$）；出現階躍加速度 | 啟動 AdaptiveVRAMGuard 熔斷排隊；切換 DirectorAgent 平滑修正 |
| **Phase 3: 神經去噪計算** | 對極幾何誤差、時空位置編碼連續性 | 33% 步階抽檢誤差 $e \le 0.08$；長程拓撲維持 240+ 影格不漂移 | 對極幾何誤差 $e > 0.08$；張量出現 NaN/Inf 奇異點 | Critic Agent 自動注入 3 步漸入式 1.35x 平滑阻尼；數值截斷保護 |
| **Phase 4: 治理與收尾** | 潛空間張量殘留、審計雜湊匹配度 | 中介記憶體完全清空；成片 SHA-256 與 Git Commit 雙向錨定 | 物件強引用未解除；審計日誌與版本指紋不匹配 | 執行 `zero_()` 二進位底層物理清零；弱引用歸零驗收（`assert ref is None`） |

---

## 【第二章】五大核心自研模組雙軌架構

1. **導演級視覺相冊資產包解析器 (`AlbumAnchorParser`)**
   - 路徑：`src/engine/modules/album_anchor_parser.py`
   - 規格：輸入 `[4, 3, 512, 512]` ➔ 輸出 `[1, 16, 4, 64, 64]` (bfloat16)，支援 ZDR `destroy()`。

2. **好萊塢級逆向工程分析大師 (`ReverseVideoAnalyzer`)**
   - 路徑：`src/engine/modules/reverse_analyzer.py`
   - 規格：輸入成片 `[T, 3, H, W]` ➔ 輸出 `{json: 軌跡, yaml: 規格, py: 重播腳本}`。

3. **高斯分區空間偏置矩陣算子 (`GaussianPartitionBiasEngine`)**
   - 路徑：`src/engine/kernels/gaussian_partition_kernel.py`
   - 規格：Cross-Attention 內部以高斯衰減矩陣 $B_{\text{grid}}$ 劃定物理隔離帶，切斷色彩溢出。

4. **Director Agent 鏡頭總監平滑器 (`DirectorAgent`)**
   - 路徑：`src/engine/modules/director_agent.py`
   - 規格：求解 7 階樣條，保證相機運鏡四階可導無頓挫。

5. **雙邊 2-of-2 多簽門禁閘道 (`MultisigGate`)**
   - 路徑：`src/gateway/schemas/multisig_gate.py`
   - 規格：驗證 Operator 與 Auditor 雙重數位簽章，內建 HMAC-SHA256 / Ed25519 雙向驗簽。

---

## 【第三章】指揮所開工驗收指引（第一辦公室極簡 4 點蓋章 SOP）

1. [x] **無硬編碼金鑰**：所有 API Key 與私鑰完全走環境變數，代碼庫無明文密鑰。
2. [x] **邊界數值合規**：相機四元數正規化滿足 $\|\|q\|\| = 1.0 \pm 1e-4$；顯存硬防線未超額。
3. [x] **測試 100% 綠燈**：終端機執行測試輸出 `[ ALL TASKS PASSED - PRODUCTION READY ]`。
4. [x] **多簽與審計對齊**：2-of-2 雙簽驗收吻合，成片產物具備 SHA-256 數位指紋並與節點 Git Commit Hash 永久錨定。
