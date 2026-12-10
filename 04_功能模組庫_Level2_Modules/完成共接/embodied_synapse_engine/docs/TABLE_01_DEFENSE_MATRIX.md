# TABLE 01 :: 全階段資源調配與防禦矩陣表 (Defense Matrix)
> **模組編號**：`PG-MOD-EMBODIED-SYNAPSE` (`embodied_synapse_engine`)  
> **標準依據**：ISO 26262 ASIL-D / IEEE 802.1AS gPTP / 2-Pass ZDR (0.00MB)  

---

| 執行階段 | 核心機制與模組 | 資源與時序配置 | 潛在故障模式 | 硬門禁標準 | 阻尼與自癒修正策略 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Phase 1：感知與脊髓反射** | 傳入神經探針 & 脊髓痛覺反射弧 (`SpinalReflexGuard`) | 1000Hz 採樣，反射延遲 $\le 1.85\mu\text{s}$ | 過流、撞擊或失穩仍等高層推理，導致硬體受損 | 痛覺反射 $\le 1.85\mu\text{s}$，零壞幀 | 瞬時切斷輸出並啟動 $1.35\times$ 剛性阻尼煞車 |
| **Phase 2：快慢雙系統推理** | System 2 (VLM/世界模型) & System 1 (VLA/Diffusion) | System 2 ($1\sim 5\text{Hz}, < 300\text{ms}$)、System 1 ($10\sim 50\text{Hz}, < 20\text{ms}$) | 高層推理卡頓、視覺遮擋或動作軌跡抖動 | 單步動作塊平滑輸出，不阻塞底層控制 | VLM 超時自動旁路，System 1 沿用安全緩衝與外推 |
| **Phase 3：邊緣自練與顯存守衛** | 預測殘差 $e(t)$、Physics-LoRA ($r=4, \alpha=8$) & VRAM 守衛 | 靜態 SRAM 自練、VRAM 警戒 48GB / 熔斷 50GB | 磨耗/溫漂導致殘差發散，或顯存失控溢出 | LoRA 收斂 Loss $< 0.05$，VRAM $< 50\text{GB}$ | 殘差超標觸發在線微調與前饋補償；VRAM 超標硬熔斷 |
| **Phase 4：治理與物理銷毀** | 2-Pass ZDR 抹除 & WORM 審計收執 (`SpinalReflexGuard`) | 雙重覆寫 (`0xAA -> 0x00`) 搭配記憶體屏障 | 敏感資料或暫存權重殘留、缺少可稽核紀錄 | 殘留量嚴格 $= 0.00\text{MB}$，WORM 憑證簽發 | 強制實體清零並鎖定輸出閘門 |
