# 🏆 Nebius x NVIDIA Global AI Hackathon 參賽備戰全景大盤

> **主辦機構**：Nebius ✕ NVIDIA (Devpost)  
> **總獎金池**：**$50,000+ USD + NVIDIA Orin / H100 Compute Grants & Hardware**  
> **截止時間**：**2026-10-30 10:00 AM PDT**  
> **官方傳送門**：[https://nebiusglobalaihackathon.devpost.com/](https://nebiusglobalaihackathon.devpost.com/)  
> **核心參賽兵種**：🎖️ Commander Jack Hu (Solo Architect) ✕ 👩‍💼 Executive Secretary Xiaomi ✕ 👑 小幫手  
> **PHANToM GRID 核心王牌**：`Titan SRAM 片上幾何融合算子 (SPEC_16) ✕ 具身動作控制器 (SPEC_11) ✕ 多模態感測器融合 (SPEC_12)`

---

## 🎯 賽事賽道與戰略目標
- **鎖定賽道**：`Physical AI & Robotics (具身智能) ✕ High-Performance GPU Acceleration`
- **一分鐘 Elevator Pitch**：
  > PHANToM Grid :: 車規級微秒延遲具身機器人控制大腦——基於 NVIDIA Triton SRAM 融合算子與 ASIL-D 確定性狀態機，實現 1.0ms 內感知到動作的端到端超實時運動學閉環。

---

## 🗂️ 專案分類抽屜索引導覽 (10 大標準分類抽屜)

| 抽屜編號 | 抽屜名稱 | 存放內容與驗收標準 | 狀態標註 |
| :---: | :--- | :--- | :---: |
| **01** | `01_專案企劃與架構_Specs/` | 完整技術白皮書、四圖一表、競賽價值主張與官方合規報告 | **[✅ 就緒]** |
| **02** | `02_核心代碼庫_SourceCode/` | 賽事實裝代碼、FFI 微內核、雙軌 Runner 與單元測試 | **[✅ 就緒]** |
| **03** | `03_封面圖_CoverImage_16x9/` | 16:9 1080P/1440P 官方 Devpost 封面視覺圖與提示詞設計 | **[✅ 就緒]** |
| **04** | `04_簡報投影片_Slides_PDF/` | 專業 Pitch Deck 簡報、PyMuPDF 審計、110px 避雷安全區 | **[✅ 就緒]** |
| **05** | `05_方案B演示影片_DemoVideo_1440P/` | 1440P 專業展示影片、Edge-TTS 毫秒級字幕、動態指針追蹤 | **[✅ 就緒]** |
| **06** | `06_線上Demo部署_LiveApp/` | 雲端容器部署檔案、Dockerfile、互動式 Web 測試端點指南 | **[✅ 就緒]** |
| **07** | `07_官方提交文案_SubmissionPackage/` | Devpost 官方直投文案包 (Inspiration/How/Challenges) 一鍵複製 | **[✅ 就緒]** |
| **08** | `08_審計與認證_AuditReceipts/` | 海關雙簽放行憑證、SHA-256 防偽驗收單 (0.00MB 殘留確證) | **[✅ 就緒]** |
| **09** | `09_混沌壓測與壓測報告_ChaosReports/` | 1,500 輪極限混沌壓測報告、P99 延遲走勢與負載矩陣 | **[✅ 就緒]** |
| **10** | `10_發布發行包與免安裝EXE_Releases/` | 跨平台發行封裝包、免安裝綠色版執行指針與校驗雜湊 | **[✅ 就緒]** |

---

## 🛡️ 合規性保證 (Golden Invariants)
1. **Spec-First 天條**：嚴守四圖一表規格先行，杜絕任何 Vibe Coding。
2. **顯存嚴防**：Peak VRAM <= 50.0 GiB，自適應 1.35x 剛性幾何阻尼。
3. **ZDR 物理置零**：離開計算生命週期中介張量殘留 == 0.000000 MB。
4. **雙簽認證**：Commander Jack Hu ✕ Secretary Xiaomi 終審雙簽。
