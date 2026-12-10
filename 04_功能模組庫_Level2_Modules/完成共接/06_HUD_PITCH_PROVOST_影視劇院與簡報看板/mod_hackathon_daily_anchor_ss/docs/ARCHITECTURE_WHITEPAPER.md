# PG-MOD-86 :: `MOD_HACKATHON_DAILY_ANCHOR_SS` 架構白皮書（四圖一表）

> **版本**：`v1.0.0-SS` ｜ **領域**：`HUD_PITCH_PROVOST` ｜ **依賴**：Python 標準庫零外部依賴（`$0` Paid Cloud）  
> **核心原則**：前 70% 講日常高痛點與具體物件前後對比，後 30% 才亮出 PHANToM Grid 確定性與 ZDR 護城河。

---

## 圖一：系統總體拓撲圖 (`graph TD`)

```mermaid
graph TD
    IN["Phase 1: 賽事資料攝取<br/>(ContestIngressParser 濾噪萃取)"] --> EXT["Phase 2: 技術剝殼動作原語<br/>(ActionPrimitiveExtractor)"]
    EXT --> CORE["Phase 3: 日常高痛點配對<br/>(DailySceneTranslator)"]
    CORE --> GATE["Anti-Theory 硬門禁<br/>(封面與前30秒 0 架構術語)"]
    GATE --> PACK["Phase 4: Trio 交接包 + Build-Ship-Shape<br/>(MOD_72 / MOD_74 / MOD_73)"]
    PACK --> ZDR["3-Pass ZDR 物理清零<br/>(0xAA -> 0x55 -> 0x00, 0.00 MB)"]
```

## 圖二：全生命週期時序圖 (`sequenceDiagram`)

```mermaid
sequenceDiagram
    autonumber
    participant User as 最高統帥
    participant Parser as ContestIngressParser
    participant Extractor as ActionPrimitiveExtractor
    participant Translator as DailySceneTranslator + Gate
    participant Packager as TrioAutoWirer & ZDR

    User->>Parser: 貼上任意比賽簡章/網頁文字
    Parser->>Extractor: 輸出 ContestProfile (賽道/API/權重)
    Extractor->>Translator: 傳遞人類日常動作原語
    Translator->>Translator: 評分配對 >=3 生活痛點 + 檢查 0 術語
    Translator->>Packager: 產出 MOD_72/74/73 交接包與 Build-Ship-Shape
    Packager->>Packager: 執行 3-Pass ZDR 清零緩衝區 (0.00 MB)
    Packager-->>User: 回傳完整作戰包與 WORM 收執
```

## 圖三：反理論化門禁狀態機 (`stateDiagram-v2`)

```mermaid
stateDiagram-v2
    [*] --> IDLE : 等待賽事文本
    IDLE --> PARSING : 接收原始賽題
    PARSING --> REJECTED : 空白或無效輸入
    PARSING --> MATCHING : 抽取動作原語成功
    MATCHING --> JARGON_BLOCKED : 偵測到開頭底層術語 > 0
    JARGON_BLOCKED --> MATCHING : 觸發 AntiTheoryGate 清除重檢
    MATCHING --> PACKAGED : 通過 0 術語 / <=3箱 / 70-30 門禁
    PACKAGED --> ZDR_WIPED : 3-Pass ZDR 清零 (0.00 MB) + WORM
    ZDR_WIPED --> [*]
```

## 圖四：縱深防禦與安全邊界圖 (`graph LR`)

```mermaid
graph LR
    Raw["雜亂賽事文字"] --> G1{"非空有效輸入?"}
    G1 -- 否 --> F1["拋出 ValueError 阻斷"]
    G1 -- 是 --> G2{"封面/前30秒術語 == 0?"}
    G2 -- 否 --> F2["AntiTheoryGate 攔截標記"]
    G2 -- 是 --> G3{"架構箱數 <= 3 & 候選 >= 3?"}
    G3 -- 否 --> F3["門禁失敗阻斷出貨"]
    G3 -- 是 --> G4{"3-Pass ZDR 殘留 == 0.00 MB?"}
    G4 -- 是 --> PASS["核發 WORM 收執放行"]
```

---

## 表一：全階段核心算子與硬門禁防禦矩陣

| 執行階段 | 核心算子 | 實際產出 | 防範失分（Anti-Pattern） | SS 級硬門禁 |
| :--- | :--- | :--- | :--- | :--- |
| **Phase 1: 攝取** | `ContestIngressParser` | `ContestProfile`（賽事名、截止日、賽道、必用 API、評分權重） | 手動整理耗時、漏看指定技術 | 空白輸入必阻斷，零外部依賴 |
| **Phase 2: 剝殼** | `ActionPrimitiveExtractor` | 人類日常動作原語列表 | 把後台技術名詞直接當產品名 | 必產出 ≥1 動作原語並錨定安全護欄 |
| **Phase 3: 轉譯** | `DailySceneTranslator` + `AntiTheoryGate` | ≥3 個「不能出錯」生活場景候選 | 偏理論、前 3 頁塞滿狀態機與拓撲圖 | 封面與前 30 秒術語 `== 0`、候選 `>= 3` |
| **Phase 4: 交付** | `build_trio_battle_pack` + `wipe_buffer_3pass_zdr` | `MOD_72/74/73` 交接包 + `Build-Ship-Shape` + WORM 收執 | 半途而廢沒結案、暫存資料外流 | 三箱 `<= 3`、70/30 敘事比、ZDR 殘留 `0.00 MB` |
