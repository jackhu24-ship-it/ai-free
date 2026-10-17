# 🏛️ PayPal AI Hackathon 2026 :: 系統總體架構規格書 (Architecture & Spec)

> **專案代號**：202611_PayPal_AI_Hackathon  
> **主審法典**：PHANToM GRID ASIL-D Spec-First Protocol  
> **核心算子**：分散式叢集共識與 DvP 原子排程 (SPEC_07) ✕ PPM 冗餘金庫 (SPEC_08) ✕ ASIL-D 零腦裂狀態機  

---

### 一、技術摘要與問題定義
隨著 AI Agent 自主化普及，Agent 與 Agent 之間的微額支付、跨平台採購與資產轉移正迎來爆發。然而，現有支付協議缺乏防止 Agent 幻覺雙花、網路分叉與敏感金流資料殘留的安全機制。我們將車規 ASIL-D 零腦裂理念引入金融領域，打造堅不可摧的 Agent 金融堡壘。

---

### 二、四圖一表總體架構設計

#### 1. 系統拓撲圖 (Mermaid graph TD)
```mermaid
graph TD
    User["競賽評審 / 呼叫客戶端"] --> Gateway["API Gateway / 終端控制入口"]
    Gateway --> Core_Engine["Autonomous Financial Agents ✕ Agent-to-Agent DvP Settlement ✕ Fraud Defense<br/>核心編排器"]
    Core_Engine --> Hardware_Acc["PayPal Payments API, ISO 20022 Financial Protocol, ASIL-D FSM, Python, Cryptography (SHA-256 / HMAC)"]
    Core_Engine --> ZDR_Guard["ZDR 物理銷毀與安全看門狗"]
```

#### 2. 全生命週期時序圖 (Mermaid sequenceDiagram)
```mermaid
sequenceDiagram
    autonumber
    actor Caller as 評審 / 外部客戶端
    participant Host as 服務入口中樞
    participant Engine as 202611_PayPal_AI_Hackathon
    participant Audit as 海關雙簽審計
    
    Caller->>Host: 拋送即時任務請求
    Host->>Engine: 轉發至高頻運算核心
    Engine->>Engine: 執行微秒級排程與推理
    Engine->>Audit: 確證 ZDR 0.00MB 殘留
    Audit-->>Host: 附帶 SHA-256 放行憑證
    Host-->>Caller: 返回確定性執行成果
```

---

### 三、核心特性與驗收邊界
1. 實現 Agent-to-Agent DvP (Delivery versus Payment) 原子排程，支援 90%+ 交易 netting 壓縮。
2. 內建 32 步 PPM 環形快照池，可在 95ms 內原地回滾異常交易，Nonce 嚴格防重放。
3. 交易結算後強制執行 ZDR 物理銷毀，敏感卡號與授權 Token 零殘留 (0.000000 MB)。
