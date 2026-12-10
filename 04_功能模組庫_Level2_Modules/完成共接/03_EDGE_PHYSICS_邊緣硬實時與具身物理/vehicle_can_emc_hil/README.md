# PG-MOD-46-VEHICLE-CAN-EMC-HIL (v3.0-SS-OMEGA)
> **車規級 CAN-FD 64B ✕ EMC 電磁相容性與硬體在環閉環測試總裝模組（終極進化版）**  
> **標準規範**：ISO 26262 ASIL-D / DO-254 DAL-A (TMR 2-out-of-3) / ECE R10-6th / ISO 11898-2 CAN-FD / ISO 7637-2 / ISO 11452-4 BCI  
> **資產封箱狀態**：`100% SEALED` (WORM SHA-256 存證)

---

## 🌟 五大終極進化器官 (v3.0-SS-OMEGA)

1. **記憶與經驗自演化（Pre-ZDR 零 PII 經驗蒸餾器）**：
   - 融合 PG-MOD-40 與 MOD_LOVELACE_SPEC_ENGINE 脫敏蒸餾機制；
   - 在執行 3-Pass 物理覆寫前，自動剝離專案代號、車型、VIN 與時間戳機敏欄位；
   - 僅將 `FREQ_BAND(90-135MHz)::V_POL_DELTA(+7dB)::TAIL_LOOP -> NiZn_43_2Turns` 抽象法則寫入 `distilled_skills_ss.jsonl`，達成「0.00 MB 殘留但越測越快」。

2. **亞閾值累積熱疲勞預警（Miner's Rule 頻譜基底疲勞積分 ＋ 雙門檻遲滯迴線）**：
   - 融合 PG-MOD-48（非線性累積疲勞與相變臨界預警模組）；
   - 針對貼近 ECE R10-6th 限值線（Margin $< 3\,\text{dB}$）的密集梳狀波峰進行連續時間非線性積分；
   - 當等效風險累積至 $D \ge 0.70$ 時提前注入 $1.35\times$ 剛性阻尼強制升級濾波規格，回落至 $D < 0.55$ 才解除，杜絕終測（Final Scan）翻車。

3. **橫向貫通線束總圖與 KiCad 自動改板（跨模組自動閉環管線）**：
   - 自動發送 JSON Netlist 補丁給 **PG-MOD-27-HARNESS**（汽車線束總圖模組），寫入閉合式磁環（$17.5\times 9.5\times 28.5\,\text{mm}$，NiZn #43）與熱縮套管工時（45s）；
   - 同步觸發 **PG-MOD-49**（KiCad 自動佈線）在 12V 電源入口補上 `0402 100pF C0G` 高頻旁路電容。

4. **抗 SEU 三模表決與雙模在環（DO-254 DAL-A TMR ＋ SIL/HIL 無痛切換）**：
   - 三通道同步核對差分位準與限值階梯線，2-out-of-3 仲裁抗單粒子翻轉（SEU Bit-flip）；
   - 支援 SIL_MOCK / HIL_PHYSICAL 雙模無痛切換，當實機物理置信度 $< 0.95$ 時自動鎖入 8% 統帥硬門禁。

5. **裁判盲測（Test the Tester 12/12 攔截 ＋ 3-Pass 軍規銷毀）**：
   - 內建 12 組預埋壞對策陷阱題庫（高頻誤用 MnZn、夾錯 50cm 位置、單線未共模繞圈、Y5V 溫度衰減、開槽過地、TVS 結電容過大等），裁判內核必須 **12/12 全數攔截**；
   - 結案執行 **3-Pass DoD ZDR（0xAA -> 0x55 -> 0x00，殘留 0.00 MB）** 與 WORM SHA-256 存證。

---

## 🚀 一鍵啟動與驗收命令

```cmd
# 執行完整 4-Phase 狀態機與 WORM 驗證
python src/runner.py

# 執行白盒 10 大硬門禁測試
pytest tests/test_closure.py -v

# 執行黑盒 500 週期連續混沌壓測與 12/12 盲測全綠
python tests/run_test_task.py
```
