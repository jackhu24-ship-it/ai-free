# MOD_72_RAPID_STRIKE 防禦矩陣與門禁指標表

| 階段別 (Phase) | 時間邊界 (Time Budget) | 資源配額與核心任務 | 致命風險 (Failure Mode) | PHANToM 硬防護門禁 (Gate) | 降級策略 (Damping) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1: Ingress** | T+0h ~ T+6h | 抽屜拓撲建立、四圖一表落盤 | 題目過大、方向歧異、試圖自訓模型 | 禁寫商業代碼；白皮書未就緒前禁止推進 | 降級為現成 API 串接架構 |
| **Phase 2: Staging** | T+6h ~ T+24h | 單一核心 Loop、最小可行 Input/Output | 花時間刻會員登入、設定頁等無用邊緣功能 | 門禁：24h 內必須完成第 1 次真實資料點通 | 砍掉所有非核心選單與複雜彈窗 |
| **Phase 3: Compute** | T+24h ~ T+48h | 黃金路徑拋光、四大門禁壓測 | Demo 路徑發生 Unhandled Exception | 門禁：連續 50 次名義測試 0 Error | 邊緣路徑全面掛載靜態 Mock 降級保護 |
| **Phase 4: Governance** | T+48h ~ T+72h | 4分鐘影片定稿、公開 URL 部署、送件 | 最後一刻 API 報錯、影片上傳逾時、僅本機可跑 | 門禁：T-6h 必須取得第三者外部瀏覽器驗收通過 | 啟用預錄影片備援、切換至靜態鏡像伺服器 |
