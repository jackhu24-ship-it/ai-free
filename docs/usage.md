# 📖 StarChain Production Usage & Deployment Guide (Milestone 166)

**版本**：v0.3.0-e2e  
**生效日期**：2026-09-01 14:00 UTC+8 (Prod-Go-Live)  
**發布狀態**：🟢 Production Live & Verified

---

## ☸️ 一、Helm Chart 部署指南 (Kubernetes Staging ➔ Production)

### 1. 添加企業 Helm 倉庫
```bash
helm repo add company https://charts.company.com
helm repo update
```

### 2. 生產環境 Canary 滾動部署
```bash
helm upgrade --install customer-demo-scheduler ./charts/customer-demo-scheduler \
  --namespace production \
  --create-namespace \
  --set image.tag="v0.3.0-e2e" \
  --set autoscaling.minReplicas=2 \
  --set autoscaling.maxReplicas=10 \
  --wait --timeout 180s
```

### 3. 查看服務與 Ingress 路由
```bash
kubectl get pods -n production -l app=customer-demo-scheduler
kubectl get ingress -n production
# 存取端點: https://dash.devportal.starchain.io
```

---

## 🚀 二、Customer Demo Scheduler 使用方式 (Python SDK)

```python
from customer_demo_scheduler import CustomerDemoScheduler

scheduler = CustomerDemoScheduler()

# 1. 建立客戶展示會話
sess = scheduler.create_customer_session("NASA_ESA_Global_Consortium")
print("Session ID:", sess["session_id"])

# 2. 執行即時多模態鏈上跑通
result = scheduler.execute_live_demo_step(sess["session_id"], target_name="M87_Supermassive_Black_Hole")
print("Status:", result["execution_status"], "Tx:", result["trial_details"]["source_tx_hash"])

# 3. 關閉並封存會話
scheduler.close_customer_session(sess["session_id"])
```

---

## 🤖 三、Survey Automation Bot 與 Slack 告警使用方式

```python
from survey_automation_bot import SurveyAutomationBot

bot = SurveyAutomationBot()

# 1. 推送展示完成與問卷連結至 Slack
bot.dispatch_slack_notification("DEMO-LIVE-01", "NASA_ESA_Alliance")

# 2. 記錄問卷反饋至數據庫
bot.record_survey_response("DEMO-LIVE-01", "NASA_ESA_Alliance", nps_score=10, feedback="PQC latency is impressive!")

# 3. 即時監控 KPI 與延遲（若超標自動觸發 Slack 告警至 Ops 小馬）
alarm = bot.evaluate_live_kpi_and_trigger_alerts(kpi_score=0.999, latency_ms=115.0)
```

---

## 🌌 四、深空行星 L2 鏈路與感測器管線

```python
from planetary_demo_pipeline import PlanetaryDemoPipeline

pipeline = PlanetaryDemoPipeline(node_id="Lunar_L2_Lagrange_Gateway")
telemetry = pipeline.execute_planetary_telemetry_transfer()
print("L2 Status:", telemetry["status"], "Entanglement Fidelity:", telemetry["entanglement_fidelity"])
```
