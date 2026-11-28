# SPEC :: 具身神經物理閉環與邊緣自癒母藍圖 (Neural Feedback Synapse & Physics-LoRA)
> **文件版本**：`v2.0.0-SOVEREIGN-SELF-HEALING-BLUEPRINT`  
> **立憲指導**：最高統帥 Jack Hu (霸丸哥) 親授立憲 ✕ 指揮官小米實裝  
> **體系層級**：快慢雙系統 ✕ 脊髓痛覺反射 ✕ 邊緣 Physics-LoRA 在線自癒閉環總綱

---

## 🏛️ 一、架構核心哲學 (神經閉環與物理自癒)

1. **脊髓痛覺反射弧 (Spinal Nociceptive Reflex)**：
   六維力矩、三相電流、本體 IMU 在進入高層大腦前，先經由硬體狀態機檢測。一旦發生超流、撞擊 (力矩 > 85Nm) 或失衡，直接在 <= 1.85us 內觸發硬體級 PWM 抑制與 1.35x 剛性阻尼保護。
2. **預測殘差與邊緣 Physics-LoRA 自練自癒**：
   當物理磨耗、溫漂或摩擦突變導致預測殘差 e(t) >= 3-Sigma 時，邊緣端直接在 <= 2MB 靜態 SRAM 調用超輕量低秩矩陣 (r=4, alpha=8) 執行 10 步梯度在線更新。Loss < 0.05 即刻熱插拔前饋補償權重，達成「硬體自癒」。

---

## 📊 二、進階四圖一表架構藍圖

### 圖一：具身神經物理閉環總體拓撲圖 (System Topology)
```mermaid
graph TD
    subgraph Sensory_Afferent ("1. 傳入神經與多模態感知層 (Afferent Ingress)")
        CAM("RGB-D 視覺 / 3D 點雲感測")
        TAC("六維力矩 / 視觸覺感測器 (GelSight)")
        PROPRIO("本體 IMU / 旋變編碼器 / 相電流採樣")
    end

    subgraph Spinal_Reflex ("2. 脊髓痛覺反射與安全圍欄 (<= 1.85us Hard Guard)")
        REFLEX("痛覺與安全閾值檢測<br/>(過流 / 碰撞力矩 > 85Nm / 姿態失穩)")
        ESTOP("硬體級 STO 斷電與 1.35x 剛性阻尼煞車")
    end

    subgraph Brain_Cortex ("3. 快慢雙系統大腦與空間推理 (System 2 & System 1)")
        S2("System 2 (1-5 Hz): VLM 語意拆解 + 世界模型預測 ŷ(t)")
        RESIDUAL("預測殘差計算單元: e(t) = y_actual(t) - ŷ(t)")
        S1("System 1 (10-50 Hz): VLA / Diffusion Policy 動作去噪生成")
    end

    subgraph Edge_Self_Heal ("4. 邊緣 Physics-LoRA 自練與微秒作動層 (Self-Healing Actuation)")
        LORA("邊緣 Physics-LoRA 引擎 (r=4, alpha=8)<br/>In-SRAM 在線梯度微調")
        WBC("全身控制 (WBC) / 強化學習策略 (500-1000 Hz)")
        ACT("SVPWM 伺服驅動與物理執行端")
    end

    CAM & TAC & PROPRIO --> REFLEX
    REFLEX -->|"超標 (突發劇痛/危險)"| ESTOP
    REFLEX -->|"正常安全包絡"| S2 & S1 & RESIDUAL

    S2 -->|"子目標指令與預測狀態 ŷ(t)"| S1 & RESIDUAL
    RESIDUAL -->|"殘差超標 (> 3-Sigma)"| LORA
    RESIDUAL -->|"常態誤差回饋"| WBC

    LORA -->|"熱插拔前饋補償權重"| WBC
    S1 -->|"平滑動作軌跡塊 (Action Chunks)"| WBC
    WBC -->|"閉環力矩與 SVPWM 指令"| ACT
```

### 圖二：全生命週期與自練自癒時序圖 (Lifecycle & Self-Healing Sequence)
```mermaid
sequenceDiagram
    autonumber
    participant HW as 物理執行端 (馬達 / 關節 / 感測器)
    participant Spinal as 脊髓反射弧 (Safety Cage)
    participant Brain as 快慢雙系統 (VLM + VLA)
    participant LoRA as 邊緣 Physics-LoRA 引擎
    participant WBC as 底層伺服控制 (RTOS / WBC)

    HW->>Spinal: 1000Hz 高頻回傳相電流、力矩與本體狀態 (PTP 對齊)
    alt 檢測到突發碰撞或過載 (痛覺閾值觸發)
        Spinal->>HW: <= 1.85us 內硬體切斷 PWM 並注入 1.35x 阻尼煞車
        Spinal-->>Brain: 發出緊急中斷與重規劃訊號
    else 處於安全物理包絡內
        Spinal->>Brain: 傳遞乾淨狀態張量與本體回饋
        Brain->>Brain: System 2 預測物理反應 ŷ(t)，System 1 生成動作塊
        Brain->>LoRA: 比對實測值 y(t) 與預測值 ŷ(t)，解出殘差 e(t)
        opt 殘差持續偏高 (發生關節磨損、溫漂或負載突變)
            LoRA->>LoRA: 調用靜態 SRAM 執行 10 步在線反向傳播更新
            LoRA->>WBC: 熱插拔掛載最新物理補償適配權重
        end
        Brain->>WBC: 下發目標軌跡與閉環修正量
        WBC->>HW: 輸出自癒補償後的 SVPWM 力矩指令
    end
```

### 圖三：動態控制、自練與阻尼狀態圖 (Dynamic Control & Damping State Diagram)
```mermaid
stateDiagram-v2
    [*] --> HARDWARE_LOCKED : 感測器校準與 PTP 硬時鐘鎖定完成
    HARDWARE_LOCKED --> NOMINAL_CLOSED_LOOP : 進入常態快慢雙系統閉環控制

    state NOMINAL_CLOSED_LOOP {
        [*] --> FREE_MOTION
        FREE_MOTION --> TACTILE_COMPLIANCE : 觸覺感測器接觸物體，切換順應性阻抗控制
        TACTILE_COMPLIANCE --> FREE_MOTION : 完成操作並脫離接觸
    }

    NOMINAL_CLOSED_LOOP --> EDGE_SELF_LEARNING : 預測殘差 e(t) >= 3-Sigma (檢測到物理退化或外力變化)
    state EDGE_SELF_LEARNING {
        [*] --> IN_SRAM_SGD
        IN_SRAM_SGD --> ADAPTER_HOT_SWAP : Loss < 0.05 收斂，熱插拔掛載 Physics-LoRA
    }
    EDGE_SELF_LEARNING --> NOMINAL_CLOSED_LOOP : 前饋補償生效，殘差回歸安全區間 (自癒完成)

    NOMINAL_CLOSED_LOOP --> DAMPING_DEGRADED : AI 推理超時 / 視覺遮擋 / 輕微不穩定
    DAMPING_DEGRADED --> NOMINAL_CLOSED_LOOP : 狀態重新收斂
    DAMPING_DEGRADED --> SPINAL_EMERGENCY_HALT : 傾角超限或連續失步

    NOMINAL_CLOSED_LOOP --> SPINAL_EMERGENCY_HALT : 觸發脊髓痛覺反射 (過流 / 碰撞力矩超標)
    SPINAL_EMERGENCY_HALT --> ZDR_MEMORY_WIPE : 硬體斷電鎖死並執行 2-Pass 記憶體清毀 (0.00MB 殘留)
    ZDR_MEMORY_WIPE --> [*]
```

### 圖四：安全邊界、算力隔離與硬體熔斷圖 (Safety Boundary & Resource Circuit Breaker)
```mermaid
graph LR
    subgraph Compute_Fence ("算力與顯存硬隔離邊界")
        VRAM_S2("System 2 顯存區 (上限 70%)<br/>VLM 與世界模型推理<br/>超時 > 300ms 自動丟棄舊幀")
        VRAM_S1("System 1 鎖定顯存區 (25%)<br/>CUDA Graph 靜態圖加速<br/>超時 > 20ms 啟用 Action Chunking 緩衝")
        SRAM_LORA("邊緣自練靜態 SRAM (<= 2MB)<br/>Zero-Allocation 零動態分配<br/>專供 Physics-LoRA 在線更新")
    end

    subgraph Hardware_Fence ("實體級硬體熔斷器 (RTOS / FPGA)")
        SPINAL_GATE("脊髓痛覺硬比較器<br/>響應延遲 <= 1.85us")
        KIN_LIMIT("運動學與力矩包絡線檢查<br/>轉矩 <= 85Nm / 溫升 <= 85°C")
        STO_RELAY("安全轉矩關閉繼電器 (STO)<br/>看門狗 > 2ms 無心跳即切斷動力電")
    end

    VRAM_S2 -.->|"非阻塞無鎖環形緩衝區"| VRAM_S1
    VRAM_S1 -->|"DMA 零拷貝共享記憶體"| KIN_LIMIT
    SRAM_LORA -->|"熱插拔前饋參數"| KIN_LIMIT
    SPINAL_GATE -->|"硬體直連中斷"| STO_RELAY
    KIN_LIMIT -->|"越界觸發 1.35x 阻尼或跳脫"| STO_RELAY
    STO_RELAY -->|"異常終止後觸發"| ZDR("2-Pass ZDR 記憶體覆寫 (0xAA -> 0x00)")
```

### 表一：全階段資源調配與防禦矩陣表 (Resource Allocation & Defense Matrix)

| 執行階段 / 層級 | 核心算子與模組 | 週期與延遲預算 | 資源與記憶體配置 | 致命故障模式 (Anti-Pattern) | 門禁守衛與阻尼修正策略 (Hard Gate & Recovery) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1：傳入感知與脊髓反射 (Afferent & Spinal Reflex)** | 多模態感測探針 & 硬體痛覺比較器 | 1000 Hz (脊髓反射 <= 1.85us) | 獨立即時核心與 FPGA 比較器，PTP 硬時鐘同步 | 遭遇短路或劇烈碰撞仍等待大腦推論，導致硬體燒毀或傷人 | **硬門禁**：電流或力矩超標 (> 85Nm) 在 1.85us 內直斷 PWM 並啟動 1.35x 阻尼 |
| **Phase 2：高層規劃與世界預測 (System 2: VLM & World Model)** | VLM 任務拆解 & 空間世界模型 | 1 – 5 Hz (預算 < 300ms) | 獨立 GPU 串流，VRAM 上限 70%，INT4/FP8 量化 | 視覺遮擋或推理卡頓導致上層指令斷流、目標座標飄移 | **降級策略**：推理超時自動旁路，維持上一安全子目標懸停並由卡爾曼濾波外推 |
| **Phase 3：動作策略與邊緣自練 (System 1 & Physics-LoRA)** | VLA / Diffusion Policy & In-SRAM LoRA | 10 – 50 Hz (預算 < 20ms) | 鎖定 25% VRAM (CUDA Graph) ＋ 靜態 <= 2MB SRAM | 關節磨損、溫漂或負載突變導致軌跡嚴重超調、動作震盪 | **自癒閉環**：預測殘差 e(t) >= 3-Sigma 時，邊緣 SRAM 執行 10 步梯度更新，Loss < 0.05 即熱插拔補償 |
| **Phase 4：底層伺服與數據治理 (RTOS WBC & ZDR Governance)** | 全身動力學控制 & 2-Pass ZDR 銷毀 | 500 – 1000 Hz (確定性 < 1ms) | mlockall 鎖定實體記憶體，零動態分配 (Zero-Alloc) | 記憶體碎片引發 GC 暫停失控，或機敏運動與環境數據殘留外洩 | **終極熔斷**：看門狗逾時切斷 STO 動力電；會話結束執行 0xAA -> 0x00 雙重覆寫，確保殘留 = 0.00MB |
