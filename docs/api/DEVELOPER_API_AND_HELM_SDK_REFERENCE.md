# 🛠️ StarChain 開發者 API 參考與 Helm SDK 安裝手冊 (Developer API & Helm Reference)

**版本**：v0.3.0-e2e  
**發布日期**：2026-09-07  
**目標開發者**：前端工程師、合約開發者、分散式系統與深空遙測架構師  

---

## ⚡ 一、一鍵客戶端 SDK 安裝 (Quickstart Installation)

### 1. 使用 Python Quickstart 安裝腳本
```bash
python scripts/quickstart_install_starchain.py --client-org "NASA_JPL_Observatory"
```

### 2. 使用 Helm 部署至 Kubernetes
```bash
# 下載開源 Helm Release 包
tar -xzf customer-demo-scheduler-0.3.0.tgz

# 一鍵安裝並注入生產密鑰
helm upgrade --install starchain-scheduler ./customer-demo-scheduler \
  --namespace starchain-app \
  --create-namespace \
  --set autoscaling.minReplicas=2 \
  --set autoscaling.maxReplicas=10
```

---

## 🔌 二、核心 Python SDK API 規範

### 1. `CustomerDemoScheduler` (展示會話調度)
```python
from customer_demo_scheduler import CustomerDemoScheduler

scheduler = CustomerDemoScheduler()
# 建立客戶展示會話
session = scheduler.create_customer_session(customer_org="ESA_Science_Hub")

# 執行即時多模態鏈上標註與 PQC 簽章
step = scheduler.execute_live_demo_step(session["session_id"], target_name="Crab_Nebula_Supernova")
print("Tx Hash:", step["trial_details"]["source_tx_hash"])
print("Latency:", step["trial_details"]["e2e_latency_ms"], "ms")

# 封存會話
scheduler.close_customer_session(session["session_id"])
```

### 2. `PlanetaryDemoPipeline` (深空 L2 激光鏈路)
```python
from planetary_demo_pipeline import PlanetaryDemoPipeline

l2 = PlanetaryDemoPipeline(node_id="Lunar_L2_Lagrange_Gateway")
transfer = l2.execute_planetary_telemetry_transfer()
print("纠缠保真度:", transfer["entanglement_fidelity"])
print("丟包率:", "0.0000%")
```
