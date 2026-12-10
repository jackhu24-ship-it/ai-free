# VEO3 Video Generator 規格白皮書 (Spec-First)

## 一、模組概述
本模組為 PHANToM GRID 接入 Google DeepMind 旗艦級 VEO 3 / 3.1 視訊生成核心之專屬轉接器（適配 [VEO3 Gen](https://www.veo3gen.app/generate) 平台）。提供低延遲、平價之 Text-to-Video 與 Image-to-Video 視訊生成能力，具備完整參數約束校驗、任務狀態輪詢、異步下載與 Phase 4 ZDR 憑證銷毀保護。

## 二、四大架構圖與一表 (Four-Diagrams & One-Table)

### 1. 圖一：模組邏輯架構圖 (Module Topology)
```mermaid
graph TD
    UserReq["統帥 / 第三辦公室影片需求"] --> Adapter["Veo3Generator (PyTorch/Python Wrapper)"]
    Adapter --> SpecGuard["Phase 1: Ingress 參數合約檢查器"]
    SpecGuard --> Kernel["Veo3GeneratorKernel (HTTP API / Mock Dispatcher)"]
    Kernel --> RemoteVEO["VEO3 Gen 雲端平台 ($0.08/sec)"]
    RemoteVEO --> Poller["Task Poller & Stream Downloader"]
    Poller --> LocalVault["G:\\我的雲端硬碟\\AI產出成品總庫\\Videos_1080P\\"]
    LocalVault --> ZDR["Phase 4: ZDR 記憶體物理抹除與 SHA-256 存證"]
```

### 2. 圖二：部署與網絡拓撲圖 (Network Topology)
```mermaid
flowchart LR
    LocalOffice["第三辦公室 (Local HQ)"] -- HTTPS Bearer Token --> Veo3Endpoint["https://www.veo3gen.app/api/generate"]
    Veo3Endpoint -- Task ID --> AsyncWorker["VEO 3.1 推論集群"]
    AsyncWorker -- MP4 URL --> GStorage["Google Cloud Storage Bucket"]
    GStorage -- 串流拉取 --> LocalVault["真身金庫 Videos_1080P/"]
```

### 3. 圖三：時序調用圖 (Timing Diagram)
```mermaid
sequenceDiagram
    participant HQ as 指揮所/第三辦公室
    participant Mod as Veo3Generator
    participant Kernel as Veo3Kernel
    participant API as VEO3 API
    HQ->>Mod: generate(prompt, model='fast', res='1080p', ratio='16:9', duration=8)
    Mod->>Mod: Ingress 合約校驗 (det, duration 4/6/8, ratio 16:9/9:16)
    Mod->>Kernel: dispatch_generation_request()
    Kernel->>API: POST /api/generate
    API-->>Kernel: {"task_id": "VEO-TASK-123456", "status": "processing"}
    Kernel->>API: GET /api/task_status
    API-->>Kernel: {"status": "completed", "video_url": "https://..."}
    Kernel-->>Mod: Generation Result
    Mod->>HQ: Complete Task & ZDR Zero-Residual
```

### 4. 圖四：安全防護與邊界隔離圖 (Security Boundary)
- **API Key 隔離**：金鑰僅從環境變數 `VEO3_API_KEY` 注入，嚴禁寫入代碼或 Git。
- **Zero-Desktop Pollution**：視訊成品直接落地 G 槽真身金庫，桌面 0 殘留。
- **ZDR 記憶體物理銷毀**：中介 Task 資訊離開計算區前調用清零。

### 5. 表一：API 調用規範與防禦矩陣表 (Defense Matrix Table)
| 參數名稱 | 型態 | 允許值 | 預設值 | 防禦動作 / 異常處理 |
| :--- | :--- | :--- | :--- | :--- |
| `prompt` | str | 1 ~ 2000 字元 | 必要 | 違者拋出 ValueError，阻斷注入 |
| `model` | str | `fast`, `quality`, `lite` | `fast` | 違者 Fallback 至 `fast` |
| `resolution` | str | `720p`, `1080p`, `4k` | `1080p` | 超出範圍拋出 ValueError |
| `aspect_ratio`| str | `16:9`, `9:16` | `16:9` | 強制鎖定標準長寬比 |
| `duration` | int | `4`, `6`, `8` (秒) | `8` | 違者校正至最近安全檔位 |
| `with_audio` | bool | `True`, `False` | `True` | 實驗性音訊，失敗降級無聲視訊 |
