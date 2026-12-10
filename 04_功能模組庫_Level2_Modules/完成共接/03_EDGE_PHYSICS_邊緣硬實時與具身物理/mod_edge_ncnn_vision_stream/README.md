# PG-MOD-89-EDGE-NCNN-VISION (`mod_edge_ncnn_vision_stream v1.0-SS`)

ARM / Raspberry Pi 5 邊緣端 **NCNN FP16 高速視覺推論 ✕ 雙流無鎖環形緩衝區 ✕ 1.35x 動態阻尼雲台控制** 主權模組。

- **技術來源參考**：YOLO on Raspberry Pi LESSON 2: Blinding Fast Object Detection on Raspberry Pi 5 (`https://youtube.com/watch?v=XwNmTI3RmOw`)

## 核心能力
- **320×320 / FP16 邊緣降維預處理**：熱預警 (`>= 75°C`) 或低幀率 (`< 15 FPS`) 自動降採樣至 `160×160`。
- **信心度遲滯濾波 ＋ 類別跳變鎖定**：雙門檻 (`acquire 0.55` / `hold 0.35`) 與多幀確認防抖，杜絕小目標遮擋誤判（如滑鼠瞬間誤判成湯匙）。
- **固定容量雙流環形緩衝區**：Stream A（視覺推論）與 Stream B（Arduino UART 雲台控制）解耦，滿載自動覆寫最舊槽位，零動態記憶體擴容。
- **五態阻尼狀態機 ＋ `1.35x` 剛性阻尼**：支援 `HIGH_SPEED_TRACKING`、`DAMPED_COASTING`、`TARGET_LOST_HOLD`、`DEGRADED_SAFE_MODE`、`ZDR_TEARDOWN`。
- **全套憲法安全閘道**：`50.0 GB` VRAM 硬熔斷、`82°C` 熱熔斷、Pre-ZDR Zero-PII 經驗蒸餾、3-Pass DoD ZDR (`0xAA -> 0x55 -> 0x00`, `0.00 MB`)、WORM SHA-256 存證與 8% 統帥 HITL 橋接。

## 快速驗收
```bash
python tests/test_closure.py
python tests/run_test_task.py
```
