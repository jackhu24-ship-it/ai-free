# PHANToM Grid :: PG-MOD-53-PPT-LAYOUT-SANITIZER 技術白皮書

> **模組番號**：`PG-MOD-53-PPT-LAYOUT-SANITIZER` (`ppt_layout_sanitizer`)  
> **六大領域歸屬**：`HUD_PITCH_PROVOST`  
> **安全等級**：`ASIL-D 50GB VRAM Fuse ✕ 1.35x Rigid Damping ✕ 3-Pass ZDR (0.00MB)`  
> **設計哲學**：取其工程本質、不照單全收——將 PowerPoint「預設佔位符陷阱、幽靈框殘留、切空白母片跑版」痛點，升級為自動化 OpenXML (`.pptx`) 淨空與獨立文字方塊無漂移重構引擎。

---

## 1. 核心工程問題與設計邊界
1. **佔位符陷阱（Placeholder Trap）**：母片預設佔位符（`<p:ph>`）在縮放時觸發 `normAutofit` / `spAutoFit` 強制改動字級，且單純刪除文字仍殘留空幽靈框。
2. **切換空白母片跑版（Legacy Text Drift）**：既有簡報直接切換至 Blank Layout 時，繼承自佔位符之座標與字級會發生偏移。
3. **本模組自動化解法**：
   - **Phase 1 (Ingress)**：掃描 `.pptx` 全頁，偵測 `<p:ph>` 佔位符、幽靈空框、`autoFit` 陷阱、字級違規（標題 `< 40pt`、內文 `< 18pt`）與 80% 安全框越界。
   - **Phase 2 (Staging)**：唯讀 SHA-256 快照備份原檔，鎖定 0 佔位符之真空白母片（Blank Layout），檢查顯存 `< 50.0 GB`。
   - **Phase 3 (Compute)**：逐頁萃取非空佔位符文字與幾何框，銷毀所有預設佔位符與幽靈框，以**獨立文字方塊（`MSO_AUTO_SIZE.NONE`）**原地重建，強制鎖定標題 $\ge 40\text{pt}$、內文 $\ge 18\text{pt}$、80% Title Safe 安全框，碰撞時施加 $1.35\times$ 剛性間距阻尼，最後將全頁版面配置重新綁定至 Blank Layout。
   - **Phase 4 (Governance)**：執行後置不變量斷言（0 佔位符、0 幽靈框、0 AutoFit 陷阱、0 越界），執行 3-Pass ZDR (`0xAA -> 0x55 -> 0x00`) 清空暫存（殘留 `0.00 MB`），簽署 WORM SHA-256 審計收執。

---

## 2. 四圖一表索引
- **圖一（系統拓撲）**：[`diagrams/01_system_topology.mmd`](../diagrams/01_system_topology.mmd)
- **圖二（生命週期時序）**：[`diagrams/02_lifecycle_sequence.mmd`](../diagrams/02_lifecycle_sequence.mmd)
- **圖三（狀態與阻尼轉移）**：[`diagrams/03_state_transition.mmd`](../diagrams/03_state_transition.mmd)
- **圖四（安全與排印邊界）**：[`diagrams/04_safety_boundaries.mmd`](../diagrams/04_safety_boundaries.mmd)
- **表一（全階段防禦矩陣）**：[`docs/TABLE_01_DEFENSE_MATRIX.md`](./TABLE_01_DEFENSE_MATRIX.md)
