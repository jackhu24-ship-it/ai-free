# PG-MOD-31-DYNAMIC-DIAGRAM 模組規格白皮書
> 互動式動態圖表生成引擎 ✕ 好萊塢級簡報自動化  
> 模組番號：`PG-MOD-31-DYNAMIC-DIAGRAM`

## 一、模組定位與戰略價值
將 AI Agent 輸出結構化資料（AST）實時合成為具備物理動畫、懸停互動與 2.5D 視覺效果的獨立 HTML5/SVG/CSS 互動圖表，支援 60 FPS 影片級導出與離線單檔執行。

## 二、六大圖表模板矩陣
1. `funnel`: 3D Isometric Funnel (立體漏斗轉化圖)
2. `sequence`: Animated Sequence (高光動態泳道時序圖)
3. `fishbone`: Dynamic Fishbone (因果魚骨動態圖)
4. `quadrant`: Interactive Quadrant (四象限決策矩陣圖)
5. `flowchart`: Animated Flowchart (流動粒子拓撲流程圖)
6. `pyramid`: 3D Maslow Pyramid (2.5D 等距階層金字塔)

## 三、四大硬門禁指標
- **Gate 1**: AST 節點數門禁（$1 \le N \le 60$）
- **Gate 2**: 常態渲染效能門禁（單幀 $\le 16.6\,\text{ms}$，保證 60 FPS）
- **Gate 3**: 負載過高動態阻尼（超載自動注入 $1.35\times$ 間距擴張與粒子降額）
- **Gate 4**: 2-Pass ZDR 清零（`0xAA -> 0x00`，實體殘留精確 $0.00\,\text{MB}$）與 WORM 審計簽收
