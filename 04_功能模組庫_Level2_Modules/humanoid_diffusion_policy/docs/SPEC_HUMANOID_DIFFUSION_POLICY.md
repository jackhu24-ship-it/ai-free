# SPEC :: PG-MOD-49-HUMANOID-DIFFUSION-POLICY
> **模組代號**：`PG-MOD-49-HUMANOID-DIFFUSION-POLICY`  
> **模組名稱**：人形機器人 50Hz 擴散策略動作去噪與 Action Chunking 算子引擎  
> **時間尺度**：中層 System 1 (10~50 Hz / 延遲預算 <= 18.5ms)  
> **安全守則**：ASIL-D 顯存硬隔離 (25% 專屬池)、Jerk 阻尼平滑、2-Pass ZDR (0.00MB)

---

## 一、模組拓撲架構
本模組專職負責在 10~50 Hz 頻率下，接收 System 2 下達的高層條件特徵與即時本體觀測向量，透過條件擴散模型去噪採樣，輸出平滑的多步動作區塊 (Action Chunks, K=16)，消除單步決策抖動。
