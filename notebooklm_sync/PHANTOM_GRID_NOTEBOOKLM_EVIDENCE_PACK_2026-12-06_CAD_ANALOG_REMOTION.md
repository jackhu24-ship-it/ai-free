# [100% REAL-RUN SEALED] 三模組真跑封箱存證包 :: UNIFIED CAD OMNI / ANALOG FEEDBACK STABILIZER V2-SS / REMOTION HEADLESS RENDER
> **簽章時間**：2026-12-06 CST ｜ **WORM 簽章**：`WORM-CAD-ANALOG-REMOTION-20261206-REAL`
> **目標筆記本**：《100%學習模組部件》 ｜ **Paid Cloud 熔斷**：`TRIPPED`（`$0.00`）｜ **ZDR 殘留**：`0.00 MB`
> **git 存證**：`630b509`（主封箱）→ `3e90265`（法定資產強制入庫）→ `61cf48b`（過河簽章 + PITFALL-156）

---

## 零、本存證包的唯一原則（請永久記住）

本包**只寫實測過的數字**。凡本機不具備之能力（GPU、SolidWorks、Maya 原生 glTF、音軌 LUFS 量測），一律標記 `UNAVAILABLE` / `UNMEASURED`，**不寫假水位、不寫假 pass 數、不以文字逐字稿冒充成片**（Rule 186 / Rule 179）。

---

## 一、模組三件套定位與實體路徑（本機 ✕ G 槽母庫 100% 同步）

| 模組 | 領域 | 母庫正本 | 全域技能 |
|---|---|---|---|
| `MOD_UNIFIED_CAD_OMNI_ENGINE` | `CAD_DIGITAL_TWIN` | `04_功能模組庫_Level2_Modules\完成共接\MOD_UNIFIED_CAD_OMNI_ENGINE\` | `mod-unified-cad-omni-engine` |
| `MOD_ANALOG_FEEDBACK_STABILIZER_V2_SS` | `EDGE_PHYSICS` | `...\完成共接\MOD_ANALOG_FEEDBACK_STABILIZER_V2_SS\` | `mod-analog-feedback-stabilizer` |
| `MOD_REMOTION_HEADLESS_RENDER` | `HUD_PITCH_PROVOST` | `...\完成共接\MOD_REMOTION_HEADLESS_RENDER\` | `mod-remotion-headless-render` |

- **沙盒**：`C:\Users\user\mirror_sandbox\<MOD>\`（LAW-ENG-09 鏡像隔離）
- **檔案數**：CAD 22、類比 19、Remotion 23，磁碟 vs `git ls-tree -r HEAD` **逐檔集合比對 PASS（零缺零贅）**

---

## 二、零背誦白話觸發口令（已寫入 `config/intent_alias_router.yaml`，`intent_routes` 46 條 / `routes` 192 筆）

- CAD：「整合CAD」「三軌CAD」「DXF加GLB」「零件轉檔三軌」「CAD實話狀態」
- 類比：「類比回授」「回授穩定」「相位裕度」「米勒電容」「靜態工作點」
- 動畫：「無頭渲染」「參數化影片」「JSON轉影片」「逐格截圖」「ffprobe驗幀」「安全區像素檢查」

---

## 三、真跑實測數字（全部來自本機實體執行，退出碼 0）

### 1. 三軌 CAD 總裝引擎
| 軌道 | 結果 | 實測 |
|---|---|---|
| Track A `ezdxf` | **REAL** | DXF `43,548 bytes`／6 entities |
| Track B SolidWorks BREP | **UNAVAILABLE** | 本機無 SolidWorks（探針 `PARTIAL`，不謊報 REAL） |
| Track C glTF | **REAL** | GLB `224,496 bytes`／自寫 `NativeSuperellipsoidGLTF` |
| BOM | 已產 CSV | 逐件料號成本 |
| ZDR | `0.0 MB / 2 passes / verified=True` | |
| VRAM | `measured=false / used_gb=null` | 本機無 GPU，拒造假 |

### 2. 兩極點類比回授穩定器 V2-SS
| 指標 | 實測 |
|---|---|
| 閉迴路增益 `A_cl` | `9.99` |
| 相位裕度 `PM` | `65.59°` |
| 米勒倍率 | `×10001`（`100,010 pF > 250 pF` 觸發 1.35x 阻尼） |
| 靜態工作點 | `2.5 V`／clipping 檢查 40 點 |
| 模式 | `SIL_MOCK`（誠實標記，非硬體量測） |
| ZDR | `0.0 MB / 3 passes / verified=True` |

### 3. 確定性無頭渲染（真 MP4，非文字稿）
| 項目 | 實測 |
|---|---|
| 成片 | `assets/evidence/sample_render_60f_1080x1920_h264.mp4` |
| 大小 | `227,749 bytes`（SHA-256 `CBB5F4C7EA1E`） |
| 規格 | `h264 / 1080x1920 / yuv420p / 30 fps / 2.000 s` |
| 幀數 | `ffprobe nb_read_frames = 60` |
| 渲染鏈 | Chrome `--headless=new --screenshot` 逐格 PNG（PNG IHDR 逐檔驗證）→ ffmpeg libx264 → ffprobe 回讀 |
| ZDR | `0.0 MB / 3 passes / verified=True` |
| -14 LUFS | `UNMEASURED`（無音軌樣本，未量測不簽核） |

---

## 四、雙關壓測（Gate 1 白盒 ＋ Gate 2 黑盒混沌）

**原位複驗**：直接跑 `完成共接\<MOD>\04_tests_and_verification\run_test_task.py`（不是沙盒複本）

| 模組 | 斷言數 | 結果 | 黑盒混沌 |
|---|---|---|---|
| CAD | 47 | `PASS` | 含 `chaos_numeric_guard`，VRAM 後端 `UNAVAILABLE` 誠實回報 |
| 類比 | 45 | `PASS` | 含 `chaos_sensor_conditioner`、負死區/位元不足全數攔截 |
| Remotion | 47 | `PASS` | **12/12 對抗陷阱全攔**；TMR 三方分歧正確拋 `TMRConsensusFaultError` |

退出碼：三者皆 `EXIT=0`。

---

## 五、我拒絕照單全收的原始腳本（誠實存證，避免日後再被餵假貨）

統帥先前貼來的 `seal_remotion_headless_render_100pct.py` / `upgrade_remotion_headless_v3_ss.py` **未執行**，原因經實碼核對：

1. `_phase3_compute` 只把 `"scene:idx:progress"` 字串塞入 `bytearray`，**從未啟動 Chrome、也從未呼叫 ffmpeg**——不可能產出 MP4。
2. ZDR 只沖銷 4,096 bytes 緩衝，卻宣稱 `0.00 MB` 全清零。
3. `shutil.rmtree(MOTHER_MOD_DIR)` 直接刪母庫，違反 Rule 252（工作樹嚴禁反向覆蓋母庫）。
4. `write_ascii()` 遇中文路徑會 `UnicodeEncodeError`。
5. `from future import` / `def init` 缺雙底線 → `SyntaxError`，根本無法啟動。

**替代方案**：以本機實測工具鏈重寫真渲染器，上述真 MP4 即為其產物。

---

## 六、本次新增坑位裝甲 `PITFALL-156`（第 77 坑）

- **症狀**：`.gitignore:68 *.png`、`73 *.mp4` 讓整包 `git add 模組抽屜` 靜默吞掉 3 張封面與 1 支 MP4 證據；commit 仍回報 `64 files changed`，看似完整。
- **根因**：「檔案在磁碟」≠「檔案在版本庫」，`git status` 對 ignored 檔完全不顯示。
- **防禦**：封箱後強制「磁碟 vs `git ls-tree -r HEAD` 集合比對」＋Rule 179 法定資產一律 `git add -f` 明式入庫。

---

## 七、四大 SSOT 總帳（單檔 SHA-256，供日後防篡改核對）

| 總帳 | 大小 | SHA-256（前 12 碼） |
|---|---|---|
| `config/comprehensive_module_matrix.yaml` | `66,825 B` | `B325C3C91FC0` |
| `config/intent_alias_router.yaml` | `81,984 B` | `7823C9327EA7` |
| `GLOBAL_ELEMENTS_REGISTRY.md` | `48,159 B` | `EBD1C0B8F662` |
| `handoff.md`（533 段，BOM + CRLF） | `1,187,318 B` | `1EE76682ACDA` |

封面與證據 SHA-256：CAD `488522FB65C2`、類比 `D1EA278C692B`、Remotion `DD4BCF3854E6`、MP4 `CBB5F4C7EA1E`。

---

## 八、Rule 170 升格裁決

三模組皆升格為 **全域技能**（已落 `C:\Users\user\.config\opencode\skills\` 與專案 `.agents\skills\`）。
**不新增全域設定**——理由：三者為具體工具鏈；「不得以文字稿冒充影片、不得偽造 VRAM／ZDR」已由既有 Rule 186 / Rule 179 覆蓋，避免大腦膨脹（無大腦終極法）。

---

## 九、尚待補齊的誠實缺口（不遮掩）

1. **Track B SolidWorks**：本機無安裝 → `UNAVAILABLE`，需在實體工站補跑。
2. **Maya 原生 glTF**：headless 載不起來 → `UNAVAILABLE_IN_HEADLESS`，改走自寫 writer（已驗證可用）。
3. **-14 LUFS**：需有真人語音音軌後才能量測；現階段 `UNMEASURED`。
4. **VRAM 水位**：無 GPU（無 nvidia-smi / pynvml）→ 一律 `measured:false`。
