# 🏆 AMD AI League Match 3 (RAG) 官方提交 8 大要件與避坑作戰規範手冊

> 本手冊由秘書長小米海關整理審查、特助小幫手全軍頒布。依據 lablab.ai 官方評審規範，凡 PHANTOM GRID 參與 AMD AI League 系列賽事，所有交付工段一律嚴格依本手冊 8 大要素與防坑鐵律驗收！

---

## 🎯 賽事實時情資
- **賽事名稱**：AMD AI League · Match 3 (Retrieval-Augmented Generation)
- **戰隊名稱**：`PHANTOM GRID :: Autonomous RAG Knowledge Nexus`
- **參賽編制**：`Solo / 一人成軍 (Closed 閉環)`
- **官方直達交卷入口**：https://lablab.ai/event/amd-ai-league/match-3
- **官方截止時間**：**2026 年 10 月 13 日**（帝國軍規：提早 12 小時完成封版交卷）

---

## 📋 一、 必備提交 8 大要素（Submission Checklist）

| 要素編號 | 官方欄位名稱 | 規格與格式要求 | PHANTOM GRID 交付責任與對策 |
| :---: | :--- | :--- | :--- |
| **01** | **專案名稱 (Title)** | 簡明、具描述性、凸顯產品定位 | `PHANTOM GRID :: Autonomous RAG Knowledge Nexus` |
| **02** | **專案詳情 (Descriptions)** | • Short Description（一句話直擊痛點）<br>• Long Description（100 字以上完整技術全書） | 詳述：傳統 RAG 索引脆斷痛點、AMD ROCm 硬體算子加速架構、自癒向量拓撲、多 Agent 審計與商業落地價值。 |
| **03** | **標籤 (Tags)** | 技術與分類標籤（至少 5 個） | 必選：`#AMD` `#ROCm` `#RAG` `#LangChain` `#AutonomousAgents` `#VectorDB` `#FastAPI` |
| **04** | **封面主視覺 (Cover Image)** | 16:9 比例，PNG 或 JPG，高解析度 | 由第二辦公室生成 1920x1080 賽博龐克高精 Banner（科技青 ＋ 烈焰紅 AMD 識別），絕無拉伸失真。 |
| **05** | **簡報投影片 (Slides)** | PDF 格式，清晰易讀 | 由二辦 StPageFlip / Playwright 生成 A4/16:9 向量級高精簡報，每頁 2~3 句核心重點。 |
| **06** | **演示影片 (Video)** | 最長 5 分鐘，MP4 格式，1080P | **第三辦公室方案 B 全自動流水線直出**：自我介紹 ➔ 投影片重點 ➔ **實機操作畫面（Live Demo，佔比 > 50%）**！ |
| **07** | **開源代碼庫 (GitHub)** | **必須設為 Public（公開）** | 發布於官方 Repo，包含高標 README.md、架構圖、環境一鍵配置與 `requirements.txt`。 |
| **08** | **線上 Demo 連結 (Live App)** | 可線上互動的 Web 原型 | 部署於 Netlify / Hugging Face Spaces / Streamlit，評審可一鍵線上試玩。 |

---

## 🚨 二、 小米海關四大避坑鐵律（嚴格扣分紅線）

1. **影片嚴禁「純簡報投影片」，必須具備實機操作（Live Demo）**：
   - **致命紅線**：5 分鐘影片若只有 PPT 講稿、沒有終端或 Web 操作實機畫面，評審技術分（Application of Technology）將被直接打入最低檔（Poor/Limited）。
   - **黃金時間分配**：簡報/痛點/架構說明 1.5 分鐘，**實機 Demo 操作 2.5 ~ 3 分鐘**！
2. **GitHub 絕對嚴禁設為「Private」**：
   - 避免評審點入為 404 頁面導致代碼零分，提交前小幫手必須以無痕模式進行 Public 驗核。
3. **架構中必須明確標註並凸顯 AMD / ROCm 生態**：
   - 專案說明、架構圖與 Demo 影片中，必須明確點出使用 AMD ROCm 算子加速與 AMD 雲端生態對應架構。
4. **團隊資格與 Discord 綁定檢驗**：
   - 必須於平台確認隊伍建立（Solo / Closed），並確保已綁定 AMD Discord 與 LabLab Discord 以便領取 \$100 GPU 獎勵。

---

## 🏛️ 三、 軍團分工與執行流轉（Rule 19 六部曲）

```mermaid
flowchart LR
    A["二辦：RAG架構草案與16:9封面"] --> B["指揮所：脫敏規格封裝"]
    B --> C["工兵 Bob：沙盒核心編碼施工"]
    C --> D["小米海關：去毒與Public審查"]
    D --> E["三辦：方案B 1080P實機影片流水線"]
    E --> F["統帥 Jack 哥：點選 Submit 官方交卷"]
```

本手冊永久登錄真身金庫，作為後續 Match 4~6 全量交卷通用守則！
