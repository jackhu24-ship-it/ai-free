# 🏛️ PHANTOM GRID 工具房全域神兵與工具總清冊
### (TOOLS_MASTER_INVENTORY.md)

> **版本**：v1.0.0-SOVEREIGN-MASTER  
> **編撰者**：特助小幫手 & 秘書長小米  
> **權威定錨**：霸丸總指揮官 Jack 哥統帥總庫  
> **目標路徑**：`tools/` 全域目錄

---

## 🧭 工具房宏觀結構導覽（現狀盤點）

目前 `tools/` 工具房內總計收納：
1. **二十座獨立神兵專屬資料夾 (`phantom_grid_*`)**：每一把神兵皆具備獨立資料夾、核心代碼、單元測試、混沌淬火測試（Chaos Quenching）與啟動器。
2. **四十八支散落根目錄的自動化與維運腳本 (`.py`)**：涵蓋指揮所日常管線、二辦戰情系統、影音生成流水線與歷史 SRE 安全稽核工具。

```
tools/
├── 🏆 【核心神兵專屬資料夾庫】 (20 座獨立資料夾)
│   ├── phantom_grid_chaos/       -> 第 1 把神兵: pg-chaos (極限混沌壓測儀)
│   ├── phantom_grid_cinema/      -> 第 2 把神兵: pg-cinema (好萊塢 1080P 影片神兵)
│   ├── phantom_grid_twin/        -> 第 3 把神兵: pg-twin (車載數位孿生與物理仿真)
│   ├── phantom_grid_auto/        -> 第 4 把神兵: pg-auto (車載安全閘道與防火牆)
│   ├── phantom_grid_pilot/       -> 第 5 把神兵: pg-pilot (自主認知導航與時變 A* 大腦)
│   ├── phantom_grid_swarm/       -> 第 6 把神兵: pg-swarm (車隊蜂群去中心化網狀調度)
│   ├── phantom_grid_shield/      -> 第 7 把神兵: pg-shield (零日漏洞核心防禦護盾)
│   ├── phantom_grid_vision/      -> 第 8 把神兵: pg-vision (3D 神經孿生即時渲染視覺儀)
│   ├── phantom_grid_edr/         -> 第 9 把神兵: pg-edr (車載黑盒子事件記錄溯源儀)
│   ├── phantom_grid_fuzz/        -> 第 10 把神兵: pg-fuzz (SOME-IP/DoIP 以太網滲透測試儀)
│   ├── phantom_grid_crdt/        -> 第 11 把神兵: pg-crdt (暗夜脫機自演化引擎)
│   ├── phantom_grid_vault/       -> 第 12 把神兵: pg-vault (主權金庫防核爆冷備份儀)
│   ├── phantom_grid_radio/       -> 第 13 把神兵: pg-radio (V2X 車聯網物理層通訊與星座圖)
│   ├── phantom_grid_bms/         -> 第 14 把神兵: pg-bms (電池神經預測與熱失控防護)
│   ├── phantom_grid_telemetry/   -> 第 15 把神兵: pg-telemetry (微秒級高頻遙測核心)
│   ├── phantom_grid_firmware/    -> 第 16 把神兵: pg-firmware (安全啟動 OTA 簽名儀)
│   ├── phantom_grid_agent/       -> 第 17 把神兵: pg-agent (確定性無幻覺代理核心)
│   ├── phantom_grid_master/      -> 第 18 把神兵: pg-master (主權統一城寨 / 總裝控制核心)
│   ├── phantom_grid_mobility/    -> 特化神兵: pg-mobility (和泰 MaaS 綠色移動調度)
│   └── phantom_grid_quant/       -> 特化神兵: pg-quant (WEEX L3 訂單簿撮合與做市)
│
├── ⚙️ 【指揮所與二辦日常管線工具】 (10 支腳本)
├── 🎬 【影音與多角色立繪宣傳流水線】 (5 支腳本)
└── 🛡️ 【歷史 SRE、安全掃描與雲端治理工具】 (33 支歷史腳本)
```

---

## ⚔️ 第一大區：二十把核心神兵詳細清冊

每一把神兵皆符合 **Rule 26 雙階淬火標準（單元測試 ＋ 混沌酷刑淬火）**，具備微秒級確定性、0 Token 消耗、離線永生特性。

| 編號 | 神兵名稱 | 實體目錄 | 核心啟動指令 (CLI) | 核心功能與演算法 | 適配賽事 / 戰術定位 |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **01** | **pg-chaos** | `phantom_grid_chaos/` | `pytest test_phantom_grid_chaos.py` | 1,500 次地獄級極限混沌壓測、髒數據注入、斷網斷電熔斷驗收 | 全軍全域工程品質驗收門禁 |
| **02** | **pg-cinema** | `phantom_grid_cinema/` | `python phantom_grid_cinema.py` | 方案 B 1080P 廣播級展示影片流水線、32 頻段霓虹音訊波形視覺化 HUD | 國際黑客松 Demo、商業路演宣傳 |
| **03** | **pg-twin** | `phantom_grid_twin/` | `python phantom_grid_twin.py` | 車載底盤動力學、輪速/轉角微秒物理仿真、狀態同步器 | 自動駕駛、數位孿生競賽 |
| **04** | **pg-auto** | `phantom_grid_auto/` | `python phantom_grid_auto.py` | 車載 CAN FD / 以太網安全閘道、深層封包解析、零信任邊界防護 | 車載資安、智慧座艙閘道防禦 |
| **05** | **pg-pilot** | `phantom_grid_pilot/` | `python phantom_grid_pilot.py` | 自主認知導航大腦、時變動態障礙物避障、微秒路徑規劃 | 自主移動機器人、車載智駕導航 |
| **06** | **pg-swarm** | `phantom_grid_swarm/` | `python phantom_grid_swarm.py` | 車隊去中心化蜂群網狀調度、動態選舉、負載即時重平衡 | 智慧物流車隊、無人機/車蜂群協同 |
| **07** | **pg-shield** | `phantom_grid_shield/` | `python phantom_grid_shield.py` | 零日漏洞核心防禦護盾、eBPF 內核級監控、ROP 攻擊即時阻斷 | 底層核心安全、防禦系統滲透 |
| **08** | **pg-vision** | `phantom_grid_vision/` | `python phantom_grid_vision.py` | 3D 神經孿生即時渲染視覺儀、高精環境點雲生成、HUD 直出 | 3D 視覺化、戰情儀表板空間投影 |
| **09** | **pg-edr** | `phantom_grid_edr/` | `python phantom_grid_edr.py` | 車載 EDR 黑盒子事件記錄儀、環形快照記憶體、事故法醫溯源 | 車載合規、保險與行車事故仲裁 |
| **10** | **pg-fuzz** | `phantom_grid_fuzz/` | `python phantom_grid_fuzz.py scan` | SOME-IP / DoIP 車載以太網通訊協定模糊滲透測試神兵 | 車聯網滲透測試、通訊資安認證 |
| **11** | **pg-crdt** | `phantom_grid_crdt/` | `pg-crdt.bat digest` / `evolve` | 暗夜脫機自演化引擎、無監督異常特徵聚類、自動回歸代碼生成 | 離線自適應學習、系統無人值守演化 |
| **12** | **pg-vault** | `phantom_grid_vault/` | `pg-vault.bat seal` / `restore` | 主權真身金庫防核爆冷備份儀、遞迴 Merkle 樹、1 秒無損災難復原 | 帝國主權資產永生、冷錢包/金庫保護 |
| **13** | **pg-radio** | `phantom_grid_radio/` | `pg-radio.bat parse` / `doppler` | C-V2X / DSRC 5.9GHz 物理層通訊、都卜勒頻偏求解、16-QAM 星座圖 HUD | 車聯網通訊、無線通訊訊號分析 |
| **14** | **pg-bms** | `phantom_grid_bms/` | `python phantom_grid_bms.py` | 三元鋰/磷酸鐵鋰電池神經健康預測儀、內阻監控、熱失控預警 | 電動車三電系統、儲能安全防護 |
| **15** | **pg-telemetry** | `phantom_grid_telemetry/` | `python phantom_grid_telemetry.py` | 微秒級高頻遙測核心、極速時序壓縮引擎、日誌吞吐吞吐儀 | 萬級節點大吞吐遙測、物聯網大盤 |
| **16** | **pg-firmware** | `phantom_grid_firmware/` | `python phantom_grid_firmware.py` | 安全啟動 OTA 簽名儀、ED25519 防偽韌體簽署、差分升級驗收 | 車載 OTA 韌體更新、防刷機固件安全 |
| **17** | **pg-agent** | `phantom_grid_agent/` | `python phantom_grid_agent.py` | 確定性代理核心、零幻覺工具調用沙盒、AST 語意安全隔離沙箱 | 通用 Agent 底層、外掛安全執行器 |
| **18** | **pg-master** | `phantom_grid_master/` | `python phantom_grid_master.py` | 主權統一城寨 / 總裝控制核心、全 36 神兵統一調度調用閘道 | 帝國全軍總裝指揮台 |
| **19** | **pg-mobility** | `phantom_grid_mobility/` | `pg-mobility.bat route` | 台灣多模態時變 A* 綠色移動、潮汐重平衡、ISO 14064-1 碳資產計量 | **和泰 AI 黑客松** 首獎專屬神兵 |
| **20** | **pg-quant** | `phantom_grid_quant/` | `pg-quant.bat quote` | 微秒級 L3 訂單簿撮合 (<12µs)、鏈上 Anti-MEV 私有路由做市神兵 | **WEEX AI Wars II** 首獎專屬神兵 |

---

## 🏢 第二大區：指揮所與第二辦公室日常管線工具 (10 支)

這 10 支腳本是支撐平日開發、戰情大盤、監控與審查的骨幹工具：

1. **`office2_server.py`**：第二辦公室後端核心伺服器（預設提供 8765/8766 端口，提供 SSE 即時串流、大盤通訊與戰情看板）。
2. **`office2_engine.py`**：第二辦公室數據計算引擎，負責日誌過濾與前端拓撲計算。
3. **`office2_ui_controller.py`**：第二辦公室前端頁面調度控制器。
4. **`commander_sign.py`**：霸丸總指揮官 Jack 哥專屬權威蓋印與簽章模組。
5. **`commander_seal.py`**：指揮所發布大印（`RELEASE_SEAL.json`）產生與驗證工具。
6. **`outbox_review_engine.py`**：工兵 Bob `02_OUTBOX` 產出物提取、去毒審計與回流歸檔引擎。
7. **`dual_verify_pipeline.py`**：秘書長小米雙簽審查放行管線。
8. **`auto_watchdog_pipeline.py`**：全自動看門狗守護行程（丟檔即學、無人值守雙層認證）。
9. **`path_resolver.py`**：跨電腦動態路徑尋標與 C/G 槽解耦模組（防止路徑寫死）。
10. **`terminal_auto_close.py`**：Windows 桌面潔癖與無用終端機自動清理審計器。

---

## 🎨 第三大區：影音與立繪宣傳生成流水線 (5 支)

負責方案 B 影片製作、角色立繪對白與日常宣傳：

1. **`auto_video_producer.py`**：方案 B 影片生成器基礎版（Edge-TTS 語音合成 + FFmpeg 字幕卡合成）。
2. **`movie_with_avatars.py`**：電影級多角色立繪對白短片生成器（支援哥、小幫手、小米三頭像切換與科技 HUD 介面）。
3. **`multi_voice_producer.py`**：多角色擬真對白獨立音軌批次錄製引擎。
4. **`make_fun_video.py`**：生活樂趣短片全自動生成器（《一人成軍的極致偷懶指南》）。
5. **`sign_immutable_compliance_pdf.py`**：A4 出版級報告 PDF 蓋印與防偽簽名工具。

---

## 🗃️ 第四大區：歷史 SRE、安全掃描與雲端治理工具 (33 支)

這些是初期專案（如 StarChain 時代）鍛造的各項基礎設施維運與靜態安全分析工具，現在作為「技術參考備用庫」：

### 1. 系統健康診斷與 SRE 故障演練 (8 支)
- `check_prod_health.py`：生產環境與即時 API 自動健康檢測。
- `enterprise_health_and_failover.py`：企業級故障轉移與冗餘切換檢測。
- `sre_incident_drill.py`：混沌容器崩潰與網路分區模擬演練。
- `disaster_recovery_drill.py`：模擬災難復原演練。
- `gather_metrics.py`：延遲、錯誤率、功耗與 QBER 指標聚合器。
- `generate_postmortem.py`：故障覆盤與事故檢討報告生成器。
- `backup_prod_snapshot.py`：容器與資料庫配置快照備份器。
- `test_alertmanager_connectivity.py`：警報管理器連線測試。

### 2. 靜態資安掃描 (SAST) 與合規審計 (6 支)
- `full_sast_security_audit.py`：完整源碼靜態安全審計器。
- `oss_sast_scanner.py`：開源相依性與授權合規掃描器。
- `security_hardening_scanner.py`：系統安全加固與漏洞掃描器。
- `trivy_grype_dual_scanner.py`：Trivy ＋ Grype 雙核心容器安全掃描器。
- `qstark_contract_security_auditor.py`：智能合約零知識證明安全審計器。
- `build_sast_executable.py`：安全掃描工具可執行檔封裝器。

### 3. 六階段資源追蹤與 ESG 稽核 (7 支)
- `phase1_resource_allocation_tracker.py` 至 `phase6_opt_compliance_tracker.py`：歷史 1~6 階段資源配置與抗量子密碼（PQC）輪替追蹤器。
- `esg_auditor.py`：SOC-2 / ISO-27001 / GDPR 公開政策合規審計。
- `compliance_cross_checker.py`：文檔與代碼一致性跨層交叉驗證器。
- `coverage_and_quality_gate.py`：95% 測試覆蓋率品質閘門。
- `schedule_compliance_checker.py`：定時合規執行調度器。
- `continuous_sas_audit_scheduler.py`：雙週 SAS-I&F 連續性審計調度器。
- `packager_centennial_release.py`：百年發布版全量打包封裝器。

### 4. 同步、通訊與輔助測試 (12 支)
- `triple_mirror_sync_and_verify.py`：三鏡像硬碟可用空間與 MD5 校驗。
- `append_freeze_and_sync.py`：凍結定錨與多軌同步腳本。
- `standby_wake_orchestrator.py`：多 Agent 待機與喚醒協調器。
- `test_send_mail.py` / `test_send_mail_2.py` / `test_send_mail_3.py`：Gmail API 通訊模組測試。
- `buzz-switch-provider.ps1` / `BUZZ_SWITCHER_README.md`：歷史模型切換腳本。
- `bench2md.py` / `check_keypair.py`：效能基準轉換與密鑰對檢查。

---

## 💡 小幫手的工具房整理與收納建議

為了讓哥平常看工具房一目了然，不再覺得眼花撩亂，小幫手提出一個**「零破壞、高潔癖」的整理方案**供哥拍板：

1. **20 座核心神兵資料夾保持不動（已經很整齊）**：
   - 包含 `phantom_grid_chaos` 到 `phantom_grid_master`，以及 `pg-mobility`、`pg-quant`，維持一神兵一資料夾的尊榮架構。
2. **在 `tools/` 根目錄永久放置本份指南 `TOOLS_MASTER_INVENTORY.md`**：
   - 哥以後任何時候點進 `tools/`，直接看這份清單就能秒懂每一把武器的用途與代號。
3. **若哥同意，後續可將散落在根目錄的歷史腳本分類歸檔（可選）**：
   - 將 33 支歷史維運腳本收納至 `tools/legacy_sre/`（歷史 SRE 庫）。
   - 將 10 支二辦與指揮所腳本收納至 `tools/office_pipeline/`（指揮管線庫）。
   - 將 5 支影音腳本收納至 `tools/media_studio/`（影音工坊庫）。
   - 這樣整個 `tools/` 根目錄就會只剩下清爽的 20 把神兵資料夾與三大分類資料夾，達到極致整潔！

---
*(清冊編撰完成，100% 固化入庫，隨時供總指揮官調閱)*
