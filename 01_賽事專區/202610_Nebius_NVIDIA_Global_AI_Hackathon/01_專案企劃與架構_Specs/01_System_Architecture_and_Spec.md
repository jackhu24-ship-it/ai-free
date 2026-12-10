# 🏛️ Nebius x NVIDIA Global AI Hackathon :: 系統總體架構規格書 (Architecture & Spec)

> **專案代號**：202610_Nebius_NVIDIA_Global_AI_Hackathon  
> **主審法典**：PHANToM GRID ASIL-D Spec-First Protocol  
> **核心算子**：Titan SRAM 片上幾何融合算子 (SPEC_16) ✕ 具身動作控制器 (SPEC_11) ✕ 多模態感測器融合 (SPEC_12)  

---

### 一、技術摘要與問題定義
在具身智能與實車控制領域，傳統 Python 代理框架因 GC 停頓、記憶體拷貝與浮點漂移，難以滿足 ISO 26262 ASIL-D 車規與 60 FPS / 200Hz 剛性物理循環。PHANToM Grid 透過原生 Rust C-ABI 算子與片上 SRAM 著色技術，為具身機器人提供真正微秒級確定性推理大腦。

---

### 二、四圖一表總體架構設計

#### 1. 系統拓撲圖 (Mermaid graph TD)
```mermaid
graph TD
    User["競賽評審 / 呼叫客戶端"] --> Gateway["API Gateway / 終端控制入口"]
    Gateway --> Core_Engine["Physical AI & Robotics (具身智能) ✕ High-Performance GPU Acceleration<br/>核心編排器"]
    Core_Engine --> Hardware_Acc["NVIDIA Triton, PyTorch C++ FFI, Rust, IEEE 1588v2 PTP, ASIL-D FSM, Python 3.12"]
    Core_Engine --> ZDR_Guard["ZDR 物理銷毀與安全看門狗"]
```

#### 2. 全生命週期時序圖 (Mermaid sequenceDiagram)
```mermaid
sequenceDiagram
    autonumber
    actor Caller as 評審 / 外部客戶端
    participant Host as 服務入口中樞
    participant Engine as 202610_Nebius_NVIDIA_Global_AI_Hackathon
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
1. 提供 6-DOF 機械臂與底盤之微秒級 SVD 奇異點防禦與 85Nm 扭矩箝位。
2. 透過 EKF 卡爾曼濾波即時融合相機、LiDAR 與毫米波雷達點雲，端到端穿透延遲 <= 0.81ms。
3. 片上 SRAM 著色運算將顯存佔用鎖定於 50GB 熔斷線下，並在離開計算週期時透過 2-Pass ZDR (0xAA -> 0x00) 達到 0.00MB 物理清零。
