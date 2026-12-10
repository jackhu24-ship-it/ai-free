# TASK-013: PHANTOM GRID :: 3D NEURAL TWIN VISUALIZER (純向量 3D 空間神經渲染儀)

**任務編號**：`TASK-PG-2026-013`（第 09 把）  
**分派對象**：特戰工兵 Bob (C:\ibm-bob\01_WORKSPACE)  
**最高指揮官指導**：「打造出來多是 PHANTOM GRID」——打破 Unity/Unreal 肥大依賴，純數學求解 3D 等角透視矩陣與雷達點雲向量拓撲！

---

## 1. 核心規格
1. **3D 仿射變換與等角透視投影矩陣引擎**：4x4 矩陣純原生運算，零外部依賴。
2. **雷達點雲 (LiDAR) 與 3D 邊界包絡盒拓撲生成器**：自動生成前方多目標 3D 幾何立方體與地面雷達反射網格。
3. **高精度純向量 3D 等角透視圖直出**：`pointcloud_isometric_3d.svg`。
4. **CLI 指令**：`pg-vision render`, `pg-vision project`, `pg-vision pointcloud`, `pg-vision info`。
5. **代碼與測試**：`phantom_grid_vision.py` ＋ `test_phantom_grid_vision.py`，100% PASS。

---
**發布節點**：PHANTOM GRID Command HQ ✕ 小米海關  
