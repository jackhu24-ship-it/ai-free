# 🛰️ 6G 跨國遙測網絡 SRE 部署與維運實戰手冊 (Runbook)

**系統版本**：`v1.0.7-Enterprise`  
**適用架構**：Kubernetes v1.28+ / Helm v3.14+ / 0.35THz 次太赫茲光無線  
**標準合規**：ISO 26262 ASIL-D / 99.999% SLA / Zero-Desktop 治理  

---

## 📋 一、架構拓撲與端口規範
| 服務名稱 | 鏡像版本 | 預設通訊埠 | CPU 請求/限制 | 記憶體 請求/限制 |
| :--- | :--- | :---: | :---: | :---: |
| `telemetry-6g-core` | `telemetry-6g:1.0.7` | `9200/TCP` (HTTP) | `250m` / `1000m` | `256Mi` / `1024Mi` |

---

## 🚀 二、Helm 部署與 Canary 發布指令
```bash
# 1. 語法檢查與模板渲染
helm template telemetry-6g ./charts/telemetry-6g --dry-run

# 2. 發布至生產環境命名空間
helm upgrade --install telemetry-6g ./charts/telemetry-6g -n production --create-namespace

# 3. 滾動更新狀態觀察
kubectl rollout status deployment/telemetry-6g-core -n production --timeout=60s
```

---

## 🔍 三、監控指標與告警閾值 (Prometheus / Grafana)
1. **丟包率告警**：`telemetry_packet_loss_ratio > 0.0001` (持續 30 秒觸發 P1 告警)。
2. **都卜勒抖動殘差告警**：`telemetry_jitter_residual_ns > 1.50` (觸發光學對準微調)。
3. **健康檢查端點**：`GET /healthz` (預期回傳 `HTTP 200 READY`)。

---

## 🛠️ 四、故障自癒與排查流程 (Troubleshooting)
- **情境 A：衛星星際都卜勒頻移鎖定超時**
  - 執行 `IntercontinentalRoutingMesh.compensate_doppler_jitter()` 強制重置補償基線。
- **情境 B：次太赫茲 NLOS 散射衰減激增 (>280 dB)**
  - 觸發多跳備援中繼路由：台北 ➔ 東京 ➔ 新加坡。
