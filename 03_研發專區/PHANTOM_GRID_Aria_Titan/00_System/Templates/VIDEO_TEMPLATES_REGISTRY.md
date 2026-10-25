# 🎬 PHANToM GRID :: 全軍影音母帶模板註冊總表 (VIDEO_TEMPLATES_REGISTRY.md)

> **最高立憲原則**：奉最高統帥 Jack Hu 聖諭，**全軍展示影片模板將隨實戰持續無限演進與動態擴充（$1 \dots N$）**。  
> **主責管轄**：第三辦公室（小馬指揮官 ✕ 先鋒官小開・鋒線裝配與模板管理處）  
> **品質門禁**：指揮所海關總署（指揮官小米・唯一鋼印審核）  
> **模板存儲目錄**：`03_研發專區/PHANTOM_GRID_Aria_Titan/00_System/Templates/`

---

## 🏛️ 一、全軍官方定板母帶模板大總表 (Official Master Video Templates Ledger)

| 模板編號 (Template ID) | 模板名稱與核心風格 | 實體生成器腳本 (Generator Script) | 最適適用賽道與專案特徵 | 關鍵幾何與定板字級規格 | 當前版本與狀態 |
| :--- | :--- | :--- | :--- | :--- | :---: |
| **`TEMPLATE-01`** | **極客終端日誌旗艦模板**<br>*(Cyber Terminal Hacker)* | `template_01_terminal_logs.py` | • Rust 微內核 / Triton 高性能算子<br>• CLI Sovereign 控制台<br>• 純後端 DAG 協同與編譯管線<br>• 演算法純性能競速（Kaggle/Colosseum） | • 終端標題 `30pt` 科技青<br>• 日誌串流 `25pt`（Consolas 步進 70px）<br>• 右側四卡 `36pt` 垂直四等分<br>• 底部中間 `42pt` 純白單行逐字稿 | **v3.0**<br>`[✅ ACTIVE]` |
| **`TEMPLATE-02`** | **雙欄動態遙測示波旗艦模板**<br>*(Spatial Telemetry & 60Hz Oscilloscope)* | `template_02_dynamic_telemetry_hud.py` | • WebXR / VR / AR 空間運算<br>• 具身物理與機器人（Robotics）<br>• 萬能操控之手外部軟體連動<br>• 產品級交互（Productivity / Agentic UX） | • 雙欄 55% : 45% 剛性互鎖<br>• 左欄焦點卡標題 `32px`、內文 `26px`<br>• 戰情 HUD 鐡灰標籤 **`26px`**、數值 **`32px`**<br>• **60Hz 示波儀實時波形滾動**<br>• 提詞框 `38px`、避雷銘牌 `35px`<br>• **零閃光 (-ss 0.350)** | **v4.0**<br>`[✅ ACTIVE]` |
| **`TEMPLATE-03`** | **華爾街暗黑雙卡與眉頭導引旗艦模板**<br>*(Dark Titan TUI & Eyebrow HUD with Speech Breathing Pulse)* | `template_03_dark_titan_tui.py` | • AWS Kiro IDE / 暗黑黑客松 (Kiroween)<br>• Spec-Driven 硬規則規格驅動架構<br>• 雙卡對比論證 (危機 vs 防禦 / 舊體系 vs 新規格)<br>• 華爾街級 TUI 控制台與多卡併發遙測 | • 上部：左徽章 `27pt` 粗體紫框、**眉頭導引藍字 `16pt` 粗體**、**主標題 `48pt` 滿血白字**<br>• 中部：雙卡覆蓋率 85%、**條目標題 `35pt` 粗體（加 8）**、**條目說明 `25pt` 常規體（加 5）**、步進 `122px`、**當前播報條目 60Hz 正弦波「呼吸跳動」動態高亮 (Breathing Pulse Highlight)**<br>• 下部：**銘牌背景 100% 動態填滿** (`tag_w + 36px`)、純白字幕 `36pt` 粗體、底部 $\ge 105\text{px}$ 避雷帶 | **v1.0**<br>`[✅ ACTIVE]` |
| *(動態預留)*<br>**`TEMPLATE-04`** | **3D 數位孿生與空間高斯流形模板**<br>*(3DGS / Spatial NeRF Manifold)* | *(動態擴充中)* | • 3D 空間重建 (3DGS)<br>• 點雲地圖導航與環境掃描<br>• 空間視訊投影展示 | • 滿版 3D Viewport 70% + 懸浮 Glassmorphism 儀表 30% | *(研發排程中)* |
| *(動態預留)*<br>**`TEMPLATE-05`** | **具身物理雙臂力控閉環模板**<br>*(FM-VLA Tactile Force Control)* | *(動態擴充中)* | • 6-DOF 扭矩即時閉環<br>• 觸覺滑移預測與夾爪物理反饋<br>• 邊緣端 32Hz 即時伺服 | • 左側力反饋 3D 向量箭頭 + 右側雙臂關節角實時熱力圖 | *(研發排程中)* |

---

## 🧭 二、無限擴充架構之自動路由狀態機 (Dynamic Routing Engine)

當未來模板擴充至 $N$ 套時，任何賽事或專案之 `match_manifest.yaml` 可透過以下三種方式指定模板：

### 1. 方式 A：顯式指定 (Explicit Designation)
直接指定模板 ID，精準鎖定特定版面：
```yaml
video_pipeline:
  template: "TEMPLATE-02" # 直接調用模板二
  resolution: "2560x1440"
  fps: 60
  zero_flash: true
```

### 2. 方式 B：自適應特徵探針 (Auto-Probing by Archetype)
設定 `template: "auto"`，流水線自動根據專案依賴庫與關鍵字特徵動態分流：
- 偵測到 `Three.js` / `WebXR` / `Blender` / `Omni-Hand` / `GUI` ➔ **自動命中 `TEMPLATE-02`**。
- 偵測到 `Rust` / `CUDA` / `Triton` / `Kernel` / `CLI` ➔ **自動命中 `TEMPLATE-01`**。
- 偵測到 `3DGS` / `Point Cloud` / `NeRF` ➔ **自動命中 `TEMPLATE-03`**。
- 偵測到 `MuJoCo` / `Tactile` / `Torque` / `FM-VLA` ➔ **自動命中 `TEMPLATE-04`**。

---

## 🛠️ 三、新模板上架立憲 SOP (New Template Onboarding Standard)

未來任何將士研發出新視覺樣式時，必須嚴格履行「四步立憲門禁」方可登記列管：

```
1. 鋒線實戰研發 (三辦) ➔ 2. 單元閉環測試 (全屏 1440P + 零閃光 + 防破框)
                         ⬇
3. 指揮官海關雙簽 (小米) ➔ 4. 最高統帥 Jack Hu 終審定板 ➔ 登錄本註冊總表！
```

1. **實體腳本封裝**：新模板必須在 `00_System/Templates/` 開闢獨立 `template_XX_name.py` 封裝，遵循標準輸入/輸出介面。
2. **硬性門禁驗收**：
   - 視口與畫布雙重鎖死 `2560x1440`，杜絕 1/4 視口縮放。
   - 注入 `-ss 0.350` 零白光閃爍天規（Zero-Flash Invariant）。
   - 底部保留 $\ge 105\text{px}$ 播放器避雷安全帶。
3. **統帥親裁定板**：經統帥 Jack Hu 審核通過並批示「好」或「准」，始得正式賦予 `TEMPLATE-XX` 法定代號並登錄。
