# 🌐 線上 Live Demo 訪問與部署指南 (Deployment & Live Demo Guide)

> **專為 2026 PayPal AI Hackathon 評審與官方驗收團隊設計**  
> 本 Live Demo 具備零外部依賴、純 Python 標準庫一鍵啟動特性，整合 PayPal REST API v2 與 Agent DvP 原子清結算即時狀態機。

---

## 🚀 一鍵本地 Web 互動體驗 (Instant Local Web Demo)

在專案目錄下直接運行純 Python 輕量伺服器：

```bash
# 進入 LiveApp 目錄並啟動
cd 01_賽事專區/202611_PayPal_AI_Hackathon/06_線上Demo部署_LiveApp
python app.py
```

- **瀏覽器訪問端點**：`http://localhost:8080`
- **操作亮點**：
  1. 點擊 `🚀 1-Click Agent Procurement (DvP)`：模擬自主 Agent 透過 PayPal REST API v2 創建訂單、捕獲結算、DvP 貨銀對付全流程。
  2. 點擊 `🛡️ Simulate Replay Attack`：即時檢驗 Nonce 重放防禦攔截，觸發 ASIL-D 零腦裂狀態機回滾。
  3. 點擊 `🧹 Trigger ZDR RAM Scrub (0.00MB)`：手動觸發 2-Pass 記憶體覆寫 (0xAA -> 0x00)，驗證 0.000000 MB 殘留。

---

## ⚡ 二、命令列 CLI 終端實時串流 (CLI Production Runner)

如需在終端環境直接查看 ANSI 24-bit 華爾街黑夜模式之運算與即時遙測：

```bash
# 運行生產主程式
cd 01_賽事專區/202611_PayPal_AI_Hackathon/02_核心代碼庫_SourceCode
python main.py
```

---

## 🧪 三、官方門禁單元閉環驗證 (Test Closure Verification)

若評審需驗證代碼是否 100% 通過閉環驗收：

```bash
cd 01_賽事專區/202611_PayPal_AI_Hackathon/02_核心代碼庫_SourceCode
python test_paypal_closure.py
```
- **預期輸出**：`🎉 [GATE-BEFORE-SHIP] 所有 5 項核心斷言 100% 通過！(0.00MB ZDR 殘留)`，退出碼為 `0`。

---

## 🐳 四、一鍵 Docker 容器化部署 (Optional Container Deployment)

如需在雲端 Linux 伺服器或容器化環境部署：

```bash
# 構建鏡像
docker build -t phantom-grid-paypal-live:latest .

# 運行容器並映射 8080 端口
docker run -d -p 8080:8080 --name paypal-live-demo phantom-grid-paypal-live:latest
```
