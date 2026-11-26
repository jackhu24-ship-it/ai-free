# SPEC :: 具身智慧快慢雙系統分層控制與安全熔斷架構母藍圖
> **文件版本**：`v1.0.0-SOVEREIGN-MASTER-BLUEPRINT`  
> **立憲指導**：最高統帥 Jack Hu (霸丸哥) 親授立憲 ✕ 指揮官小米實裝  
> **體系層級**：PHANToM GRID 人形機器人具身大腦與小腦分層控制總綱 (System 1 & System 2)

---

## 🏛️ 一、架構核心哲學 (快慢雙系統算力與時間分工)

為兼顧高層語意長程推理與底層毫秒級物理接觸穩定性，系統在時間尺度與硬體載體上進行嚴格硬隔離：
1. **高層規劃層 (System 2 / 1~5 Hz)**：VLM 語意解析、3DGS / 佔用網格世界模型空間幾何預演。
2. **中層動作策略層 (System 1 / 10~50 Hz)**：Diffusion Policy 條件去噪、Action Chunking 動作平滑、運動學約束投影。
3. **底層伺服控制層 (RTOS / 500~1000 Hz)**：WBC 全身力矩控制、順應性接觸補償。
4. **確定性安全圍欄 (Safety Cage / 硬體 Interlock)**：獨立狀態機、摩擦錐與力矩超限抱閘、1ms 級 STO 硬斷電。

---

## 📊 二、四圖一表系統工程藍圖

### 圖一：系統總體拓撲圖 (System Topology)
```mermaid
graph TD
    subgraph Sensory_Ingress ("1. 多模態感知輸入層 (Sensory Ingress)")
        CAM("RGB-D / 雙目視覺攝影機")
        TAC("六維力矩 / 視觸覺感測器 (GelSight)")
        IMU("本體 IMU / 關節編碼器狀態")
    end

    subgraph System_2 ("2. 高層規劃層 (System 2 / 1-5 Hz)")
        VLM("視覺語言模型 (VLM)<br/>語意解析與長程任務拆解")
        WM("空間世界模型 (World Model / 3DGS)<br/>物理常識預演與碰撞預測")
    end

    subgraph System_1 ("3. 中層動作策略層 (System 1 / 10-50 Hz)")
        VLA("VLA / Diffusion Policy 策略網路<br/>跨本體動作 Token 去噪生成")
        IK("運動學與幾何約束投影器<br/>過濾穿模與超限位軌跡")
    end

    subgraph RTOS_Servo ("4. 底層伺服與安全層 (RTOS / 500-1000 Hz)")
        WBC("全身控制 (WBC) / 強化學習策略 (RL Policy)<br/>步態平衡與順應性力控")
        GUARD("確定性安全圍欄 (Safety Cage / FPGA)<br/>獨立狀態機與毫秒級硬體熔斷")
        ACT("關節電機驅動器 (Actuators)")
    end

    CAM --> VLM
    CAM --> WM
    CAM --> VLA
    TAC --> VLA
    TAC --> WBC
    IMU --> WBC

    VLM -->|"子目標指令 (Sub-goals)"| VLA
    WM -->|"空間佔用與安全邊界"| IK
    VLA -->|"連續動作序列 (Action Chunks)"| IK
    IK -->|"目標關節位姿 / 速度"| WBC
    WBC -->|"期望力矩指令 (Torque Cmd)"| GUARD
    GUARD -->|"合法 PWM / CAN 訊號"| ACT
    TAC -.->|"異常力矩硬體直連中斷"| GUARD
```

### 圖二：全生命週期時序圖 (Lifecycle Sequence Diagram)
```mermaid
sequenceDiagram
    autonumber
    actor User as 使用者 / 任務調度器
    participant S2 as System 2 (VLM + World Model)
    participant S1 as System 1 (VLA / Diffusion Policy)
    participant RTOS as 底層伺服層 (WBC / RL Policy)
    participant Guard as 安全圍欄 (Safety Cage)
    participant HW as 物理關節與感測器

    User->>S2: 下達高層指令 (如：「幫我把桌上的水杯拿過來」)
    activate S2
    S2->>S2: 語意拆解 + 3D 空間語意地圖定位
    S2-->>S1: 輸出條件向量 (Task Embedding + 目標座標)
    deactivate S2

    loop 動作生成週期 (20ms - 100ms / 10-50 Hz)
        activate S1
        HW->>S1: 同步視覺幀 + 觸覺張量 + 關節狀態
        S1->>S1: Diffusion Policy 多步去噪採樣 (Action Chunking)
        S1-->>RTOS: 下發未來 K 步平滑軌跡點
        deactivate S1
    end

    loop 即時伺服閉環 (1ms - 2ms / 500-1000 Hz)
        activate RTOS
        HW->>RTOS: 讀取高頻 IMU 與關節編碼器回饋
        RTOS->>RTOS: 計算全身動力學與順應性補償力矩
        RTOS->>Guard: 請求輸出關節力矩指令 (Torque Cmd)
        activate Guard
        alt 參數位於安全包絡線內
            Guard->>HW: 放行指令至電機驅動器
        else 偵測到超速 / 奇異點 / 碰撞力矩超標
            Guard->>HW: 觸發 1ms 硬體阻尼煞車與力矩歸零
            Guard-->>S1: 發出異常中斷與重規劃請求 (Re-plan)
        end
        deactivate Guard
        deactivate RTOS
    end
```

### 圖三：動態數值與阻尼狀態圖 (Dynamic Control & Damping State Diagram)
```mermaid
stateDiagram-v2
    [*] --> IDLE_STANDBY : 系統上電與感測器校準完成

    IDLE_STANDBY --> AUTONOMOUS_EXEC : 接收合法任務指令且安全檢查通過
    
    state AUTONOMOUS_EXEC {
        [*] --> FREE_SPACE_MOTION
        FREE_SPACE_MOTION --> COMPLIANT_CONTACT : 觸覺/六維力感測器接觸目標物
        COMPLIANT_CONTACT --> FREE_SPACE_MOTION : 完成抓取/釋放並脫離接觸
    }

    AUTONOMOUS_EXEC --> DEGRADED_DAMPING : AI 信心度低 / 動作預測方差過大 / 輕微外力推擠
    DEGRADED_DAMPING --> AUTONOMOUS_EXEC : 重新對齊空間地圖且動作收斂
    DEGRADED_DAMPING --> EMERGENCY_LOCK : 姿態傾角超限或連續重試失敗

    AUTONOMOUS_EXEC --> EMERGENCY_LOCK : 觸發硬體安全圍欄 (超速/過流/碰撞衝擊)
    EMERGENCY_LOCK --> SAFE_RECOVERY : 人工確認排除障礙並重置狀態機
    SAFE_RECOVERY --> IDLE_STANDBY : 緩慢回零位 (Zero-Torque Homing)
```

### 圖四：安全邊界與算力/顯存熔斷圖 (Safety Boundary & Resource Circuit Breaker)
```mermaid
graph LR
    subgraph Compute_Isolation ("算力與顯存硬隔離邊界")
        direction TB
        VRAM_S2("System 2 顯存池 (VRAM Partition A)<br/>限制上限：70% 總顯存<br/>超時熔斷：> 500ms 自動丟棄舊幀")
        VRAM_S1("System 1 策略顯存池 (VRAM Partition B)<br/>鎖定保留：25% 總顯存 (CUDA Graphs 預分配)<br/>超時熔斷：> 30ms 沿用上一步軌跡外推")
        RTOS_MEM("RTOS 確定性記憶體池 (SRAM / Lock-Memory)<br/>完全獨立於 GPU，零動態記憶體分配")
    end

    subgraph Hardware_Interlock ("實體層級硬體熔斷器 (Hardware Interlock)")
        direction TB
        LIMIT_1("運動學限位檢查<br/>關節角度 in [min, max]<br/>角速度 <= limit")
        LIMIT_2("動力學功率與力矩限制<br/>單關節力矩 <= rated<br/>總線電流 <= fuse")
        LIMIT_3("看門狗計時器 (Watchdog Timer)<br/>超過 2ms 未收到 RTOS 心跳即切斷動力電")
    end

    VRAM_S2 -.->|"異步非阻塞通訊 (Lock-Free Ring Buffer)"| VRAM_S1
    VRAM_S1 -.->|"DMA 零拷貝共享記憶體"| RTOS_MEM
    RTOS_MEM --> LIMIT_1
    LIMIT_1 --> LIMIT_2
    LIMIT_2 --> LIMIT_3
    LIMIT_3 -->|"安全開關 (STO - Safe Torque Off)"| MOTOR("電機動力級斷電保護")
```

### 表一：全階段資源調配與防禦矩陣表 (Resource Allocation & Defense Matrix)

| 系統階段 / 層級 | 執行週期與延遲預算 | 算力與記憶體配置策略 | 核心輸入 / 輸出張量規格 | 異常與失效防禦機制 (Fallback) |
| :--- | :--- | :--- | :--- | :--- |
| **Phase 1：多模態感知輸入 (Sensory Ingress)** | 30 – 100 Hz (延遲 < 5ms) | 零拷貝 (Zero-Copy) DMA 通道直通共享記憶體，硬體時間戳對齊 | In: 原始影像流、力覺波形<br/>Out: 對齊後的 RGB-D [B, C, H, W] 與力覺 [B, 6] | **感測器掉幀熔斷**：單一斷訊自動降級純本體感知力控並減速 |
| **Phase 2：高層任務規劃 (System 2 / VLM & WM)** | 1 – 5 Hz (延遲預算 < 300ms) | 獨立 GPU 串流與顯存配額（上限 70%），INT4/FP8 量化 | In: 自然語言指令 + 關鍵幀<br/>Out: 任務子目標 [B, D] 與 3D 空間約束邊界 | **推理超時旁路**：> 500ms 未返回維持子目標懸停或保守安全動作 |
| **Phase 3：動作策略生成 (System 1 / VLA & Diffusion)** | 10 – 50 Hz (延遲預算 < 20ms) | 鎖定專屬 25% VRAM，TensorRT / CUDA Graph 消除啟動開銷 | In: 視覺特徵 + 本體狀態 [B, N_dof]<br/>Out: 未來 K 步關節軌跡 [B, K, N_dof] | **Action Chunking 緩衝**：單次預測未來 8–16 步；超時自動消耗緩衝並平滑插值 |
| **Phase 4：底層伺服與治理 (RTOS / WBC & Safety Cage)** | 500 – 1000 Hz (嚴格確定性 < 1ms) | 運行於獨立即時核心 (RTOS/FPGA)，鎖定實體記憶體 (mlockall) | In: 目標軌跡 + 高頻 IMU/編碼器<br/>Out: 關節目標力矩 τ [N_dof] | **硬體級 STO 熔斷**：獨立 FPGA 監控越界，1ms 內切斷電源並啟動高阻尼煞車 |
