# PHANToM Grid :: 表一：系統資源調配、臨界邊界與防禦矩陣表
> **文件編號**：`TABLE_01_DEFENSE_MATRIX.md`  
> **所屬模組**：`MOD_AUTOCAD_COMPONENT_ENGINE` (PG-MOD-36-COMPONENT) ✕ PHANToM Grid CAD Arsenal  
> **審查標準**：ASIL-D 零腦裂、50GB 顯存硬熔斷、2-Pass ZDR (0.00MB) 物理銷毀、四圖一表無損閉環規範

---

### 🛡️ 表一：系統資源調配、臨界邊界與防禦矩陣表 (Defense Matrix)

| 執行階段 (Phase) | 核心算子與模組 (Module / Kernel) | 資源與參數配置 (Resource Spec) | 致命失分/故障模式 (Anti-Pattern) | 門禁守衛與防禦標準 (Hard Gate) | 阻尼與修正策略 (Damping & Recovery) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | `IngressGate` / `SDK Interface` | OpenAI SDK 相容性、JSON/YAML 規範校驗 | 介面欄位缺失、型態錯誤、非同步請求碰撞 | 欄位完整性與型態 100% 匹配驗證 | 自動套用預設 Fallback Schema 參數 |
| **Phase 2: Staging** | `Dual-Track Staging` / `Sandbox` | 雙軌沙盒、Level 2 模組抽屜、態波同步 | 檔案路徑懸空、目錄結構殘缺、權限不足 | 實體檔案與抽屜結構存在性硬校驗 | 自動建立缺失目錄與 0-byte 佔位防護 |
| **Phase 3: Compute** | `Quantum Swarm Engine` | 0.88μs SRAM 推論、10,000x 混沌免疫算子 | 運算逾時、顯存溢位、態波同步率低於標準 | 延遲 $\le 1.85\mu s$ 且運算無例外中斷 | 啟動 1.35x 剛性幾何阻尼與邊緣功能降級 |
| **Phase 4: Governance** | `ZDR & WORM Guard` | 50GB 顯存熔斷、2-Pass 實體抹除 (0xAA $\to$ 0x00) | 資料未清除、審計指紋遺失、違規寫入 | WORM 憑證簽發與 2-Pass 清除驗收 | 執行硬中斷 E-STOP 並寫入 WORM 拒絕收執 |

---

### 📝 門禁驗證規範與防禦細則說明

1. **Ingress 階段（語法與介面防護）**：
   - 嚴格校驗傳入參數是否符合 Pydantic v2 / JSON Schema 規範。
   - 若偵測到未宣告欄位或型態錯置，立即啟動沙盒預設 Fallback 物件，防止非同步線程阻斷。

2. **Staging 階段（檔案與抽屜防護）**：
   - 確保所有輸出路徑（`01_Specs` 至 `10_Releases` 及 `docs/charts/`、`docs/tables/`）在執行前已完成原子化預備。
   - 根絕空目錄導致的 Git 隱匿，自動補齊 `.gitkeep` 或標準佔位描述檔。

3. **Compute 階段（微秒級極限推論與顯存防護）**：
   - 採用內存零拷貝（Zero-Copy）張量暫存池，確保推論在極限時延 $\le 1.85\mu s$ 內結算完成。
   - 遇任何異常波動即啟動 1.35x 剛性幾何阻尼器，抑制突發抖動。

4. **Governance 階段（ASIL-D 物理歸零與防篡改）**：
   - 監控總系統顯存使用量，若逼近 50GB 硬門禁立即觸發 E-STOP 熔斷器。
   - 任務結算完成後，強制執行雙重實體置零 (`0xAA` $\to$ `0x00`)，並核發 SHA-256 WORM 數位簽章收執聯。
