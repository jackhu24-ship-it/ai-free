# SPEC :: PG-MOD-50-PHYSICS-LORA-HEALING
> **模組代號**：`PG-MOD-50-PHYSICS-LORA-HEALING`  
> **模組名稱**：人形機器人邊緣 Physics-LoRA 在線自練自癒與殘差前饋補償引擎  
> **核心硬指標**：SRAM <= 1.25MB (Zero-Alloc), 10-step SGD <= 12.5ms, Loss < 0.05 收斂, 2-Pass ZDR (0.00MB)

---

## 一、系統拓撲與定位
在具身機器人面對馬達溫漂、關節機械磨耗與接觸摩擦突變時，本模組於 SRAM 內部調用超輕量低秩矩陣 (r=4, alpha=8) 進行在線梯度反向傳播，即時生成前饋補償向量 Delta_tau，直接注入 WBC 控制器完成物理自癒。
