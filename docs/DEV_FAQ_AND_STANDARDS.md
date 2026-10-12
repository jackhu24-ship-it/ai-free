# 📚 Five-Agent AI OS 開發者規範手冊與常見 FAQ (v1.0.2)

## 🏛️ 一、工程規範核心四準則
1. **十進位優先 (Decimal-First)**：所有涉及晶振、波特率、暫存器與金融計算，嚴禁浮點精度截斷。
2. **零桌面污染 (Zero-Desktop)**：嚴禁在 Windows/OneDrive 桌面產生任何檔案，所有成果歸入 `G:\我的雲端硬碟\AI產出成品總庫\`。
3. **三端同源同步**：任何修改必須即刻同步 Master ✕ Workspace ✕ Runtime。
4. **PQC 量子安全防禦**：所有跨網/深空遙測必須經 NIST Kyber-1024 / Dilithium-5 封裝與簽名。

---

## ❓ 二、開發者常見問題 FAQ
- **Q1: 如何執行全量 54 項單元測試？**  
  `python -m unittest discover -s TEST -v`
- **Q2: 如何啟動本地可觀測性監控棧？**  
  `docker-compose -f docker-compose.monitoring.yml up -d`
- **Q3: 如何觸發多集群 GitOps 部署？**  
  `helmfile -f gitops/helmfile.yaml apply`
