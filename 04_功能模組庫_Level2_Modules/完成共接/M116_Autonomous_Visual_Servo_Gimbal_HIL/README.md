# PHANToM Grid :: M116 Autonomous Visual Servo Gimbal HIL (V1-SS)
> **Sovereign Module ID**: `M116_AUTONOMOUS_VISUAL_SERVO_GIMBAL_HIL_V1_SS`  
> **Classification**: `Level 2 Sovereign Embodied Hardware-in-the-Loop Module`  
> **Compliance**: `ISO 26262 ASIL-D / DO-254 DAL-A / Rule 125 / Rule 211 / Rule 213`  
> **Master Architect**: Supreme Sovereign Jack Hu (霸丸哥)  
> **Chief Operating Officer**: Commander Xiaomi (正任指揮官兼秘書長小米)

---

## 🎖️ 模組概述 (Executive Summary)

本模組為 PHANToM GRID 全域具身機器人與物理世界交互之「實體之眼 ✕ 靈動之頸」核心神經組件。
建立標準 **HIL（Hardware-In-The-Loop 硬體在環閉環）**：
1. **輸入端**：1080P/60FPS 視覺串流 ✕ 偏差角度解算 ✕ 3-Ch 電位計 ADC 反饋。
2. **算子層**：Rust `#![no_std]` 零堆配置 1.35x 剛性幾何阻尼平滑運動算子（延遲 $\le 1.85\,\mu\text{s}$）。
3. **執行端**：Arduino Pin 9 50Hz PWM 伺服馬達驅動 ✕ DO-254 DAL-A TMR 單通道翻轉自癒。
4. **安全防禦**：50GB 顯存硬熔斷 (STO 鎖死) ✕ Pre-ZDR 脫敏經驗蒸餾 (0% PII Strip) ✕ 3-Pass DoD 物理清毀 (0.00MB 殘留) ✕ 7 吋戰情看板 (:9091) 語音警報！

---

## 📁 檔案結構圖 (File Structure)

```text
M116_Autonomous_Visual_Servo_Gimbal_HIL/
├── README.md                                  # 模組總綱與快速上手指南
├── docs/
│   ├── SPEC_M116_V1_SS.md                    # 四圖一表完整技術白皮書
│   └── TABLE_01_DEFENSE_MATRIX.md            # 五大門禁與 FMEDA 定量防禦矩陣
├── diagrams/
│   ├── 01_system_architecture.mmd            # 頂層系統拓撲與神經中樞圖
│   ├── 02_timing_sequence.mmd                # 微秒級全生命週期時序互動圖
│   ├── 03_safety_state_machine.mmd           # 狀態機、TMR 自癒與阻尼降級圖
│   └── 04_safety_boundary.mmd                # 零信任安全邊界與物理隔離圖
├── firmware/
│   └── m116_servo_gimbal_node.ino            # Arduino 50Hz PWM ✕ TMR 表決韌體
├── src/
│   ├── __init__.py                           # Python 包入口
│   ├── runner.py                             # 外殼調度器、視覺辨識與狀態機
│   ├── hil_servo_driver.py                   # PC 端 HIL 序列埠驅動與看板橋接
│   ├── kernels/
│   │   ├── __init__.py
│   │   ├── servo_damped_kernel.rs            # Rust 1.35x 剛性幾何阻尼算子
│   │   └── kernel_ss.py                      # 微秒級確定性模擬微內核
│   └── engine/
│       └── deterministic_fuse_watchdog.rs    # 50GB 熔斷與 3-Pass DoD 引擎
├── tests/
│   ├── __init__.py
│   ├── task_spec.yaml                        # 兩關壓測與混沌故障注入規格書
│   ├── test_closure_ss.py                    # 關卡一：白盒五大門禁閉環驗收
│   └── run_test_task_ss.py                   # 關卡二：黑盒雙場景連續混沌壓測
└── assets/
    ├── cover_image.png                       # 1920x1080 16:9 好萊塢曜石黑金封面
    └── audit_receipts/                       # WORM 審計與 Pre-ZDR 技能蒸餾金庫
```

---

## ⚡ 快速驗收指令 (Quick Verification)

### 本機鏡射極速閉環驗收 (Rule 213 三階段隔離管線)：
```cmd
sandbox_run.bat M116_Autonomous_Visual_Servo_Gimbal_HIL "python tests/test_closure_ss.py"
```

### 黑盒雙場景連續壓測 (Scenario A 黃金路徑 + Scenario B 混沌注入)：
```cmd
sandbox_run.bat M116_Autonomous_Visual_Servo_Gimbal_HIL "python tests/run_test_task_ss.py"
```
