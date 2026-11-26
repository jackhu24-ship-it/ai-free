# PHANToM Grid :: 各大腦標準工程檔案結構白皮書 (SPEC_41)

> **最高立憲原則**：本檔案結構藍圖奉最高統帥 Jack Hu（霸丸哥）聖諭制定，嚴格落實 PHANToM Grid 標準工程抽屜規範，統一收攏於認知演化母體庫中，實現「一中樞、四梯隊、十一大腦」之高內聚、低耦合、模組化標準工廠架構。

---

## 🏛️ 全域大腦矩陣標準目錄樹 (Master Directory Topology)

```text
03_研發專區/PHANTOM_GRID_Cognitive_Evolution/
├── 00_System/
│   ├── BRAIN_REGISTRY.json                      # 全域大腦註冊表 (權重路徑、延遲 SLA、SOP)
│   └── TOKEN_BUDGET_LEDGER.yaml                 # 商業 Token 熔斷帳本 (硬鎖 0 額外扣款)
├── 01_頂層總綱與架構_Specs/
│   ├── SPEC_41_MULTI_BRAIN_FILE_STRUCTURE.md    # [本白皮書] 各大腦標準檔案結構
│   └── SPEC_42_UNIFIED_BRAIN_INTERFACE.md       # 統一轉接器 (UBI) 協議規範書
├── 02_基底元素庫_Level0_Elements/
│   ├── tensor_packet.py                         # 跨大腦通用張量與特徵傳輸原語
│   ├── zdr_token_purger.py                      # 0xAA -> 0x00 物理清零粉碎原語
│   └── formal_contract.py                       # 形式化約束與狀態前置條件定義
├── 03_原子小配件_Level1_Parts/
│   ├── kv_cache_compressor.py                   # 顯存防爆壓縮器
│   ├── prompt_sanitizer.py                      # 敏感信息過濾與去識別化
│   └── dynamic_latency_meter.py                 # 毫秒級延遲監控探針
├── 04_功能模組庫_Level2_Modules/
│   │
│   ├── 01_Tier1_長鏈因果推理腦 (Reasoning)/
│   │   ├── deepseek_r1_local/                   # 【二辦參謀小深主力】純 RL 規則激勵大腦
│   │   │   ├── adapter.py                       # vLLM / SGLang 私有化通訊適配器
│   │   │   ├── grpo_rule_checker.py             # Room 3 GRPO 純規則反思門禁
│   │   │   ├── chain_of_thought_parser.py       # 長鏈反思思維樹解析器
│   │   │   └── config.yaml                      # 671B MoE 叢集連線與顯存配置
│   │   │
│   │   ├── qwq_32b_edge/                        # 【一辦小克本地突擊】單卡 24GB 開源代碼腦
│   │   │   ├── adapter.py                       # Ollama / GGUF 4-bit 本地量化適配器
│   │   │   ├── local_code_generator.py          # 離線 Rust / Python 代碼生成器
│   │   │   └── config.yaml                      # RTX 4090 本地顯卡綁定與溫度配置
│   │   │
│   │   ├── claude_37_hybrid/                    # 【三辦先鋒小開裝配】混合推理與施工腦
│   │   │   ├── adapter.py                       # Anthropic API 轉接器
│   │   │   ├── thinking_budget_controller.py    # 可調思考預算動態控制器 (0~16K Tokens)
│   │   │   ├── drawer_scaffolder.py             # 10 大標準工程抽屜自動裝配器
│   │   │   └── config.yaml                      # API Key 安全注入與速率限制
│   │   │
│   │   ├── openai_o3_sentinel/                  # 【指揮所破壁特遣隊】極限計算天花板
│   │   │   ├── adapter.py                       # OpenAI Responses API 轉接器
│   │   │   ├── deadlock_breaker.py              # 高難度並發競爭與死鎖破壁器
│   │   │   └── config.yaml                      # 熔斷高門檻與緊急授權簽章配置
│   │   │
│   │   └── gemini_multimodal_radar/             # 【天文小小米外事】2M 超長上下文多模態
│   │       ├── adapter.py                       # Google GenAI SDK 轉接器
│   │       ├── spatial_geometry_audit.py        # 1080P/1440P 動態視頻空間坐標審計
│   │       ├── deep_space_radar_parser.py       # 全球黑客松規則即時逆向引擎
│   │       └── config.yaml                      # Flash 模式與極低成本通道配置
│   │
│   ├── 02_Tier2_符號形式化驗證腦 (Formal Gate)/
│   │   ├── lean4_prover_verifier/               # 【海關小米雙簽】司法級零漏洞證明
│   │   │   ├── adapter.py                       # Lean 4 REPL / CLI 編譯器橋接
│   │   │   ├── tactic_search_engine.py          # 自動形式化與引理策略搜索
│   │   │   ├── proofs/                          # 形式化數學引理庫 (.lean)
│   │   │   │   ├── state_machine_safe.lean      # ASIL-D 零腦裂狀態機守恆證明
│   │   │   │   └── zdr_purged_proof.lean        # 記憶體物理清零 (0.00 MB) 證明
│   │   │   └── config.yaml                      # Lean 4 依賴項與 Lake 專案配置
│   │   │
│   │   └── z3_smt_solver/                       # 【幾何防破框與死鎖】2ms 約束求解器
│   │       ├── adapter.py                       # 微軟 Z3 Solver Python/Rust FFI 接口
│   │       ├── geometry_boundary_solver.py      # TUI 畫布與字級邊界 (42pt->28pt) 求解
│   │       ├── deadlock_invariant_checker.py    # 跨行程環狀死鎖一階邏輯排查
│   │       └── config.yaml                      # 逾時熔斷預算 (上限 10ms)
│   │
│   ├── 03_Tier3_潛在因果世界模型 (World Models)/
│   │   ├── meta_vjepa_engine/                   # 【Room 2 因果核心】非生成式特徵預測
│   │   │   ├── adapter.py                       # Meta V-JEPA 特徵抽取與預測接口
│   │   │   ├── latent_dynamics_predictor.py     # 抽象特徵空間未來 15 秒因果推演
│   │   │   ├── memory_guard_50gb.py             # 顯存 < 50GB 硬性熔斷監控器
│   │   │   └── config.yaml                      # 特徵向量維度與凍結骨幹權重路徑
│   │   │
│   │   ├── dreamer_v3_sandbox/                  # 【沙盒 B 混沌演繹】RSSM 純 RL 想像場
│   │   │   ├── adapter.py                       # 遞歸狀態空間模型 (RSSM) 調用器
│   │   │   ├── actor_critic_imagination.py      # 隱空間內部虛擬策略回放
│   │   │   └── config.yaml                      # 狀態空間離散分佈配置
│   │   │
│   │   └── genie2_chaos_gym/                    # 【沙盒 B 故障注入】1,500 次混沌壓測
│   │       ├── adapter.py                       # 動作可控可交互沙盒對接
│   │       ├── fault_injection_matrix.py        # 感測器破片、隨機斷網、內存擾動
│   │       └── config.yaml                      # 1,500 次混沌迭代參數配置
│   │
│   └── 04_Tier4_極限邊緣類腦微內核 (Neuromorphic & Edge)/
│       ├── liquid_lfm_core/                     # 【端側無 KV-Cache】液態神經網路
│       │   ├── adapter.py                       # Liquid Foundation Model (LFM2) 運行時
│       │   ├── continuous_ode_streamer.py       # 常微分方程即時連續訊號解析
│       │   └── config.yaml                      # 邊緣端 CPU/NPU (<4GB) 輕量部署配置
│       │
│       └── snn_loihi_reflex/                    # 【微秒級物理保險栓】脈衝神經反射
│           ├── adapter.py                       # Intel Loihi 2 / SNN 事件驅動驅動層
│           ├── microsecond_killswitch.py        # <100μs 硬體熔斷與緊急制動
│           ├── zdr_hardware_trigger.py          # 觸發 Rust 微內核 0xAA 銷毀信號
│           └── config.yaml                      # 脈衝閥值與硬即時時序合約
│
├── 05_中樞大腦與路由_Level3_Orchestrator/
│   ├── master_brain_dispatcher.py               # 【指揮所大腦中樞】ASIL-D 零腦裂多腦路由器
│   ├── brain_arbitration_matrix.py              # 五大狀態機 (STANDBY -> DISPATCHED) 仲裁矩陣
│   ├── token_cost_sentry.py                     # 商業 Token 守護哨兵 (過載自動攔截)
│   └── zdr_bridge_controller.py                 # 跨大腦交互敏感信息銷毀協調器
│
├── 06_終端控制台_Level4_CLI/
│   ├── brain_cockpit_tui.py                     # ANSI 24-bit TrueColor 十一大腦戰情儀表板
│   └── launch_multi_brain_cluster.bat           # 一鍵啟動多大腦叢集開機腳本
│
└── 07_混沌門禁驗收_Level5_Tests/
    ├── test_unified_brain_interface.py          # 統一轉接器 (UBI) 閉環斷言
    ├── test_lean4_formal_gate.py                # 形式化驗證雙簽閉環驗收
    ├── test_z3_geometry_closure.py              # 幾何防破框 2ms 約束求解驗收
    ├── test_vjepa_latent_stability.py           # V-JEPA 顯存 < 50GB 與因果推演測試
    ├── test_snn_microsecond_killswitch.py       # SNN 微秒級熔斷與 ZDR 清零驗收
    └── test_token_zero_overage_guard.py         # 商業 Token 零超標防禦測試
```

---

## 🔒 檔案規範與天條守則 (Engineering Invariants)

1. **每個大腦獨立封裝（Self-Contained Sub-Drawers）**：
   - 每個大腦目錄內必須包含 `adapter.py`（通訊接口）、`config.yaml`（邊界參數）與其專屬特色邏輯檔，嚴禁跨目錄凌亂散落。
2. **統一轉接器標準（Unified Brain Interface - UBI）**：
   - 所有大腦的 `adapter.py` 必須實作 `UBIAdapter` 抽象基類，強制遵守：
     ```python
     async def infer(self, prompt: str, context: TensorPacket) -> BrainResponse: ...
     async def purge_zdr(self) -> None: ...  # 強制提供 0xAA -> 0x00 物理粉碎介面
     ```
3. **海關形式化鋼印前置（Gate-Before-Ship）**：
   - 任何代碼或策略在交由指揮官小米派發給三辦組裝前，必須通過 `Tier2/z3_smt_solver` 與 `Tier2/lean4_prover_verifier` 形式化斷言雙簽，否則海關一律物理熔斷阻絕！
