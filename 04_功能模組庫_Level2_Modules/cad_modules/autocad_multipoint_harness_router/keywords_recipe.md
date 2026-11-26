# 🎯 PHANToM Grid :: AutoCAD 接插件排版與縮放提示詞配方手冊 (keywords_recipe.md)

**模組代號**：`PG-MOD-CAD-01-PINOUT`  
**適用架構**：`02_模組專區_Level2_CommonModules/cad_modules/autocad_pinout_engine/`  
**統帥授權**：最高統帥 / Solo Architect **Jack Hu (霸丸哥)**  

---

## 🧭 一、核心功能與自然語言意圖映射表 (Intent Mapping Table)

本手冊用於解析統帥或操作員之自然語言指示，並無縫對齊至底層參數與執行指令：

| 統帥輸入提示詞 (User Prompt / Intent) | 模組內部識別動作 (Action Enum) | 映射參數與觸發邏輯 | 對應 AutoLISP 輸出圖元 |
| :--- | :--- | :--- | :--- |
| **「過濾空腳」、「剔除預留腳」、「去除 NC/DNU」** | `FILTER_EMPTY_PINS` | 比對 `NC, N/A, RESERVED, DNU, UNUSED, 空置, 空腳, NONE, NULL`，自動剔除並重算端子間距 | 僅繪製有效引腳圓圈與引出線，避免浪費圖紙面積 |
| **「自適應縮放」、「縮放到外框」、「等比放進框內」** | `ADAPTIVE_SCALE_BBOX` | 計算 $S = \min(\frac{W_{\text{box}}}{W_{\text{raw}}}, \frac{H_{\text{box}}}{H_{\text{raw}}}) \times 0.90$，限制於 $[0.05, 20.0]$ | 圓半徑 $R=0.9S$、字高 $H=2.5S$、引出線 $L=8S$ 全局等比同縮同放 |
| **「外框太窄」、「文字重疊」、「間距加大」** | `DAMPED_LAYOUT_RETRY` | 觸發 $1.35\times$ 剛性幾何阻尼係數 (`RIGID_DAMPING_FACTOR`)，拉伸排版節距 | 自動避免文字碰撞，確保相鄰 AABB 間距 $\ge 1.5\text{mm}$ |
| **「電源紅線」、「地線深灰」、「訊號青色」** | `APPLY_ACI_LAYERS` | `PWR` $\to$ ACI 1 (紅)<br>`GND` $\to$ ACI 8 (深灰)<br>`SIG` $\to$ ACI 4 (青)<br>`PIN` $\to$ ACI 3 (綠) | 自動調用 `(command "-LAYER" ...)` 建立對應色標之專屬圖層 |
| **「輸出 AutoCAD 腳本」、「生成 LISP」、「在 AutoCAD 畫出來」** | `EMBODY_AUTOLISP_GEN` | 合成原生 `pin_filter_and_scale.lsp` 腳本，封裝 `c:DrawPinoutAuto` 指令 | 產出標準 AutoLISP 檔案，支援 AutoCAD 2021 `APPLOAD` 一鍵繪製 |
| **「清理記憶體」、「零殘留審計」、「安全銷毀」** | `GOVERNANCE_ZDR_PURGE` | 執行 `0xAA \to 0x00` 雙輪記憶體覆寫，斷言弱引用銷毀，殘留嚴格 $0.00\text{MB}$ | 輸出防偽 WORM 收執憑證 `PG-RECEIPT-CAD-0x...` |

---

## ⚡ 二、統帥常用標準作戰指針 (Prompt Templates)

### 模版 1：標準接插件排版與空腳過濾出圖
```text
請使用 autocad_pinout_engine 處理接插件 [CONNECTOR_ID]，
引腳清單包含 [PINS_JSON]，目標放置於 AutoCAD 邊界盒 (寬 150mm, 高 100mm)，
自動剔除所有 NC 與預留腳位，並生成可在 AutoCAD 2021 直接執行的 AutoLISP 腳本。
```

### 模版 2：大引腳密集矩陣防碰撞縮放
```text
請對接插件 [CONNECTOR_ID] (共 64-pin) 執行自適應縮放排版，
限制外框邊界為 [X0, Y0, X1, Y1]，確保文字與端子圓圈零重疊，
若空間緊縮請動態啟用 1.35x 剛性幾何阻尼調整節距，並通過 50GB 顯存熔斷自檢。
```

### 模版 3：自訂引腳過濾 Hook 注入
```text
請掛載自訂 PreFilterHook，將前綴為 "TEST_DEBUG_" 的測試腳位併同 NC 腳位一併濾除，
縮放比例尺鎖定為 [CUSTOM_SCALE]，最後生成 SHA-256 海關驗收憑證。
```

---

*本配方手冊由 第一辦公室 ✕ 👑 小幫手 共同編纂，為自然語言交互與幾何編譯核心之語意樞紐。*
