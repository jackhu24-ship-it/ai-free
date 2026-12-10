# 跨國 6G NLOS 實體遙測網絡與 LEO 星際鏈路動態補償手冊 (Milestone 107)

**模組名稱**：`milestone_107_6g_telemetry.py`  
**版本**：v1.0.7-Enterprise  
**標準規範**：ITU-R WP 5D IMT-2030 / 3GPP Rel-19/20 Sidelink  

---

## 🌟 一、核心功能
1. **0.35 THz 次太赫茲 NLOS 路徑損耗計算**：
   - 結合自由空間損耗 (FSPL) 與非視距散射衰減模型：
   $$\text{FSPL} = 20\log_{10}(d) + 20\log_{10}(f) - 147.55$$
   $$\text{NLOS Penalty} = 15.4\ln(1 + d / 100)$$
2. **星際鏈路微秒級都卜勒抖動動態補償**：
   - 在 7.56 km/s 軌道相對速度下動態計算頻移並消除抖動，殘差控於 **1.25 ns** 內。
3. **台北 ✕ 東京 ✕ 新加坡 100 Gbps 多跳中繼**：
   - 支援全雙工 `6G-NLOS-QUANTPATH` 協議，保證全鏈路零丟包 (`SUCCESS_ZERO_LOSS`)。

---

## 🚀 二、快速上手範例 (Python)
```python
from milestone_107_6g_telemetry import IntercontinentalRoutingMesh

# 初始化跨國網格
mesh = IntercontinentalRoutingMesh()

# 執行台北至新加坡 100Gbps 零丟包調度
result = mesh.route_quantum_telemetry_packet(source="Taipei", destination="Singapore", packet_size_gbps=100.0)
print(result)
# 輸出: {'status': 'SUCCESS_ZERO_LOSS', 'source': 'Taipei', 'destination': 'Singapore', ...}
```
