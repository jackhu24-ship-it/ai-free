# 🚀 GitLab Transcend Live App 部署指引 (Port 8080)

### 1. 本地零依賴啟動
```bash
python 06_線上Demo部署_LiveApp/app.py
```
瀏覽器造訪：`http://localhost:8080`，評審即可在網頁介面即時貼入 Python 代碼、模擬顯存設定，並一鍵觸發 ASIL-D 安全審查，獲取 WORM SHA-256 雙簽憑證！

### 2. Docker 容器化部署
```bash
docker build -t phantom-grid-gitlab-transcend -f 06_線上Demo部署_LiveApp/Dockerfile .
docker run -d -p 8080:8080 --name gitlab-sentinel phantom-grid-gitlab-transcend
```
