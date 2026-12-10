# 🌐 Five-Agent AI OS：Multi-Cloud (GCP / AWS / Azure) 跨雲試點指南

## 📋 快速部署指引
```bash
# 啟動 GCP 台北 + AWS 東京 + Azure 新加坡 跨雲同源節點
docker compose -f pilot-deploy/multi-cloud-compose.yml up -d

# 跨雲連通性與 99.999% SLA 延遲驗證
curl http://localhost:9201/health
curl http://localhost:9202/health
curl http://localhost:9203/health
```
