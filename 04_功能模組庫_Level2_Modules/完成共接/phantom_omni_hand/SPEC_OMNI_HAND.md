# 🦾 Level 2 通用共接模組 :: 萬能操控之手 (PG-MOD-OMNI-HAND-01)
> **模組層級**：`Level 2 Common Module`  
> **研發母體**：`03_研發專區/PHANTOM_GRID_Omni_Hand/`  
> **白皮書主檔**：`03_研發專區/PHANTOM_GRID_Omni_Hand/01_Specs/SPEC_OMNI_HAND_MASTER.md`  
> **全域大總表代號**：`MOD-OMNI-HAND-01`

---

## 🎯 一、模組定位與共接職能

本模組為 PHANToM Grid 全軍現役 26 員將士之「通用雙手實體化操控接口」，任何賽事工程、中樞狀態機或研究模組，均可直接透過 `02_模組專區_Level2_CommonModules/phantom_omni_hand` 一行引入實體操控能力：

```python
from phantom_omni_hand import get_agent_hand

# 獲取小開或任意 Agent 的實體之手
hand = get_agent_hand("XiaoKai")
result = hand.operate(app_name="blender", task_intent="執行場景照明與渲染")
```

---

## 🛡️ 二、四大多模態通道與安全邊界

1. **L1 Native Direct**：Maya commandPort (<1ms), Blender bpy, AutoCAD COM (DXF/LISP)
2. **L2 FastMCP**：Cinema 4K, Docker MCP, Playwright MCP
3. **L3 Headless CLI**：FFmpeg, Git, OS Subprocess, Curl
4. **L4 Vision Fallback**：OS-World 座標標註點擊與視覺自癒
5. **安全熔斷**：顯存 >= 50.0GB 立即阻斷；ZDR 物理雙重置零 (`0xAA -> 0x00`) 殘留強制 0.00 MB。
