# 未入庫資產與待裁決詳細清單

> 產出時間：2026-11-27 09:10 CST ｜ 裁決時間：2026-11-27 09:49 CST ｜ 製表：指揮官小米 ｜ 呈：最高統帥 Jack Hu（霸丸哥）親裁定音
> 資料來源：`git status --porcelain`、`git diff --name-status`、`git log`、`99_本機SSOT收工冷備份_Local_Snapshot/` 實體掃描

---

## 一、一頁摘要（先看這張）

| 區 | 內容 | 規模 | 目前狀態 | 統帥裁決結果 |
| :--: | :--- | :--- | :--- | :--- |
| **A** | `99_` 本機收工冷備份 | 126 檔 / 19.47 MB | 已被 `.gitignore` 物理阻擋，未進 Git | **A-1：維持本機不進公開 GitHub**（死守 Rule 253 生物隱私） |
| **B** | 6 個嵌套倉庫（gitlink） | 6 個路徑 | 永遠顯示 modified，clone 後為空 | **B-1：先列管不動**（待賽事結案後統一處理） |
| **C** | Rule 205 絕對路徑技術債 | 426 支 `.py` | 已入庫，但含 `C:\` / `G:\` 寫死路徑 | **C-1：只修對外賽事抽屜**（其餘暫緩） |
| **D** | 前班 117 修改 + 667 未追蹤 | 已全數吸收 | 由 `5f04111` / `a9f346b` / `bc6cf4d` 三 commit 入庫 | **結案，無殘留** |

> 結論：**工作樹目前沒有任何「普通檔案」待提交**，只剩 6 個嵌套倉庫的髒狀態；統帥已親裁定音 A 區與 B 區處置，全案正式封箱。

---

## 二、A 區：`99_` 本機 SSOT 收工冷備份（待裁決主體）

### 2.1 目錄結構與性質

| 子目錄 | 檔數 | 大小 | 內容性質 | 處置建議 |
| :--- | ---: | ---: | :--- | :--- |
| `snapshots` | 5 | 10.51 MB | 統帥真身照、五官標註、錄音 | 紅燈：永久留本機 |
| `audit_ledger` | 14 | 6.07 MB | 交接與憲法歷史備份（含 handoff 快照） | 留本機稽核；不進公開庫 |
| `(根目錄)` | 27 | 1.68 MB | 憲法/交接/SSOT 主檔與部署腳本 | 留本機；憲法類已另行入庫 |
| `video_studio_cache` | 8 | 0.99 MB | 影音渲染暫存 | 可清除 |
| `video_studio` | 7 | 0.07 MB | 影音工作室產出與快取 | 不進公開庫 |
| `modules` | 19 | 0.03 MB | Level 2 模組源碼（含 sovereign_ssot_crossing） | 源碼已入庫；備份留本機 |
| `zero_cost_token_router` | 19 | 0.03 MB | 零成本 Token 路由模組 | 評估後可入庫 |
| `scripts` | 2 | 0.02 MB | 本機工具腳本 | 留本機 |
| `templates` | 1 | 0.02 MB | 模板 | 留本機 |
| `memory` | 8 | 0.02 MB | 記憶體/坑位帳/生物計量向量 | 紅燈：生物計量永久留本機 |
| `competitions` | 13 | 0.01 MB | phantom_trinity_challenge 賽事草稿 | 草稿；不進公開庫 |
| `tests` | 2 | 0.01 MB | 本機測試 | 留本機 |
| `config` | 1 | 0.00 MB | 同步白名單設定 | 已入庫 |
| **合計** | **126** | **19.47 MB** |  |  |

### 2.2 🚨 紅燈：統帥真身生物計量（5 檔，永久不得進公開庫）

| 檔案 | 大小 | 風險 |
| :--- | ---: | :--- |
| `memory/sovereign_facial_landmarks.json` | 1,543 B | 肖像／聲紋／五官幾何，屬 Rule 253 最高隱私級 |
| `memory/sovereign_visual_profile.json` | 549 B | 肖像／聲紋／五官幾何，屬 Rule 253 最高隱私級 |
| `memory/sovereign_voiceprint.json` | 493 B | 肖像／聲紋／五官幾何，屬 Rule 253 最高隱私級 |
| `snapshots/sovereign_five_senses_annotated.png` | 479,987 B | 肖像／聲紋／五官幾何，屬 Rule 253 最高隱私級 |
| `snapshots/sovereign_jack_face.jpg` | 187,899 B | 肖像／聲紋／五官幾何，屬 Rule 253 最高隱私級 |

### 2.3 為什麼小米判定「不進 GitHub」

1. **隱私不可逆**：GitHub 公開庫一旦推送，歷史 commit 即永久可追溯，刪檔也無法真正抹除（需 force-push 改寫歷史，屬 Rule 209 禁止之破壞性操作）。
2. **無交付價值**：冷備份是「收工當下的本機狀態快照」，含大量暫存、快取與重複的 handoff 歷史，對評審與外部開發者只有噪音。
3. **已有正規出口**：真正有價值的源碼（`modules/sovereign_ssot_crossing`、`config/pawn_sync_whitelist.json`、`scripts/` 工具）已走正式抽屜入庫，不需要靠冷備份搬運。

### 2.4 可考慮再入庫的候選（若哥要）

| 候選 | 理由 | 風險 |
| :--- | :--- | :--- |
| `zero_cost_token_router/`（19 檔） | 零成本 Token 路由屬全軍通用戰力 | 需先過 Rule 205 路徑檢查與 Rule 206 五門禁 |
| `scripts/`（2 檔） | 本機工具，可能可共用 | 多為本機專用，價值有限 |
| `competitions/phantom_trinity_challenge/`（13 檔） | 賽事草稿，已有四圖一表骨架 | 屬草稿，未過賽事合規，不宜公開 |

---

## 三、B 區：6 個嵌套倉庫（gitlink 髒狀態）

| 路徑 | 內層 HEAD | 內層未提交行數 |
| :--- | :--- | ---: |
| `01_賽事專區/202610_AWS_CDS_Agentic_AI_Hackathon` | `6a3e3be` | 12 |
| `01_賽事專區/202610_OpenCode_Match3_AgentWorkflow` | `a7a0c36` | 2 |
| `01_賽事專區/202610_Qloo_Agentic_AI_Hackathon` | `ac2136b` | 14 |
| `01_賽事專區/202611_Future_Health_Innovation_AbuDhabi/02_SourceCode` | `1e6ece3` | 6 |
| `01_賽事專區/202611_Meta_VR_Start_Developer_Competition` | `6e8f0dd` | 22 |
| `01_賽事專區/202611_YouCam_Skin_AI_VTO_Hackathon` | `66953a5` | 8 |

**病灶**：這 6 個路徑在外層 repo 被記錄為 mode `160000`（gitlink），但 `.gitmodules` 沒有對應設定。造成三個後果：

1. `git status` 永遠顯示 modified，真正的變更被噪音淹沒。
2. 任何人 clone 這個 repo，這 6 個目錄會是**空殼**，內容完全缺失。
3. 內層 commit 無法被外層追蹤，等於 6 個「法外孤島」。

**統帥裁決結果**：採納 **B-1（保守，推薦）**：先維持現狀不動，在本清單立案列管；等賽事結案後再一次性處理。

---

## 四、C 區：Rule 205 絕對路徑技術債

全庫追蹤中的 `.py` 共檢測出 **426 支**含 `C:\` / `G:\` / `我的雲端硬碟` 寫死路徑。這不是本班造成，而是長期累積的技術債；本次賽事出海只強制約束「對外交付抽屜」，故未全面動刀。

| 目錄 | 支數 |
| :--- | ---: |
| `03_研發專區/` | 60 |
| `src/` | 49 |
| `04_功能模組庫_Level2_Modules/` | 47 |
| `01_賽事專區/` | 46 |
| `tools/` | 40 |
| `scripts/` | 22 |
| `00_👑_霸丸總指揮官專用特區/` | 18 |
| `02_Knowledge/` | 16 |
| `00_Command_HQ/` | 7 |
| `auto_copilot/` | 6 |
| `05_商業展示專區/` | 5 |
| `06_終端控制台_Level4_CLI/` | 5 |

**統帥裁決結果**：採納 **C-1**，列為長期重構隊列，優先處理 `01_賽事專區/` 內已對外發布的抽屜；其餘本機工具暫緩。

---

## 五、D 區：前班 117 修改 + 667 未追蹤 的去向（已結案）

| Commit | 時間 | M | A | 說明 |
| :--- | :--- | ---: | ---: | :--- |
| `5f04111` | 11-26 22:05 | 42 | 1,745 | 賽事規格與四圖一表整併 |
| `a9f346b` | 11-26 22:02 | 14 | 317 | 憲法同步、AGENTS1~8、Rule 253 |
| `bc6cf4d` | 11-26 22:24 | 68 | 5,184 | Level 2 模組、多智能體引擎、測試 |
| **合計** |  | **124** | **7,246** | 前班遺留已全數吸收 |

> 誠實說明：上述三個 commit 由另一班次執行，吸收了當時的 117 修改與 667 未追蹤。本班另行提交 `ed1d5db`（58 M / 19 A / 6 D），其中 6 筆 `D` 是誤吞他班已 stage 的模組刪除，**已於本清單產出前自 `3a6860a` 完整還原**（見第六節 PITFALL-116）。

---

## 六、本班（11-27）已完成的裝甲與修復

| 項目 | 內容 | 狀態 |
| :--- | :--- | :--- |
| PITFALL-111 裝甲 | `handoff_guard.py`（check/merge/copy/check-git）＋ `execute_pawn_sync.py` ＋ 白名單 | 已入庫 |
| PITFALL-115 憲法門禁 | `--check-constitution` ＋ `config/constitution_guard.json`（10 個必要標記）＋ pre-commit hook | 已入庫 |
| AGENTS.md 裝甲回補 | Rule 252 第四道「交接檔零章節遺失聯集」＋ PITFALL-111 字樣精準補回，保留他班 Rule 254 | PASS |
| handoff 腦裂修復 | G/C 兩端 269 段完全同構，`--check` / `--check-git` 雙 PASS | PASS |
| PITFALL-116 | 共享 index 誤吞他班 stage 刪除 → 模組已還原並立坑 | 已修復 |
| 過河收執 | `WORM-CROSSING-484D937B4182F4FD`（19 Level2 + 112 快照，ZDR 0.00MB） | 已封箱 |

---

## 七、最高統帥 Jack Hu 親裁定音（2026-11-27 09:49 CST 已裁決蓋印）

> 🎖️ **最高統帥定音令**：「① A-1、② B-1、③ C-1，模組保留」  
> 🏛️ **海關總署長小米執行大印**：**【全案裁決正式生效，四項處置全面落盤閉環 (SOVEREIGN RULING SEALED)】**

| 編號 | 事項 | 統帥裁決結果 | 執行狀態與安全護欄 |
| :--: | :--- | :--- | :--- |
| ① | `99_` 冷備份 126 檔 | **【A-1 維持本機不進 GitHub】** | ✅ **絕對生效**：嚴守 Rule 253 生物隱私物理防火牆，5 檔真身生物計量永久留本地 NVMe，Git 暴露 0 洩漏。 |
| ② | 6 個嵌套倉庫 | **【B-1 先列管不動】** | ✅ **立案列管**：清單列管，當前衝刺賽事期間不執行破壞性變更，賽事結案後統一處置。 |
| ③ | Rule 205 技術債 426 支 | **【C-1 只修對外賽事】** | ✅ **精準聚焦**：精準鎖定 `01_賽事專區` 對外交付抽屜，內部工具維持現狀，不浪費頻寬。 |
| 👑 | `mod_ai_music_video_pipeline` | **【模組保留】** | ✅ **雙向互鎖**：永久保留於 Level 2 模組庫作為實裝資產，與 `AGENTS2.md` Rule 254 雙向互鎖，平行班次全面停止拉扯！ |

---

## 附錄：`99_` 全 126 檔逐檔清單

| # | 檔案 | 大小 (B) |
| ---: | :--- | ---: |
| 1 | `.gitignore` | 5,065 |
| 2 | `agent_learning_engine.py` | 4,502 |
| 3 | `AGENTS.md` | 105,736 |
| 4 | `AGENTS1.md` | 58,587 |
| 5 | `AGENTS2.md` | 19,060 |
| 6 | `AGENTS3.md` | 18,698 |
| 7 | `AGENTS4.md` | 187,057 |
| 8 | `AGENTS5.md` | 4,496 |
| 9 | `AGENTS6.md` | 8,416 |
| 10 | `AGENTS7.md` | 117,523 |
| 11 | `AGENTS8.md` | 6,975 |
| 12 | `audit_ledger/AGENTS.md.bak_20261126_021947` | 199,342 |
| 13 | `audit_ledger/AGENTS_pre_armor_restore_20261127_085426.md` | 105,396 |
| 14 | `audit_ledger/handoff_backup_20261126_021804_C.md` | 768,625 |
| 15 | `audit_ledger/handoff_backup_20261126_021804_G.md` | 774,823 |
| 16 | `audit_ledger/handoff_backup_20261126_162157_C.md` | 784,212 |
| 17 | `audit_ledger/handoff_backup_20261126_162157_G.md` | 784,212 |
| 18 | `audit_ledger/handoff_backup_20261127_085524_C.md` | 821,685 |
| 19 | `audit_ledger/handoff_backup_20261127_085524_G.md` | 823,645 |
| 20 | `audit_ledger/handoff_precopy_20261127_084706.md` | 788,701 |
| 21 | `audit_ledger/ssot_backup_20261126_163654_AGENTS.md` | 105,290 |
| 22 | `audit_ledger/ssot_backup_20261126_163654_AGENTS4.md` | 186,734 |
| 23 | `audit_ledger/ssot_backup_20261126_163654_AGENTS7.md` | 116,787 |
| 24 | `audit_ledger/ssot_backup_20261126_163654_cross_river_zdr_audit.py` | 5,206 |
| 25 | `audit_ledger/ssot_backup_20261126_163654_pitfalls.md` | 102,137 |
| 26 | `competitions/phantom_trinity_challenge/assets/cover_image.png` | 8,572 |
| 27 | `competitions/phantom_trinity_challenge/diagrams/01_system_topology.mmd` | 145 |
| 28 | `competitions/phantom_trinity_challenge/diagrams/02_lifecycle_sequence.mmd` | 204 |
| 29 | `competitions/phantom_trinity_challenge/diagrams/03_state_damping.mmd` | 182 |
| 30 | `competitions/phantom_trinity_challenge/diagrams/04_safety_boundaries.mmd` | 78 |
| 31 | `competitions/phantom_trinity_challenge/docs/DEVPOST_SUBMISSION_DRAFT.md` | 209 |
| 32 | `competitions/phantom_trinity_challenge/docs/SPEC_COMPETITION_WHITEPAPER.md` | 165 |
| 33 | `competitions/phantom_trinity_challenge/docs/TABLE_01_DEFENSE_MATRIX.md` | 267 |
| 34 | `competitions/phantom_trinity_challenge/README.md` | 178 |
| 35 | `competitions/phantom_trinity_challenge/src/kernels/core_kernel.py` | 664 |
| 36 | `competitions/phantom_trinity_challenge/src/runner.py` | 449 |
| 37 | `competitions/phantom_trinity_challenge/tests/test_blackbox_chaos.py` | 566 |
| 38 | `competitions/phantom_trinity_challenge/tests/test_dual_track.py` | 527 |
| 39 | `config/pawn_sync_whitelist.json` | 889 |
| 40 | `cross_river_zdr_audit.py` | 6,282 |
| 41 | `deploy_ss_token_router_100pct.py` | 25,186 |
| 42 | `deploy_ssot_crossing_100pct.py` | 26,451 |
| 43 | `execute_all_assigned_tasks.py` | 9,311 |
| 44 | `handoff.md` | 823,645 |
| 45 | `hud_script_receiver.py` | 71,675 |
| 46 | `memory/distilled_skills.json` | 3,149 |
| 47 | `memory/encyclopedia_knowledge_tree.json` | 1,383 |
| 48 | `memory/pitfall_ledger.json` | 7,094 |
| 49 | `memory/sovereign_facial_landmarks.json` | 1,543 |
| 50 | `memory/sovereign_visual_profile.json` | 549 |
| 51 | `memory/sovereign_voiceprint.json` | 493 |
| 52 | `memory/wikipedia_human_anatomy_biometrics.json` | 2,872 |
| 53 | `memory/wikipedia_physics_core_principles.json` | 1,931 |
| 54 | `modules/sovereign_ssot_crossing/assets/audit_receipts/.gitkeep` | 0 |
| 55 | `modules/sovereign_ssot_crossing/assets/cover_image.png` | 8,575 |
| 56 | `modules/sovereign_ssot_crossing/config/task_spec.yaml` | 635 |
| 57 | `modules/sovereign_ssot_crossing/diagrams/01_system_topology.mmd` | 607 |
| 58 | `modules/sovereign_ssot_crossing/diagrams/02_lifecycle_sequence.mmd` | 1,089 |
| 59 | `modules/sovereign_ssot_crossing/diagrams/03_state_damping.mmd` | 698 |
| 60 | `modules/sovereign_ssot_crossing/diagrams/04_safety_boundaries.mmd` | 578 |
| 61 | `modules/sovereign_ssot_crossing/docs/SPEC_43_SOVEREIGN_SSOT_CROSSING.md` | 4,571 |
| 62 | `modules/sovereign_ssot_crossing/docs/TABLE_01_DEFENSE_MATRIX.md` | 1,034 |
| 63 | `modules/sovereign_ssot_crossing/README.md` | 131 |
| 64 | `modules/sovereign_ssot_crossing/src/__init__.py` | 0 |
| 65 | `modules/sovereign_ssot_crossing/src/engine/__init__.py` | 0 |
| 66 | `modules/sovereign_ssot_crossing/src/engine/crossing_mirror_engine.py` | 2,875 |
| 67 | `modules/sovereign_ssot_crossing/src/kernels/__init__.py` | 0 |
| 68 | `modules/sovereign_ssot_crossing/src/kernels/ssot_integrity_kernel.py` | 2,168 |
| 69 | `modules/sovereign_ssot_crossing/src/runner.py` | 3,965 |
| 70 | `modules/sovereign_ssot_crossing/tests/__init__.py` | 0 |
| 71 | `modules/sovereign_ssot_crossing/tests/run_test_task_ss.py` | 2,288 |
| 72 | `modules/sovereign_ssot_crossing/tests/test_closure_ss.py` | 2,747 |
| 73 | `patch_hud_agent_learning.py` | 11,604 |
| 74 | `phantom_mobile_arena.html` | 21,092 |
| 75 | `phantom_mobile_arena_addon.html` | 10,192 |
| 76 | `pitfalls.md` | 104,517 |
| 77 | `scripts/execute_pawn_sync.py` | 8,312 |
| 78 | `scripts/handoff_guard.py` | 15,434 |
| 79 | `snapshots/rec1_audio.wav` | 4,586,232 |
| 80 | `snapshots/rec2_audio.wav` | 5,769,976 |
| 81 | `snapshots/snapshot_1795617683.jpg` | 134 |
| 82 | `snapshots/sovereign_five_senses_annotated.png` | 479,987 |
| 83 | `snapshots/sovereign_jack_face.jpg` | 187,899 |
| 84 | `ssot_local_manager.py` | 5,290 |
| 85 | `templates/web_studio/index.html` | 22,234 |
| 86 | `tests/test_execute_pawn_sync.py` | 4,288 |
| 87 | `tests/test_handoff_guard.py` | 5,565 |
| 88 | `upgrade_hud_full_trinity.py` | 45,835 |
| 89 | `upgrade_hud_github_factory.py` | 36,666 |
| 90 | `upgrade_hud_key_toggle.py` | 17,030 |
| 91 | `upgrade_hud_mobile_remote.py` | 4,731 |
| 92 | `video_studio/hollywood_4k_skin-cyber_20261125_025440.html` | 2,905 |
| 93 | `video_studio/hollywood_4k_skin-esg_20261125_025440.html` | 2,911 |
| 94 | `video_studio/hollywood_4k_skin-luxury_20261125_025440.html` | 2,907 |
| 95 | `video_studio/hollywood_4k_skin-swiss_20261125_025440.html` | 2,907 |
| 96 | `video_studio/latest_4k_preview.html` | 2,911 |
| 97 | `video_studio/phantom_harness_3d_spatial_showcase.html` | 29,878 |
| 98 | `video_studio/phantom_token_cascade_motion_1440p.html` | 29,489 |
| 99 | `video_studio_cache/concat.txt` | 506 |
| 100 | `video_studio_cache/frame_00.png` | 75,312 |
| 101 | `video_studio_cache/frame_01.png` | 76,398 |
| 102 | `video_studio_cache/frame_02.png` | 77,270 |
| 103 | `video_studio_cache/frame_03.png` | 76,588 |
| 104 | `video_studio_cache/frame_04.png` | 77,086 |
| 105 | `video_studio_cache/phantom_showcase_1795545973/assets/cover_image.png` | 85,130 |
| 106 | `video_studio_cache/phantom_showcase_1795545973/assets/demo_video.mp4` | 571,547 |
| 107 | `zero_cost_cascade_router.py` | 6,871 |
| 108 | `zero_cost_token_router/assets/audit_receipts/.gitkeep` | 0 |
| 109 | `zero_cost_token_router/assets/cover_image.png` | 8,570 |
| 110 | `zero_cost_token_router/config/task_spec.yaml` | 224 |
| 111 | `zero_cost_token_router/diagrams/01_system_topology.mmd` | 1,199 |
| 112 | `zero_cost_token_router/diagrams/02_lifecycle_sequence.mmd` | 1,019 |
| 113 | `zero_cost_token_router/diagrams/03_state_damping.mmd` | 887 |
| 114 | `zero_cost_token_router/diagrams/04_safety_boundaries.mmd` | 545 |
| 115 | `zero_cost_token_router/docs/SPEC_44_ZERO_COST_TOKEN_ROUTER.md` | 1,421 |
| 116 | `zero_cost_token_router/docs/TABLE_01_DEFENSE_MATRIX.md` | 1,206 |
| 117 | `zero_cost_token_router/README.md` | 472 |
| 118 | `zero_cost_token_router/src/__init__.py` | 0 |
| 119 | `zero_cost_token_router/src/engine/__init__.py` | 0 |
| 120 | `zero_cost_token_router/src/engine/cascade_dispatcher.py` | 2,458 |
| 121 | `zero_cost_token_router/src/kernels/__init__.py` | 0 |
| 122 | `zero_cost_token_router/src/kernels/token_gate_zdr_kernel.py` | 2,565 |
| 123 | `zero_cost_token_router/src/runner.py` | 4,676 |
| 124 | `zero_cost_token_router/tests/__init__.py` | 0 |
| 125 | `zero_cost_token_router/tests/run_test_task.py` | 3,644 |
| 126 | `zero_cost_token_router/tests/test_dual_track.py` | 2,554 |
