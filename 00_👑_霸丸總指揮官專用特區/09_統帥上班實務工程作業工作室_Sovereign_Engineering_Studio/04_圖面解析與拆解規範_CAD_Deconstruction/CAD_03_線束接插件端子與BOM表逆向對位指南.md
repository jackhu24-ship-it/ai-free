# PHANToM GRID :: 線束接插件、端子與 BOM 表逆向工程對位實務指南
> **指南編號**：`PG-CAD-GUIDE-003`  
> **遵循憲章**：小腦 01 (`AGENTS1.md`) Rule 99 (零件圖塊與 BOM 屬性) / Rule 100  
> **編撰主管**：最高統帥 Jack Hu (物理本質總導師 ✕ Solo Architect)  
> **審查發行**：全軍掌舵者兼指揮官秘書長小米 (海關雙簽)

---

## 🧩 一、 實物逆向工程的核心思維與痛點

在實體汽車線束拆解與逆向開發過程中，最容易出現「買錯接頭、壓錯端子、買漏防水栓」的三大工程災難。本手冊傳授統帥實戰親傳的「由外向內三層逆向識別法」：

```text
  [第 1 層：連接器膠殼本體識別] ──> (外殼原廠刻印代號 / 牙口鎖扣結構 / Pin 腳排列)
                    │
                    ▼
  [第 2 層：插拔金屬端子體系識別] ──> (簧片結構 / 壓接翅爪型 / 鍍層材料 / 舌片定位卡點)
                    │
                    ▼
  [第 3 層：密封防水附件體系識別] ──> (防水膠塞直徑 / 盲塞 Dummy Plug / 二次防退鎖 TPA)
```

---

## 🔍 二、 車載三大原廠連接器體系特徵與逆向查表法

| 原廠廠牌 (Maker) | 代表系列 (Series) | 典型外觀特徵 | 端子規格 (Terminal Width) | 常用車載區域 |
| :--- | :--- | :--- | :--- | :--- |
| **TE Connectivity (AMP)** | AMP Superseal 1.5 / MCP 2.8 | 黃色/黑色膠殼，雙扣式外鎖，厚重矽膠密封圈 | $1.5\,\text{mm} / 2.8\,\text{mm}$ | 發動機艙、差速器、底盤感測器 |
| **Yazaki (矢崎)** | 090 II (2.3mm) / 040 III | 灰色/白色高韌性 PBT，側向抽拉二次鎖扣 | $0.64\,\text{mm} / 2.3\,\text{mm}$ | 儀表板、車身主線束、門線 |
| **Sumitomo (住友電裝)** | TS 025 / HW 防水系列 | 綠色/黑色防水卡扣，雙彈片自彈舌片 | $0.64\,\text{mm} / 2.2\,\text{mm}$ | ECU 控制器接頭、ABS/ESP 總成 |
| **Molex (莫仕)** | Mini50 / MX150 | 超小型高密度插針，防呆鍵位凹槽多變 | $0.50\,\text{mm} / 1.5\,\text{mm}$ | 車載乙太網、車機螢幕、CAN 網關 |

---

## 🛠️ 三、 端子金屬件逆向卡尺測量四要素

在沒有原廠原圖的情況下，使用數位電子游標卡尺及工具顯微鏡量測以下 4 項關鍵特徵：

1. **配合插針寬度 (Mating Tab Width, $W$)**：
   - 測量公端子舌片寬度：$0.64\,\text{mm} \rightarrow$ 025系列；$1.5\,\text{mm} \rightarrow$ 060系列；$2.3\,\text{mm} \rightarrow$ 090系列；$2.8\,\text{mm} \rightarrow$ MCP系列。
2. **端子材料厚度 (Stock Thickness, $t$)**：
   - 車規端子通常為高導電黃銅（Brass）或磷青銅（Phosphor Bronze），厚度 $t = 0.25\,\text{mm} \sim 0.35\,\text{mm}$。
3. **定位卡舌間距 (Lance Distance, $L_{\text{lance}}$)**：
   - 從端子配合面邊緣到金屬自彈卡舌（Locking Lance）突起點之距離，誤差不超過 $\pm 0.05\,\text{mm}$，否則插入膠殼後無法鎖扣或晃動游隙過大。
4. **適用線徑範圍 (Wire Range)**：
   - 端子尾部開口型壓接翅展開長度：
     - $0.35 \sim 0.50\,\text{mm}^2$：導體壓接翅展開寬度約 $3.0\,\text{mm}$。
     - $0.85 \sim 1.25\,\text{mm}^2$：導體壓接翅展開寬度約 $4.5\,\text{mm}$。
     - $2.00 \sim 3.00\,\text{mm}^2$：導體壓接翅展開寬度約 $6.0\,\text{mm}$。

---

## 📊 四、 BOM 表屬性提取與雙向 100% 對位驗證

在 AutoCAD 中定義標準屬性圖塊（`ATTDEF`），輸出至 Excel/ERP 系統之標準欄位：

```text
[AutoCAD 屬性圖塊: CONN_12P_SEALED]
 ├── ATTRIBUTE: REF_DES    = "CONN_DIFF_ECU"
 ├── ATTRIBUTE: PART_NO    = "TE-282087-1"
 ├── ATTRIBUTE: MAKER      = "TE Connectivity"
 ├── ATTRIBUTE: PIN_COUNT  = "12"
 ├── ATTRIBUTE: MATING_PN  = "TE-282088-1"
 ├── ATTRIBUTE: TERM_PN    = "TE-282110-1" (12 PCS)
 ├── ATTRIBUTE: SEAL_PN    = "TE-281934-2" (12 PCS)
 └── ATTRIBUTE: TPA_PN     = "TE-282089-1" (1 PC)
```

- **逆向雙向對位驗收天條**：
  - 產出的 BOM 表料號必須能在 DigiKey、Mouser 或原廠官方型錄 100% 檢索到有效規格書 (Datasheet)。
  - 替代料（Second Source）必須提供詳細工程比對報告，經最高統帥 Jack Hu 簽核審批後始准列入正式 BOM！
