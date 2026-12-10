# Alexa SRE Hub - Live App Demo

## 1. 系統架構與服務簡述
本模組為 Alexa SRE Hub 的即時線上監控與交互展示端點，提供 SRE 狀態感知與 API 接口。

- Runtime: Python 3.12 (Containerized)
- Port: 8080
- 服務進入點: web/server.py

## 2. 端點規範 (Endpoints)
- GET / : 監控儀表板前端頁面 (index.html)
- GET /health : 容器與服務存活檢查 (Health Check, 回傳 200 OK)

## 3. 本地與容器化測試
docker build -t alexa-sre-hub-liveapp .
docker run -d -p 8080:8080 alexa-sre-hub-liveapp

## 4. 安全性與環境隔離
- 遵循 Zero Data Retention (ZDR) 與金鑰隔離規範，程式庫中不保留任何實體金鑰。
- 所有 API 認證資訊均透過環境變數注入。
