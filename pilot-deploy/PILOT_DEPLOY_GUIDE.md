# 🚀 Five-Agent AI OS：客戶試點 (Pilot Trial) 一鍵部署指南 (v1.0.2)

## 📋 快速啟動指引
```bash
# 1. 解壓試點安裝包
tar -xzvf pilot-deploy-bundle-v1.0.2.tar.gz

# 2. 一鍵啟動試點網關與 L2 量子中繼
docker-compose -f pilot-deploy/docker-compose.pilot.yml up -d

# 3. 執行健康驗證
curl http://localhost:9200/health
```
