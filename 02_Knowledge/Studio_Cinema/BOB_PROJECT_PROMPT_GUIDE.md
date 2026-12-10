# 🎯【PHANTOM GRID 統帥指令】外部工兵 Bob 影視製作專案合約派工單
> 依據霸丸總指揮官最高指示：以專案方式下達指令，每日免費額度用完就等隔天回血繼續做，直到全部完成方可結案！

---

## 📋 專案合約規格 (Project Contract)
- **受命對象**：外部特戰工兵 Bob (PHANTOM-EXT-BOB)
- **專案代號**：`PROJECT-001-AI-CINEMA`
- **專案名稱**：《PHANTOM GRID 基地日常樂趣短片：一人成軍的極致偷懶指南》
- **專案目錄**：`C:\ibm-bob\PROJECTS\PROJECT-001-AI-CINEMA\`
- **交付目標**：6 個分鏡之 1080P AI 擬真動態人物影片（對嘴 + 呼吸微表情 + 電影運鏡），並無損縫合成最終正片。

---

## ⚙️ 統帥四大軍規指示 (Commander's Directives)

### 1. 【專案制獨立管理】
本次任務為正式專案，所有分鏡狀態、產出檔案與日誌嚴格記錄於 `progress_ledger.json`，隨時可透過 `python project_controller.py --status` 反查進度。

### 2. 【每日免費額度薅羊毛原則】
- 優先調用各大平台每日免費點數（如 **可靈 Kling AI**、**Hedra**、**海螺 AI (Minimax)**、**Luma Dream Machine**）。
- 每日檢查可用免費點數，全力生成未完成鏡頭。
- **一旦今日免費點數用完，立即休眠**：在帳本記錄斷點，標記 `WAITING_NEXT_DAY_RESET`。
- **隔日自動回血接關**：隔天點數重置後，精確接續未完成分鏡，**嚴禁重複消耗點數重跑已完成分鏡**！

### 3. 【完成門禁鐵律 (Completion Gate)】
本專案為閉環軍事任務，**直到全部 6 個分鏡 100% 渲染完成並通過總裝前，嚴禁中途擅自宣告終止！**

### 4. 【海關審查與金庫回流】
全部分鏡齊備後，執行 `python project_controller.py --assemble` 無損壓制最終成片至 `02_OUTBOX/`，經特助小幫手海關檢驗合格後，呈報指揮所由 Jack 哥親自雙簽落款！

---


### 5. 【指揮所只供素材 · Bob 自主通關】
- **權責劃分**：指揮所僅提供劇本對白、角色肖像種子圖、語音音軌母帶與最終規格目標。
- **自主解決**：Bob 必須身先士卒、想盡一切辦法達成目標（包括尋找可用免費平台、克服 API 限制、自我斷點續傳、音畫對齊與最終無損總裝）。嚴禁將計算細節或操作苦力回拋指揮所！

## 🎬 分鏡矩陣與種子提示詞 (Prompt Matrix)

### 📌 鏡頭 1：👑 總指揮官 Jack 哥 (Supreme Commander)
- **種子立繪**：`assets/portraits/avatar_jack.png`
- **音軌母帶**：`assets/audio/voice_1_Jack_哥.mp3`
- **中文台詞**：「截圖丟 samples 夾了。小的們，動起來吧。」
- **英文調用 Prompt**：
  > `Cinematic close-up of sci-fi fleet commander Jack Hu speaking authoritatively, sharp confident gaze, subtle head turning, tactical holographic lens blinking with cyan data light, command center background with floating telemetry, 4k photorealistic movie still, slow motion camera push.`

---

### 📌 鏡頭 2：🛠️ 外部特戰工兵 Bob (Combat Engineer)
- **種子立繪**：`assets/portraits/avatar_bob.png`
- **音軌母帶**：`assets/audio/voice_2_Bob.mp3`
- **英文台詞**：「Got it boss! Layout extracted, CSS variables ready! This is insane!」
- **英文調用 Prompt**：
  > `Rugged combat engineer Bob smiling excitedly, talking enthusiastically, holding heavy wrench, welding sparks drifting upwards in background workshop, dynamic industrial lighting, natural mouth movement and expressive head nod, 4k cinematic render.`

---

### 📌 鏡頭 3：📋 執行秘書 小米 (Chief Secretary)
- **種子立繪**：`assets/portraits/avatar_xiaomi.png`
- **音軌母帶**：`assets/audio/voice_3_小米.mp3`
- **中文台詞**：「報告指揮官，逆向草案已送達二辦，小米海關安檢綠燈！」
- **英文調用 Prompt**：
  > `Smart tech officer Xiao-Mi speaking crisply with polite professional smile, glowing cybernetic smart glasses reflecting code streams, dark sleek tactical command center background, natural facial micro-expressions and eye contact, 4k cinematic.`

---

### 📌 鏡頭 4：🗺️ 第二辦公室戰情官 (Tactical Officer)
- **種子立繪**：`assets/portraits/avatar_office2.png`
- **音軌母帶**：`assets/audio/voice_4_戰情官.mp3`
- **中文台詞**：「二辦拓撲展台已就緒，3D 翻頁書同步更新，坐等統帥落款。」
- **英文調用 Prompt**：
  > `Second Office tactical officer analyzing 3D holographic topological battle map, turning to camera and speaking calmly, glowing neon suit circuits, holographic tactical room, natural speech lips and confident gaze, 4k cinematic.`

---

### 📌 鏡頭 5：👑 總指揮官 Jack 哥 (Supreme Commander)
- **種子立繪**：`assets/portraits/avatar_jack.png`
- **音軌母帶**：`assets/audio/voice_5_Jack_哥.mp3`
- **中文台詞**：「很好。雙簽章注入，全軍四軌同步回流 G 槽金庫。」
- **英文調用 Prompt**：
  > `Supreme Commander Jack Hu speaking decisive final orders, calm authoritative nod, subtle eye squint, holographic command interface flashing confirmation green, cinematic lighting, dramatic sci-fi film still.`

---

### 📌 鏡頭 6：📋 執行秘書 小米 (Chief Secretary)
- **種子立繪**：`assets/portraits/avatar_xiaomi.png`
- **音軌母帶**：`assets/audio/voice_6_小米.mp3`
- **中文台詞**：「了解！金庫固化完畢，統帥請喝咖啡，PHANTOM GRID 待命下班！」
- **英文調用 Prompt**：
  > `Xiao-Mi smiling warmly and saluting smartly, speaking cheerful sign-off line, soft studio lighting in futuristic command deck, lifelike speech sync and blinking, cinematic 4k.`

---
**提示文生效時間**：2026-10-01  
**調用方式**：直接將本提示文整體複製，或於 `C:\ibm-bob\00_INBOX\` 空投下達！
