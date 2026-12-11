---
name: mod-lowvram-anime-pipeline
description: PHANToM Grid PG-MOD-104-LOWVRAM-ANIME-PIPELINE (mod_lowvram_anime_pipeline) — 零成本離線低配 AI 動畫短片三步管線（ComfyUI 分鏡鎖定 ➔ Wan2.1-Lite/FramePack 圖生動畫 ➔ Kokoro TTS + MoneyPrinterTurbo 自動配音字幕）。觸發語：PG-MOD-104、低配AI動畫短片、ComfyUI Wan2.1、零成本動畫管線。
---

# PG-MOD-104-LOWVRAM-ANIME-PIPELINE (`mod_lowvram_anime_pipeline`)

## 1. 模組定位與硬性不變量
- **位置**：`04_功能模組庫_Level2_Modules/完成共接/mod_lowvram_anime_pipeline/`
- **三步串聯**：
  1. `ComfyUI` 分鏡畫風與 Seed 鎖定（`run_comfyui_storyboard_lock`）
  2. `Wan2.1-Lite` / `FramePack` 圖生動畫（`run_wan21_framepack_video`，支援 6–8 GB VRAM Windows、8–16 GB Mac 與 CPU/Iris Xe 降級）
  3. `Kokoro`（備援 `Piper`）離線配音 `-14 LUFS` + `MoneyPrinterTurbo` Title-Safe 字幕合成（`run_kokoro_moneyprinter_assembly`）
- **黃金不變量**：`$0.00 USD` 零付費雲端、`<= 1.85 us` 微內核入口、`50.0 GB` VRAM 硬熔斷、`1.35x` 負載阻尼降檔、可選 `0% CJK` 出海門禁、`3-Pass ZDR (0.00 MB)`。

## 2. 驗證與執行指令
```bash
python "04_功能模組庫_Level2_Modules/完成共接/mod_lowvram_anime_pipeline/tests/test_closure.py"
python "04_功能模組庫_Level2_Modules/完成共接/mod_lowvram_anime_pipeline/src/engine/pipeline_runner.py" --dry-run --profile win_6gb_vram
```
