# TASK-022: PHANTOM GRID :: DETERMINISTIC TOOL CORE (零幻覺自主智能體確定性工具調用內核)

**任務編號**：`TASK-PG-2026-022`（第 18 把）  
**分派對象**：特戰工兵 Bob (C:\ibm-bob\01_WORKSPACE)  
**最高指揮官指導**：「打造出來多是 PHANTOM GRID」——打破大模型隨機幻覺，建立強型別確定性工具調用狀態機與語法沙盒！

---

## 1. 核心規格
1. **確定性工具調用狀態機 (Deterministic FSM)**：強型別 JSON Schema 參數校驗，非法型別 0.05ms 熔斷。
2. **幻覺與越權操作沙盒攔截器 (Tool Guard)**：阻止未註冊函式調用、遞迴死循環與路徑遍歷。
3. **純向量 Agent 工具調用時序時延圖直出**：`agent_tool_execution_timeline.svg`。
4. **CLI 指令**：`pg-agent register`, `pg-agent execute`, `pg-agent verify`, `pg-agent info`。
5. **代碼與測試**：`phantom_grid_agent.py` ＋ `test_phantom_grid_agent.py`，100% PASS。

---
**發布節點**：PHANTOM GRID Command HQ ✕ 小米海關  
