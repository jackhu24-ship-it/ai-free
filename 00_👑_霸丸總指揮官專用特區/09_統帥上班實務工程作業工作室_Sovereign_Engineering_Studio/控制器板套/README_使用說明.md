# UTV 控制器 板套 (標準圖框模板套) 使用說明

本板套依 `G:\我的雲端硬碟\TGB\交接資料\UTV\UTV_控制器圖面` 現行 8 張控制器圖盤點後新建 (原檔未修改)。
內容範圍與欄位取自原圖實際版式: A3/A2 橫式、標題欄 (DRAWING NO. / DESCRIPTION / MATERIAL / PCS / SCALE / DRAWN / CHECKED / APPROVED)、修改記錄欄、公差註記 (linear 0-10=±0.3，10-100=±0.5，angular ±1°)。

## 檔案清單
- `templates/UTV_Controller_A3_Template.dwg` 與 `.dwt`: A3 橫式模板 (420x297 mm，圖框內距 10mm)
- `templates/UTV_Controller_A2_Template.dwg` 與 `.dwt`: A2 橫式模板 (594x420 mm，圖框內距 10mm)
- `templates/UTV_Controller_A3_Template.dxf` / `UTV_Controller_A2_Template.dxf`: 同模板 DXF 原始檔 (AutoCAD 2018 格式)，供程式化取用或轉其他 CAD
- `audit/UTV_控制器圖面_盤點表.md`: 原圖盤點依據 (料號、版式、單位、圖元數)
- `manifest.sha256`: 本板套檔案 SHA-256 清單

## 模板內含設定
- 單位: INSUNITS=4 (mm)，MEASUREMENT=1 (公制)。舊原圖多為未設單位但數值以 mm 繪製，導入舊幾何時以 1:1 貼入即可。
- 圖層:
  - `08_BORDER_TOLERANCE` (白7 / 0.50mm): 圖框、標題欄、修改記錄欄 (本系統八大標準層第 8 層)
  - `UTV_CONTROLLER` (白7 / 0.35mm): 控制器本體幾何
  - `UTV_CONNECTOR` (青4 / 0.35mm): 接頭與端子
  - `DIM` (黃2 / 0.18mm): 尺寸標註
  - `TEXT` (白7): 文字與註記
  - `HID` (綠3 / HIDDEN): 隱藏線
  - `UTV_CENTER` (紅1 / CENTER): 中心線
  - `DEFPOINTS` (灰8 / 0.13mm): 輔助定位 (含圖面中心十字)
- 字型: `UTV_EN` (txt.shx)、`UTV_CN` (chineset.shx + gbcbig.shx 大字型，本機 AutoCAD 2021 已內含)。
- 標註樣式: `UTV_DIM` (文字高 3.5、箭頭 3.0、小數 1 位)。
- 線型: Continuous / CENTER / HIDDEN / PHANTOM。
- 圖框在模型空間以原圖同款方式繪製 (原圖即在模型空間畫 A3/A2 圖框)，座標原點在紙張左下角。

## 使用方式
1. 開啟 `.dwt` 模板另存新 DWG，或開啟 `.dwg` 複製一份後刪圖框區外我方輔助線 (DEFPOINTS 十字可刪)。
2. 以 `_-INSERT` / 複製貼上把控制器幾何貼入，貼上基點建議用原圖圖框左下角座標換算，保持 1:1 (mm)。
3. 填寫右下標題欄: 圖號 (UTV-XXXXX-XX 換成實際料號)、品名、材質、繪圖/校核/核准、日期、比例、數量。
4. 修改記錄欄在標題欄上方，逐版填 NO. / 日期 / 說明 / 簽名。
5. 出圖: 在 Layout 新增同尺寸紙張 (A3 420x297 或 A2 594x420，橫式)，以視埠涵蓋圖框 (10,10)-(W-10,H-10) 出圖；或直接在模型空間設定列印範圍為該圖框矩形列印/匯出 PDF。

## 注意
- 本板套為新建標準模板，圖框線條為向量重繪，未直接複製原圖舊圖框圖塊 (BORDER1/BORDER3/a3)，避免攜帶舊圖殘留圖元與未設單位問題。
- 原圖中文圖層名以 ANSI_950 保存，本盤點解析時部分中文字碼顯示異常，模板改用英文圖層名避免跨機亂碼。
- 9 張中的雙缸警報器另有同名 PDF 與差速控制器圖幅較大 (2.8MB，含大量 SPLINE)，屬原圖內容，本板套僅取其版式規格，不含電路內容。
