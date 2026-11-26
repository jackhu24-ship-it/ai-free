# 裝備二子 SPEC：具身物理引擎與關節控制擬真橋 (gear2_embodied_world_model)

> 圖見 `mmd/`。對象：整合 MuJoCo (v3.13.0) 物理引擎與 Rust 四元數微內核，建立 1,000Hz (1ms) 極限實時物理控制迴路。

## 表一 規範與極限邊界
| 項目 | 規範標準 | 驗證方式 |
| :--- | :--- | :--- |
| 物理引擎 | MuJoCo 3.13.0 (純 CPU 運行，無 GPU 依賴) | mujoco.MjModel.from_xml_string |
| 機器人模型 | 具備 3-DOF / 6-DOF 關節鏈的 MJCF 機器人手腕模型 | mjcf_robot_model.xml |
| 控制迴路頻率 | 1,000 Hz (單步 dt = 0.001s / 1ms) | 物理時間精確推進 |
| 單步控制延遲 | 物理推進 + Rust 四元數姿態計算 < 100 µs (遠低於 1ms 預算) | time.perf_counter_ns 實測 |
| 幾何不變量 | 四元數範數誤差 |norm(q) - 1.0| < 1e-4 | 物理步驟累計校驗 |
| 安全保護 | 關節角度超出極限時自動觸發物理鉗位 (Safety Clamping) | 混沌極限角度注入 |
