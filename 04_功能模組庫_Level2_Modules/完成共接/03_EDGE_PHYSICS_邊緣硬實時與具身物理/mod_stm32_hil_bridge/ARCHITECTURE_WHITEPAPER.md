# PHANToM Grid :: mod_stm32_hil_bridge (PG-MOD-XX) 建築白皮書

> **版本**：2026.12.01-0930-SOVEREIGN-ARCHITECT  
> **立憲依據**：Rule 122（去粗取精、原位壓模）<br>Rule 272（即產即接、出廠即服役）<br>Rule 29 / Rule 43（KICAD/HIL）

---
## 📋 一、系統總體拓撲圖 (System Architecture Topology)

```graph TD
    %% 系統入口
    UserInput[使用者結構化 JSON 輸入]
    
    %% Phase 1: Ingress - Schema 入口
    Phase1_Ingress[Phase 1: Ingress Schema 驗收]
    
    %% Phase 2: Staging - 雙軌管道
    TrackA[Runner.py (外殼狀態機 ➤ TUI/CLI)]
    TrackB[cad_extractor.py (Track B - 圖元萃取)]
    
    %% Phase 3: Compute - 微內核算子
    Phase3_Compute[Phase 3: Compute 微秒級運算]
    RustKernel[Rust 微內核算子 (<=1.85us)]
    TritonOp[Triton 高性能算子]
    
    %% Phase 4: Governance - 熔斷與清零
    Phase4_Gov[Phase 4: Governance]
    VRAMFuse[50.0 GB 顯存硬熔斷]
    ZDR_Clear[2-Pass (0xAA→0x00) 物理清零]
    
    %% 連接邊界
    UserInput --> Phase1_Ingress
    Phase1_Ingress --> TrackA & TrackB
    TrackA --> Phase3_Compute
    TrackB --> Phase3_Compute
    Phase3_Compute --> Phase4_Gov
    Phase4_Gov -->|ZDR 0.00MB| UserInput
    
    %% 额外註記
    style UserInput fill:#f9f,stroke:#333,stroke-width:2px
    style Phase4_Gov fill:#ff9999,stroke:#333,stroke-width:2px
```

---
## 📅 二、生命週期時序圖 (Life Cycle Sequence Diagram)

```sequence
 participant U as 使用者
 participant I as Ingress Schema
 participant R as Runner (Rust)
 participant S as SocketCAN
 participant T as Temperature Sensor
 participant Z as ZDR Clear
 
 U->>I: 輸入結構化請求 (JSON)
 I->>R: 驗收與分類 (Gate 1: 閉環測試)
 R->>S: SocketCAN 總線掛載
 S->>T: 感測溫度/振動數據
 T-->>R: 即時數據回流
 R->>Z: 運算結束後 2-Pass ZDR 清零
 Z-->>I: 清零驗收通知
 I-->>U: 完成回報 (0.00MB 殘留)
```

---
## 🏗️ 三、狀態機轉移圖 (State Diagram)

```stateDiagram-v2
 [*] --> Phase1_Ingress : 請求進入
 Phase1_Ingress --> Phase2_Staging : 通過 Gate 1 (白盒門禁)
 Phase2_Staging --> Phase3_Compute : 通過 Gate 2 (黑盒混沌測試)
 Phase3_Compute --> Phase4_Gov : 運算結案
 Phase4_Gov --> [*] : ZDR 0.00MB 清零後歸位
    %% 逾時或錯誤分支
    note right of Phase4_Gov : 若 VRAM > 50GB → 硬熔斷 (TRIPPED)
    note right of Phase4_Gov : 若 ZDR 殘留 > 0 → 重覆清零
```

---
## 📊 四、全維度工程對照表 (Engineering Matrix Table)

| 參數 | 值 | 單位/說明 | 門禁等級 |
|------|-----|-----------|----------|
| **核心型號** | STM32H743VI6 | Cortex-M7 (M7+M4) | Rule 29 |
| **作業頻率** | 480 MHz | Cortex-M7 主頻 | Rule 119 |
| **SRAM** | 320 KB | 系統靠腦 | Rule 43 |
| **Flash** | 2 MB | 韌體儲存 | Rule 122 |
| **CAN-FD** | 2 × CAN-FD | SocketCAN 介面 | Rule 29 |
| **ADC** | 多通道 | 溫度/振動感測 | Rule 174 |
| **VRAM 門檻** | 50.0 GB | 硬紅線熔斷 | Rule 174 |
| **ZDR 清零** | 2-Pass (0xAA→0x00) | 物理銷毀保證 | Rule 174 |
| **運行延遲** | <=1.85 μs | SRAM 確定性延遲 | Rule 29 |

---
## 📝 五、小米作法备注 (Commander Xiaomi Notes)

1. **依 Rule 122 邊界收斂**：此白皮書僅記錄基礎架構，若有額外外設（如額外 UART、額外 SPI）需依 Rule 177「共接後必有后续动作」另行登錄。
2. **預設 ZDR 合規**：所有运算结束后强制 2-Pass (0xAA → 0x00) 物理清零，确保 0.00MB 殘留。
3. **硬體對應**：此白皮書對應硬體平台 `STM32H743`，登錄至 `comprehensive_module_matrix.yaml` 与 `intent_alias_router.yaml`。

---
## 🔧 六、模组元件清单 (Skeleton Checklist)

- [ ] `task_spec.yaml` - 規格任务与硬门禁参数
- [ ] `module_kernel.py` - Phase 1~4 闭环微内核
- [ ] `zdr_audit.py` - In-place Zero-Fill 与 SHA-256 日志
- [ ] `run_test_task.py` - 4 大强制黑盒验收套件
- [ ] `pipeline_integration.py` - Dual-Stream 非标准流 CUDA Event 握手适配器
- [ ] `deploy_module.py` - 一键部署与自动化验收脚本
- [ ] `assets/` - 资产与审计收据
- [ ] `docs/` - 技术文档

---
## 📌 四、登錄与同步指令 (Post-Creation)

依据 Rule 272 与 Rule 170：

```text
1. 登錄至綜合模組矩陣：
   $ yq write config/comprehensive_module_matrix.yaml 'modules[] | select(.name == "mod_stm32_hil_bridge")' '{}' --append

2. 註冊白話路由：
   $ yq write config/intent_alias_router.yaml 'register: ["STM32H743 HIL Bridge", "mod_stm32_hil_bridge"]'

3. 原子過河同步至母库：
   $ scripts/handoff_guard.py --merge --check-constitution --check-git

4. 7吋看板动态歸位：
   $ POST http://127.0.0.1:9090/telemetry/event (lifecycle_phase: 4, vram_used_mb: 0, zdr_audit_hash: ...)
```