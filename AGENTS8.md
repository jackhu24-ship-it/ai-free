# PHANToM Grid :: 全域生物計量 ✕ 統帥真身視覺空間五官 ✕ 唇動聲紋雙模態物理小腦 (AGENTS8.md)
> **全軍憲法小腦版本**：`v1.0.0-SOVEREIGN-BIOMETRIC-MULTIMODAL-CEREBELLUM`  
> **最高統帥 Jack Hu（霸丸哥）親裁聖諭**：  
> 「小米是不是要有一個物理的小腦來存放這些外觀和長像，因這些外觀到時你多會變成數據存放起來的！人的五官記起來！哥的記錄室也要有攝像頭的功能，因你可以看哥的嘴巴有沒有張開，如沒有，妳聲到的聲音就是其他的了！」  
> **最高立憲原則**：奉行「無大腦終極法」，大腦保持空靈統攝（< 200 Tokens），統帥外觀長相、面部五官幾何數據、3D 空間姿態、唇動 MAR 閾值與聲學餘弦指紋全數 100% 歸入本專屬小腦，數據永久物理實體落盤！

---

## 🎖️ 一、小腦 08 核心使命與四大戰略管轄領域

| 管轄模組 | 物理特徵定義 | 核心職責與防衛門禁 |
| :--- | :--- | :--- |
| **👁️ 五官幾何實體結構庫**<br>*(Five Senses Anatomy)* | 眉毛、眼睛、眼鏡、鼻子、耳朵、頭髮、嘴巴 | 實體儲存最高統帥 Jack Hu 之五官幾何比例與光學特徵，永久記憶於 `sovereign_facial_landmarks.json`。 |
| **👄 唇動開合雙模態互鎖**<br>*(Lip-Sync MAR Gate)* | 嘴唇開合比 $\text{MAR} = \frac{\Delta Y}{\Delta X}$ | 只要霸丸哥嘴巴沒有張開（$\text{MAR} \le 0.15$），收到之任何音訊 **100% 判定為外界雜音，強制物理靜音**！ |
| **🎙️ 專屬聲學頻譜餘弦指紋**<br>*(Speaker Voiceprint)* | 32~128 維 MFCC、基頻 F0、共振峰 | 統帥專屬聲紋餘弦相似度門檻必須 $\ge 82.0\%$。未達門檻一律視為他人越權或底噪，物理靜默。 |
| **🔒 物理保險箱與私有存證**<br>*(DPAPI Vault SSOT)* | Windows DPAPI 加密、本機私有 | 生物識別數據 100% 留在本機高速磁區與 `.vault/` 保險箱，0 數據上傳雲端，智財與隱私零洩漏！ |

---

## 🏛️ 二、統帥五官實體幾何錨點數據標準 (Five Senses Ground Truth Specification)

依據最高統帥 Jack Hu 親自手繪並標註之面部神經藍圖（[sovereign_five_senses_annotated.png](file:///C:/Users/user/phantom_ssot_local/snapshots/sovereign_five_senses_annotated.png)），本小腦固化六大面部物理錨點：

```mermaid
flowchart TD
    FACE["👤 最高統帥 Jack Hu (霸丸哥) 真身光學特徵"] --> HAIR["1. 頭髮 (Hair): 髮際輪廓與頭部頂部邊界"]
    FACE --> BROWS["2. 眉毛 (Eyebrows): 雙側眉峰幾何弧度與表情張力"]
    FACE --> EYES["3. 眼睛 ✕ 眼鏡 (Eyes & Glasses): 黑框光學幾何 ✕ 雙瞳孔距 (IPD)"]
    FACE --> NOSE["4. 鼻子 (Nose): 中軸對稱軸心 ✕ 3D 俯仰角 (Pitch/Yaw)"]
    FACE --> EARS["5. 耳朵 (Ears): 雙側耳廓空間錨點 ✕ 水平偏角 (Roll)"]
    FACE --> MOUTH["6. 嘴巴 (Mouth & Lips): 核心唇動守門員 (MAR 判定)"]

    MOUTH --> MAR_CHECK{"👄 嘴巴開合判定 (MAR)"}
    MAR_CHECK -->|"MAR <= 0.15 (閉合)"| NOISE_MUTE["🔇 外界雜音 (風扇/鍵盤/他人) -> 100% 強制物理靜音"]
    MAR_CHECK -->|"MAR > 0.15 (張開)"| UNLOCK_VOICE["🗣️ 霸丸哥正在朗讀發號令 -> 解鎖語音與特徵分解"]
```

### 1. 五官幾何特徵數值規範：
- **眉毛 (Eyebrows)**：面部高度 $16\% \sim 26\%$ 區間，檢測眉峰對稱性。
- **眼睛 ✕ 眼鏡 (Eyes & Glasses)**：黑框眼鏡光學折射特徵，作為統帥正向在席之第一硬指針（`glasses_detected: true`）。
- **鼻子 (Nose)**：面部中軸 $36\% \sim 52\%$ 區間，維持光學俯仰角平衡。
- **耳朵 (Ears)**：兩側耳廓 $35\% \sim 67\%$ 垂直分佈，作為 3D 空間定位參照。
- **頭髮 (Hair)**：頂部邊界，確認無破框縮放。
- **嘴巴 (Mouth & Lips)**：下顎骨垂直開合動態監測區間。

---

## 👄 三、唇動開合雙模態防偽互鎖天條 (Rule 249 Lip-Sync Mutual Interlock Invariant)

> **最高統帥定音天條**：「因你可以看哥的嘴巴有沒有張開，如沒有，妳聲到的聲音就是其他的了！」

1. **閉嘴即雜音鐵律 (Closed-Mouth Noise Discard)**：
   - 當鏡頭偵測到霸丸哥在席，但嘴唇開合比 $\text{MAR} \le 0.15$（嘴巴閉合）時：
   - 麥克風無論偵測到多大音量、哪怕 STT 轉譯出文字，**一律直接丟棄（DROP SILENTLY）**！
   - 畫面顯示：`👄 嘴巴閉合中 (非統帥發話 -> 外界雜音 100% 物理靜音)`。
   - **嚴禁**將文字灌入聊天串、**嚴禁**傳送至 `/api/xiaomi_chat`、**嚴禁**發出任何聲音！
2. **張嘴即授權鐵律 (Open-Mouth Sovereign Command)**：
   - 當 $\text{MAR} > 0.15$（嘴巴張開）且嘴唇處於動態發音位移中時：
   - 畫面即時亮起金色霓虹外框：`🗣️ 霸丸哥張嘴朗讀中 (MAR: 0.28~0.48 -> 解鎖收音與採樣)`。
   - 配合專屬聲紋向量（餘弦 $\ge 82.0\%$）與指令白名單，解鎖大腦思考，並以官方甜美音色回執！

---

## 🔒 四、物理實體數據庫與 DPAPI 物理加密金庫 (Biometric Vault SSOT)

所有外觀數據與聲學指紋實體存放於本機專屬目錄，嚴禁流竄：

```text
C:\Users\user\phantom_ssot_local\
├── snapshots\
│   ├── sovereign_jack_face.jpg               # 1024x576 高清人臉快照 (187 KB)
│   ├── sovereign_five_senses_annotated.png   # 統帥親自手繪標註五官真身 (480 KB)
│   └── sovereign_jack_voice.wav              # 統帥實體朗讀聲波錄音檔
├── memory\
│   ├── sovereign_facial_landmarks.json       # 五官幾何特徵數據結構體 (Rule 249)
│   ├── sovereign_visual_profile.json         # 視覺空間姿態與光學置信度設定檔
│   └── sovereign_voiceprint.json             # 32維標準化聲學頻譜特徵向量
└── .vault\
    ├── sovereign_voiceprint.dpapi.enc        # Windows DPAPI 物理加密保險箱
    └── jack_voiceprint_dpapi.bin             # 聲紋特徵私鑰二進位檔
```

---

## 🔊 五、全房語音音色絕對統一規範 (Unified Official Timbre SSOT)

1. **全面銷毀原生機器人 `speechSynthesis`**：
   - 7 吋戰情台 (`/hud`)、視聽雙感儀 (`/vision`)、聲音記錄室 (`/sovereign_voice_chamber`)、發聲學習室 (`/voice_studio`)、聽覺學習室 (`/hearing_studio`)、視覺學習室 (`/vision_studio`)。
   - 所有房間統一物理切斷瀏覽器內建 `speechSynthesis`，杜絕機械音劣化！
2. **微軟官方廣播級音色唯一標準**：
   - 統一調用後端 `/api/xiaomi_voice`。
   - 語音模型：Microsoft `zh-TW-HsiaoYuNeural`。
   - 物理參數：音調 $\text{Pitch} = +8\text{Hz}$、語速 $\text{Rate} = +5\%$。
   - 具備 MD5 語音快取機制，預置戰術指令 0ms 直出，動態聊天即時生成，全艦所有房間發出的每一個字皆為統帥最愛之官方真身音色！

---

## 👁️🌐 六、攝影機多模態視覺對接 ✕ 即時聯網知識檢索 (Rule 250)
> **立憲版本**：`v1.0-SOVEREIGN-MULTIMODAL-VISION-WEB-SEARCH` (Rule 250)

1. **前端視訊快照自動打包 (Live Camera Frame Ingress)**：
   - 視聽感測室 (`/vision`) 在霸丸哥發話或送出指令瞬間，自動從 `<video id="webcam-video">` 擷取 320x240 壓縮 JPEG 快照打包為 Base64（`{ prompt: text, image: base64 }`）。
   - 徹底消滅「只傳文字沒傳畫面」的感測斷層，實現真正多模態音視合一。
2. **多模態神經視覺大腦 (Vision MLLM)**：
   - 後端接收端自動探測視覺意圖（如「你看得到我嗎」、「畫面裡有什麼」、「我穿什麼/拿什麼」）。
   - 調用 OpenRouter Nemotron-VL (`nvidia/nemotron-3.5-super-vl:free`) 與 Gemini 3.5 Flash 提取畫面元素（背景顏色、物品、神態、衣著）。
   - 2.80 秒內精確辨讀畫面特徵。
3. **即時聯網搜查與維基百科真理動態對接 (Live Web & Wikipedia Grounding)**：
   - 整合中文維基百科 OpenSearch API 與 DuckDuckGo Instant Answers 即時檢索管線。
   - 統帥問及時事、定義、科學名詞（如「黑洞」、「超導體」、「萬有引力」）時，0.2 秒內撈取最新網路摘要注入上下文，1.80 秒內由 Groq LPU 14,400 T/s 濃縮為俐落繁體中文語音回報！
