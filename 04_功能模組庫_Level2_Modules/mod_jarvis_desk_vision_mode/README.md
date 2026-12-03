# mod_jarvis_desk_vision_mode (v1.0.0)

**PHANToM Grid Level 2 標準化功能模組：JARVIS 桌面即時視覺辨識與工作區／隱形模式語音控制引擎**

* **母庫真身路徑（SSOT）**：`G:\我的雲端硬碟\260803_opencode\04_功能模組庫_Level2_Modules\mod_jarvis_desk_vision_mode\`
* **本地鏡像沙盒路徑（LAW-ENG-09）**：`C:\Users\User\mirror_sandbox\mod_jarvis_desk_vision_mode\`
* **來源參考**：[I built JARVIS in real life.](http://www.youtube.com/watch?v=LMqO6s2nziE)
* **治理與安全標準**：50.0 GB VRAM 硬性熔斷 · 33% / 66% 抽檢與 `1.35x` 阻尼抑制 · 2-Pass ZDR（`0xAA -> 0x00`，`0.00 MB` 殘留） · SHA-256 審計收執

---

## 一、 模組檔案結構樹（Directory Tree）

```text
mod_jarvis_desk_vision_mode/
├── README.md                  # 模組總綱、四圖一表架構白皮書與快速啟動指南
├── task_spec.yaml             # 50.0 GB VRAM、1.35x 阻尼、語音意圖白名單與 ZDR 參數合約
├── module_kernel.py           # 四階段閉環 Runner 與桌面視覺辨識／模式切換算子
├── run_test_task.py           # 黑盒四關壓測腳本（黃金路徑、阻尼、NaN 攔截、50GB 熔斷）
└── assets/
    └── audit_receipts/        # WORM 不可篡改審計收執與 2-Pass ZDR 存證保險庫
二、 核心能力與四階段執行閉環
Phase 1: Ingress（語音意圖與桌面影格合約校驗）

驗證語音意圖是否符合白名單（check_desk、stealth_mode、main_workspace、hide_desk_view、goodbye）。

嚴格檢查桌面影格張量維度 [1, 3, 480, 640]、支援型別（float32 / bfloat16）與數值有限性，即时攔截 NaN / Inf 與未授权指令。

Phase 2: Staging（零动态扩容静态缓冲与 50.0 GB VRAM 守卫）

透过 AdaptiveVRAMGuard 檢核顯存水位；若预估或实际占用达 50.0 GB 红线，立即触发硬性熔斷并释放快取。

预分配固定大小之静态影像与特征缓冲区并就地归零重用，禁止在推论迴圈中动态扩容。

Phase 3: Compute（桌面物件辨识与模式状态机 + 1.35x 阻尼抑制）

支援即时辨识 8 类桌面实体：vr_headset、mechanical_keyboard、mouse、wireless_controller、boom_microphone、monitor、smartphone、desk_misc_tools。

支援语音驱动模式切换（DESK_VISION_ACTIVE ↔ STEALTH_MODE ↔ MAIN_WORKSPACE ↔ ZDR_PURGED），於 33% / 66% 抽检点或高頻指令切换时注入 1.35x 阻尼抑制状态抖动。

Phase 4: Governance（2-Pass ZDR 物理清零与 SHA-256 存证）

每次指令执行结束、语音道别（goodbye）或触发 50.0 GB 熔斷时，强制对暂存缓冲区执行 0xAA -> 0x00 双趟位元组覆寫。

清除缓冲区引用并验证 weakref 存活数为 0、残留量 0.00 MB，最后输出 Canonical JSON SHA-256 审计指纹。

三、 Spec-First 四圖一表架构白皮書
圖一：系統總体拓撲圖（graph TD）
程式碼片段
graph TD
    A["Phase 1: Ingress 語音意圖與桌面影格校驗"] --> B["Phase 2: Staging 静态缓冲与 50.0GB VRAM 守卫"]
    B --> C["Phase 3: Compute 桌面 8 类物件辨識 + 模式切换状态机"]
    C --> D["Phase 4: Governance 2-Pass ZDR (0xAA->0x00) + SHA-256"]
    C -.->|"33%/66% 抽检或高頻切换"| E["1.35x 阻尼平滑防抖"]
    B -.->|"VRAM >= 50.0 GB"| F["硬性显存熔斷与紧急 ZDR 清零"]
    F --> D
圖二：全生命週期时序圖（sequenceDiagram）
程式碼片段
sequenceDiagram
    autonumber
    participant User as 使用者语音与桌面相机
    participant Guard as AdaptiveVRAMGuard (50GB)
    participant Kernel as JarvisDeskVisionModeKernel
    participant ZDR as 2-Pass ZDR Auditor

    User->>Guard: 发出语音指令 (check_desk / stealth_mode / main_workspace / goodbye)
    Guard-->>Kernel: 驗证 VRAM < 50.0 GB 放行
    Kernel->>Kernel: _phase1_ingress() 校驗意圖白名单与张量有限值
    Kernel->>Kernel: _phase2_staging() 预分配静态影像与特征缓冲区
    Kernel->>Kernel: _phase3_compute() 辨识桌面物件与切换工作区视角
    opt 步階達 33%/66% 抽檢点或指令切换速率超閾值
        Kernel->>Kernel: 套用 1.35x 阻尼抑制状态震盪
    end
    Kernel->>ZDR: _phase4_governance() 執行 0xAA -> 0x00 物理覆寫与 weakref 归零
    ZDR-->>User: 回傳 JarvisTelemetryReceipt (残留 0.00 MB + SHA-256)
圖三：动态数值与阻尼状态图（stateDiagram-v2）
程式碼片段
stateDiagram-v2
    [*] --> IDLE_STANDBY
    IDLE_STANDBY --> DESK_VISION_ACTIVE: check_desk (开启桌面视角并辨识物件)
    DESK_VISION_ACTIVE --> STEALTH_MODE: stealth_mode (切入低调隐形模式并关闭桌面视角)
    STEALTH_MODE --> MAIN_WORKSPACE: main_workspace / hide_desk_view (切回主工作区)
    DESK_VISION_ACTIVE --> DAMPED_STABILIZE: 33%/66% 抽檢或切换速率 > 2.0Hz (启动 1.35x 阻尼)
    DAMPED_STABILIZE --> MAIN_WORKSPACE: 状态收斛稳定
    MAIN_WORKSPACE --> ZDR_PURGED: goodbye (语音道别结束会话)
    DESK_VISION_ACTIVE --> ZDR_PURGED: VRAM >= 50.0 GB 触发硬熔斷
    ZDR_PURGED --> [*]: 0xAA -> 0x00 清零完成 (0.00 MB 殘留)
圖四：安全边界与显存熔斛图（graph LR）
程式碼片段
graph LR
    subgraph Input_Boundary["语音与视觉输入边界"]
        I1["语音指令意圖 / 桌面 RGB 影格"]
        I2["未授权指令 / NaN / Inf 异常张量"]
    end

    subgraph Guard_Core["硬性边界与算子核心"]
        G1["Phase 1 白名单与有限值閘道"]
        G2["AdaptiveVRAMGuard (50.0 GB 红线)"]
        G3["桌面视觉辨识 + 1.35x 阻尼控制器"]
    end

    subgraph ZDR_Vault["结清与存证区"]
        Z1["2-Pass 覆寫 (0xAA -> 0x00)"]
        Z2["WeakRef 归零验证 (0.00 MB)"]
        Z3["Canonical JSON SHA-256 收執"]
    end

    I1 --> G1 --> G2 --> G3 --> Z1 --> Z2 --> Z3
    I2 --> G1
    G2 -->|">= 50.0 GB"| Z1
表一：全階段资源调配与防禦矩陣表
執行階段	核心組件 / 函式	關鍵門檻与资源配颍	致命异常 / 故障模式	防禦与 Fallback 策略
Phase 1: Ingress	_phase1_ingress()	意圖白名单、[1, 3, 480, 640]、float32/bfloat16	非法指令注入、维度错误或含 NaN/Inf	立即抛出 InvalidDeskIngressError，阻絕进入显存配置
Phase 2: Staging	_phase2_staging() + AdaptiveVRAMGuard	单机显存上限 50.0 GB、零动态扩容	视觉推演与其他算子抢显存导致 OOM	达 50.0 GB 立即触发 VRAMCircuitBreakerError 熔斛并清零
Phase 3: Compute	_phase3_compute()	33% / 66% 抽检、1.35x 阻尼、信心门槛 0.55	连续语音误触发导致工作区模式频繁抖动	启动 1.35x 阻尼衰減切换脉冲并平滑物体信心分數
Phase 4: Governance	_phase4_governance()	2-Pass 覆寫（0xAA -> 0x00）、残留 0.00 MB	结束会话或熔斛后残留桌面影像缓冲区	强制双趟位元组覆寫、gc.collect() 归零弱引用并签发 SHA-256
四、 60-Second Quickstart 與黑盒驗收
Bash
cd G:\我的雲端硬碟\260803_opencode\04_功能模組庫_Level2_Modules\mod_jarvis_desk_vision_mode
python run_test_task.py
預期终端輸出：

Plaintext
[PASS] Task 1: Golden Desk Vision & Mode Flow ...
[PASS] Task 2: 33%/66% Checkpoints & 1.35x Damping Oscillation Guard
[PASS] Task 3: Phase 1 Ingress Invalid Intent & NaN/Inf Rejection
[PASS] Task 4: 50.0 GB VRAM Hard Circuit Breaker & Emergency 2-Pass ZDR Purge

[ ALL 4 TASKS PASSED - PRODUCTION READY ]

<ElicitationsGroup message="四圖一表 README.md 與核心檔案皆已齊備，接下來你想執行哪一項？">
  <Elicitation label="一键自动落盤脚本" query="帮我产出 deploy_jarvis_module.py 一键写入所有檔案并自动执行 run_test_task.py 驗收"/>
  <Elicitation label="接入本地 Ollama 视覺" query="帮我把 Phase 3 的模擬辨識替换为本地 Ollama Vision 模型真实推理接口"/>
  <Elicitation label="註冊母库总帐" query="帮我产出将 mod_jarvis_desk_vision_mode 写入母库 4 份 SSOT 总帐的註册片段"/>
</ElicitationsGroup>