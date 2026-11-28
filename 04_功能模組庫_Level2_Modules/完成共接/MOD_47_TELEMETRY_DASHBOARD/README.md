# PG-MOD-47-TELEMETRY-DASHBOARD
> **PHANToM Grid :: Zero-Touch 輕量化系統遙測與 50GB VRAM 監控看板模組**  
> **標準規格**：`STD-SPEC-TELEMETRY-VRAM-01` | ASIL-D | 50GB 熔斷 | 2-Pass ZDR (0.00MB)

---

## 🎯 模組定位與設計初衷
本模組為 PHANToM Grid 核心提供完全零人工介入（Zero-Touch）之輕量化系統遙測與 VRAM 即時監控。
- **四階段執行生命週期**：`Ingress ➔ Staging ➔ Compute ➔ Governance`
- **鏡像沙盒隔離工法**：符合 `LAW-ENG-09` 規範，硬體探針直通 NVML C ABI，主記憶體執行，GPU VRAM 額外佔用嚴格為 **0.00 MB**。
- **50GB VRAM 熔斷保護**：48GB 預警，50GB（51200MB）硬熔斷 E-STOP，自動發送 SIGKILL 並觸發 2-Pass ZDR 清零。
- **超輕量推流與視覺看板**：固定 1,200 幀無鎖環形緩衝區（< 256KB），SSE 64-byte 數據推流，Canvas 60 FPS 流暢渲染，CPU/GPU 額外開銷 < 0.5%。

---

## 🚀 終端啟動與控制台
```bash
# 1. 互動式數字選單控制台
telemetry.bat

# 2. 自動化管線 JSON 輸出
python 04_功能模組庫_Level2_Modules/MOD_47_TELEMETRY_DASHBOARD/cli.py --json

# 3. 獨立守護進程啟動
python 04_功能模組庫_Level2_Modules/MOD_47_TELEMETRY_DASHBOARD/cli.py --daemon
```

---

## 🌐 Web 看板與端點
- 視覺化 Canvas 看板：`http://127.0.0.1:9090/dashboard`
- 即時 SSE 串流：`http://127.0.0.1:9090/telemetry/stream`
- 歷史快照 JSON：`http://127.0.0.1:9090/telemetry/snapshot`
- 當前狀態 JSON：`http://127.0.0.1:9090/telemetry/status`
