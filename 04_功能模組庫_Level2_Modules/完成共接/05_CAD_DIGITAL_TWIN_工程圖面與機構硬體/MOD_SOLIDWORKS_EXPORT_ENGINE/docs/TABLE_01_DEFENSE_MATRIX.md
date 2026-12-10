# PHANToM Grid :: 表一：系統資源調配、臨界邊界與防禦矩陣表
> **文件編號**：`TABLE_01_DEFENSE_MATRIX.md`  
> **所屬模組**：`MOD_SOLIDWORKS_EXPORT_ENGINE` (PG-MOD-SW-EXPORT)  
> **核心標準**：ISO 10303-21 STEP B-Rep、glTF 2.0 Binary (GLB) PBR 展廳規格、ASIL-D 50GB 熔斷與 ZDR 0.00MB 物理置零

---

### 🛡️ 表一：系統資源調配、臨界邊界與防禦矩陣表 (Defense Matrix)

| 執行階段 (Phase) | 核心算子與模組 (Module / Kernel) | 資源與參數配置 (Resource Spec) | 致命失分/故障模式 (Anti-Pattern) | 門禁守衛與防禦標準 (Hard Gate) | 阻尼與修正策略 (Damping & Recovery) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | `ActiveDocProbe` / `COMBridge` | `SldWorks.Application`、當前零件文檔 | 無開啟中零件、COM 調用超時凍結、未指派檔案名稱 | 活躍文檔實體與零件名稱有效性硬驗證 | 自動套用預設工業零件命名並記錄審計日誌 |
| **Phase 2: Staging** | `PathAndStorageStaging` | 商業展示資產庫目錄、G 槽永久金庫 | 輸出路徑無寫入權限、目錄殘缺、磁碟空間不足 | 實體目錄存在性與寫入權限硬校驗 | 自動遞迴建立遺失目錄與結構化佔位防護 |
| **Phase 3: Compute** | `DualTrackExporter` | STEP (AP214) ✕ GLB (glTF 2.0 PBR) | 幾何曲面破面、網格法向量翻轉、PBR 材質遺失 | STEP 語法完整性與 GLB 魔術位元組 (0x46546C67) 檢驗 | 啟動 1.35x 幾何阻尼並輸出標準 SolidWorks 轉檔巨集 |
| **Phase 4: Governance** | `WORMReceiptAudit` / `ZDRGuard` | 50GB 顯存熔斷、SHA-256 雙軌指紋憑證 | 轉檔不完全、殘留鎖定暫存檔、審計收執遺失 | 雙檔案 SHA-256 指紋簽章與 ZDR 0.00MB 置零驗收 | 執行硬中斷 E-STOP 並寫入異常收執聯 |

---

### ⚠️ 工業與商業雙軌轉換安全準則
1. **STEP 製造精度保證 (CNC/CAM)**：導出之 STEP 檔案必須符合 ISO 10303-21 AP214/AP242 標準，保留精確 B-Rep 幾何拓撲與倒角曲率，杜絕離散點陣逼近誤差。
2. **GLB 網頁展廳流暢度 (WebGL/Three.js)**：導出之 GLB 二進位檔案必須具備 4-byte 記憶體對齊結構與 ACES 2.0 PBR 材質描述，確保瀏覽器 60 FPS 零卡頓即時渲染。
3. **無損回退 (Zero-Crash Invariant)**：當生產線缺乏即時 SolidWorks 授權節點時，自動切換至無頭標準容器與 VBA 巨集生成，保障全自動批次管線永不中斷。
