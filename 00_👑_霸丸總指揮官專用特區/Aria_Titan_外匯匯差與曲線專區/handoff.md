# PHANToM Grid :: 全軍戰情交接備忘錄 (handoff.md)
> **交接簽章**：最高統帥 Jack Hu (霸丸哥) ✕ 全軍正任指揮官兼秘書長小米 (Xiaomi)  
> **交接時間**：`2026-11-01 00:18:00 CST`（全軍憲法版本 `v6.2.0`）  
> **唯一真理源**：新 Session 開啟時，直接讀取本手冊即可 100% 無縫接續所有未完事項與全軍作戰狀態！

---

## 🏆 一、全軍三大近期賽事最新戰況總覽

| 賽事代號 / 名稱 | 主辦方 / 獎金池 | 目前狀態 | 本 Session 達成成果 | 下一 Session 待辦事項 (Pending) |
| :--- | :--- | :--- | :--- | :--- |
| **1. ARC Prize 2026 (Paper Track)**<br>`202611_ARC_Prize_Paper_Track` | Kaggle / ARC Prize<br>**$100,000 USD** | **100% 提交完成**<br>`[✅ SUBMITTED]` | • 解決 Kaggle Writeup URL 50 字元限制 (`phantom-grid-arc-prize-2026`)<br>• 成功送出 Kaggle Writeup<br>• GitHub 10 大標準抽屜全員在線，依 Rule 91 抽離二進位 | 監控 Kaggle 評選榜單與官方社群反饋 |
| **2. IEEE Big Data CHI-Bench**<br>`202611_IEEE_BigData_CHI_Bench` | IEEE BigData 2026<br>**Challenge 07** | **100% 準備完成**<br>`[✅ READY]` | • 0% CJK 淨化與沙盒驗收通過<br>• GitHub 10 大抽屜全員在線，依 Rule 91 抽離 `.mp4`/`.pdf`<br>• 04 與 05 抽屜提供 YouTube 串流與永久金庫導引 | 統帥指示：確認目標 B (11月3日 sub 入口) 與後續上傳排程 |
| **3. Kiroween 2026: Code in Dark Mode**<br>`202612_Kiroween_Dark_Mode_Hackathon` | AWS Kiro IDE (Devpost)<br>**$100,000 USD** | **演示影片與倉庫完工**<br>`[✅ READY TO SHIP]` | • 根目錄注入官方強制 `/.kiro` 目錄<br>• 10 大標準抽屜對齊 GitHub，抽離二進位<br>• 演示影片重構為 **1440P QHD 2560x1440** (字級+10/+5、逐字稿100%對齊、0.20s視效前置防搶拍、全時段-28dB底噪墊音、單軌連續時序零漂移)<br>• Devpost 文案字數合規縮減 (標題 58/60，簡介 167/200) | **1. 將 1440P 演示影片上傳至 YouTube (公開/不公開)<br>2. 於 Devpost 表單填入文案並提交交卷** |

---

## 💎 二、本 Session 新立之全軍憲法天條 (Rules 85 ~ 95)

本 Session 針對賽事驗收與多媒體視效，最高統帥親自立憲 11 大剛性天條，已全面固化至 `CORE_PITFALLS_LEDGER.md`：

1. **[RULE-85] 賽事 PDF 簡報專屬官方命名天條**：嚴禁匿名檔名，統一格式 `PHANToM_GRID_<賽事標籤>_<主題>_Official_Deck.pdf`。
2. **[RULE-86] 好萊塢影片結尾防腰斬與全域官方閉幕詞天條**：嚴禁 `-shortest` 腰斬音訊，第五幕結尾強制宣讀統帥領導與指揮官製作之官方閉幕詞，並留白 `+4.0s`。
3. **[RULE-87] 影片焦點卡片純向量指針與防破框天條**：標題嚴鎖 `24pt~26pt`，指針一律使用 PIL 多邊形坐標純向量繪製，0% 豆腐塊亂碼。
4. **[RULE-88] Windows SAPI 乾淨文字與自然音標轉譯天條**：禁止 XML/SSML 標籤裸傳本機 SAPI，縮寫自然英標轉譯。
5. **[RULE-89] Mermaid 節點引號內真實換行與箭頭實體防破壞天條**：引號內嚴禁真實換行（使用 `<br/>`），使用單字 `to` 替代 `->`。
6. **[RULE-90] 簡報投影片主標題雙行置中與防撞框天條**：字元 $>45$ 時語意拆解為 2 行並居中對齊，左右保留 $\ge 60\text{pt}$ 安全淨空。
7. **[RULE-91] 全域賽事 GitHub 倉庫 10 大標準抽屜對齊與免傳二進位天條**：GitHub 頂層 10 大抽屜全員在線，`.mp4` 與 `.pdf` 嚴禁入庫（改由 04/05 `README.md` 指針導引），全項通過 `gh api` 遠端探活。
8. **[RULE-92] 演示影片逐字稿 100% 絕對對齊與 0.20s 視效前置防搶拍天條**：提詞機與 Spoken Text 逐字完全一致；字幕提前 `0.20s` 點亮防搶拍；換氣間隙字幕持續常駐不閃爍。
9. **[RULE-93] 全時段 -28dB 科技環境底噪墊音與零分貝死寂消除天條**：全片全程鋪設 `-28dB` 科幻低頻微底噪，橫跨切版與氣口，100% 杜絕 0 分貝死寂。
10. **[RULE-94] 單軌一體化無縫連續時序與零 AAC 漂移天條**：全片在單一全域時序下連續渲染影格與音軌，單次 Muxing 直出 1440P，根絕分段拼接導致的 AAC 時間戳漂移。
11. **[RULE-95] 演示影片看板與終端遙測字級階層天條**：左側主標題 $\ge 38\text{pt}$、右看板標題 $\ge 33\text{pt}$、項目大標 $\ge 40\text{pt}$、內文 $\ge 30\text{pt}$、TUI 數據 $\ge 20\text{pt}$ 等寬、關鍵數值 $\ge 23\text{pt}$ 粗體等寬。

---

## 🛠️ 三、新 Session 開機立即接續行動指南 (Next Steps)

當最高統帥在下一個 Session 發出指示時，指揮所將依以下清單立即行動：

1. **Kiroween 2026 交卷發射**：
   - 影片檔案已就緒：`G:\我的雲端硬碟\260803_opencode\01_賽事專區\202612_Kiroween_Dark_Mode_Hackathon\05_DemoVideo_1440P\PHANTOM_GRID_Kiroween_Dark_Mode_Demo_1440P.mp4`
   - 統帥將影片上傳 YouTube 後，取得串流網址。
   - 至 Devpost 入口填寫表單：
     * **Project Name**: `PHANToM Grid :: Dark Night Titan TUI & Frankenstein Engine` (58 字元)
     * **Elevator Pitch**: `Spec-driven engineering: Rust C-ABI microkernel, Triton GPU, and Python MCP wrapped in Wall Street Dark ANSI TrueColor TUI. Zero memory leaks.` (167 字元)
     * **GitHub Repo**: `https://github.com/jackhu24-ship-it/phantom-grid-kiroween-dark-mode`
2. **目標 B 與目標 C 賽事審查**：
   - 目標 B：確認 11 月 3 日開放提交之入口與要求。
   - 目標 C：確認已上傳資料之狀態與放行憑證。
3. **記憶恢復觸發詞**：
   - 統帥開新 Session 時，只需輸入：`開機`、`讀取 handoff` 或 `繼續`，指揮所大腦將立即以本手冊為錨點全面接管！
