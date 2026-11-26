# 裝備一子 SPEC：外事雷達與通訊防火牆（gear1_sentinel_radar）

> 四圖一表。原始圖見 `mmd/`。主專案：[SPEC_01](../SPEC_01_SYSTEM_TOPOLOGY.md)

## 目標
1. 避免回信寄給 `no-reply` 類地址（10/20 Devpost、LabLab 已發生兩次）。
2. 追蹤賽事截止日，分級警示。

## 圖一 拓撲 / 圖二 時序 / 圖三 狀態 / 圖四 防禦
見 `mmd/g1_01_topology.mmd`、`g1_02_sequence.mmd`、`g1_03_state.mmd`、`g1_04_defense.mmd`。

## 表一 規則與邊界
| 項目 | 規則 |
| :--- | :--- |
| no-reply 判定 | 本地部分為 no-reply / noreply / do-not-reply / donotreply / mailer-daemon / notifications（不分大小寫） |
| 警示等級 | 剩餘天數 <0 EXPIRED；<=3 URGENT；<=7 WARN；其餘 OK |
| 日期錯誤 | fail-safe：視為 URGENT |
| 範圍限制 | 僅做純本地判斷，不連網、不寄信、不讀信箱 |