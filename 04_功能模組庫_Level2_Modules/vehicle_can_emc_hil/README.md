# PG-MOD-46-VEHICLE-CAN-EMC-HIL
> **車規級 CAN-FD 64B ✕ EMC 電磁相容性與硬體在環閉環測試總裝模組**  
> **標準規範**：ISO 26262 ASIL-D / ISO 11898-2 CAN-FD / ISO 7637-2 / ISO 11452-4 BCI  
> **資產封箱狀態**：`100% SEALED` (WORM SHA-256 存證)

---

## 🌟 核心功能特性

1. **CAN-FD 64B 差分信號物理層驗證 (ISO 11898-2)**：
   - 顯性 Dominant ($3.5\,\text{V} / 1.5\,\text{V} \rightarrow 2.0\,\text{V}$ 差分)；
   - 隱性 Recessive ($2.5\,\text{V} / 2.5\,\text{V} \rightarrow 0.0\,\text{V}$ 差分)；
   - 支援 Split $120\,\Omega$ 分流終端與共模扼流圈阻抗模型。
2. **EMC 瞬態突波與大電流噪聲注入壓測 (ISO 7637-2 & ISO 11452-4)**：
   - 支援 Pulse 1（$-100\,\text{V}$ 感性負載斷開）、Pulse 2a（$+50\,\text{V}$ 點火突波）；
   - 支援 BCI $1\,\text{MHz}\sim 400\,\text{MHz}$ 高頻共模電流噪聲擾動；
   - 內建 TVS 雙向二極管鉗位與 $1.35\times$ 剛性幾何阻尼收斂。
3. **ASIL-D 50ms 雙向硬體看門狗**：
   - 超時未餵狗立即觸發 Safe-State E-STOP 物理繼電器斷電與 Limp-Home 降級。
4. **極限確定性微內核 (<= 1.85us)**：
   - 零動態記憶體分配，微秒級執行延遲。
5. **2-Pass ZDR (0xAA -> 0x00) 記憶體物理清零 (0.00MB 殘留)**：
   - 退出前徹底抹除 64B 暫存區，簽發不可篡改 WORM SHA-256 收執。

---

## 🚀 一鍵啟動與驗收命令

```cmd
# 執行完整 4-Phase 狀態機與 WORM 驗證
python src/runner.py

# 執行白盒 5 大硬門禁測試
pytest tests/test_closure.py -v

# 執行黑盒 500 週期連續混沌壓測
python tests/run_test_task.py
```
