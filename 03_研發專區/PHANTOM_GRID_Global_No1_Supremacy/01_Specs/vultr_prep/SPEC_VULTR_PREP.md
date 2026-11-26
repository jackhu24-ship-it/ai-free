# Vultr: Agent Rush 預備子 SPEC（骨架階段）

> 賽事：Vultr: Agent Rush Hackathon，線上 11/03–11/08，主題「Build AI agents that do real work — safely sandboxed on Vultr」。官方題冊 11/03 才公布，**本階段所有賽題細節為待補**。圖見 `mmd/`。

## 表一 規則與邊界
| 項目 | 規則 |
| :--- | :--- |
| 沙盒層 | `run_sandboxed`：shell=False、白名單、逾時、輸出截斷、環境清洗 |
| 隔離程度 | **行程級策略，非真正隔離**；真正隔離靠 Dockerfile（非 root）與 Vultr 環境 |
| Dockerfile | `06_LiveApp/Dockerfile` 通用骨架，未在 Vultr 實際部署驗證 |
| 交件模板 | `07_SubmissionPackage/VULTR_SUBMISSION_TEMPLATE.md`，TODO 欄位待題冊 |
| 待補 | 官方評分標準、必用技術、提交格式、影片長度限制 |
