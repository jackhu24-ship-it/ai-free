# ☁️ StarChain 企業級雲端合作夥伴實戰手冊 (Cloud Playbook v1.2)

**發布版本**：v1.2.0-Enterprise  
**適用架構**：AWS EKS ✕ Google Cloud GKE ✕ Azure AKS  
**編訂小組**：StarChain 雲端生態與架構顧問團隊（🛠️ 小開 / 👑 小幫手）  

---

## 🚀 一、三大公有雲一鍵整合指南 (1-Click Integration)

### 1. AWS EKS + EC2 Spot Fleet
```bash
helm upgrade --install starchain-aws ./charts/customer-demo-scheduler \
  --set cloudProvider=aws \
  --set spotFleet.enabled=true \
  --set spotFleet.autoDrainSeconds=30
```

### 2. Google Cloud GKE + Multi-Cluster Anycast
```bash
helm upgrade --install starchain-gcp ./charts/customer-demo-scheduler \
  --set cloudProvider=gcp \
  --set multiClusterIngress.enabled=true
```

### 3. Microsoft Azure AKS + Confidential Computing
```bash
helm upgrade --install starchain-azure ./charts/customer-demo-scheduler \
  --set cloudProvider=azure \
  --set confidentialEnclave.enabled=true
```
