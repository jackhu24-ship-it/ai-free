# 跨裝置 Agent 工作流三技能 — AntiGravity 2

三個專案層級 Skills，讓 AntiGravity 2 在不同電腦與 session 間接續同一專案。

| 層級 | 條件 | 交付 |
|---|---|---|
| L1 本地 | 可讀寫專案資料夾 | `AGENTS.md`、`ANTIGRAVITY.md`、`handoff.md` |
| L2 GitHub | `gh` 已登入且使用者授權 | 預設私有 repo 與版本歷史 |
| L3 Obsidian | 有可用連接器與已登記筆記路徑 | 詳細決策、踩坑與進度 |

## 使用

```powershell
git clone https://github.com/mathruffian-dot/cross-device-agent-skills-antigravity2.git
Set-Location .\cross-device-agent-skills-antigravity2
agy
```

在 AntiGravity 2 輸入 `/skills`，應看到 `project-init`、`startup`、`shutdown`。

- 「初始化這個專案」：建立 L1，經確認後才建立 L2/L3。
- 「開工」：唯讀載入交接與 Git 狀態，不自動 pull、commit 或 push。
- 「收工」：更新交接；先呈現差異與提交內容，確認後才 commit/push。

安全原則：憑證不進 repo；既有規則檔不覆蓋；外部寫入先預覽；各層不可用時優雅降級。

本 repo 衍生自 `cross-device-agent-skills`，移除 `.codex-plugin` 與 OpenAI 專用中繼資料，改用 `.agents/skills`。

MIT License
