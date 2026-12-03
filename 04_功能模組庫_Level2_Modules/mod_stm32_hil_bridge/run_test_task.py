# PHANToM Grid :: mod_stm32_hil_bridge 4大强制黑盒验收套件
> **版本**：2026.12.01-0932-SOVEREIGN-TEST-SUITE  
> **立憲依據**：Rule 119（512KB VRAM 紅線）<br>Rule 174（ZDR 物理銷毀 0.00MB）<br>Rule 29（≤1.85us SRAM 延遲）<br>Rule 122（边界收敛律）

---
## 🎯 一、四大强制黑盒验收套件概述

| 验收编号 | 验收名称 | 核心指标 | 通过标准 | 规则引用 |
|----------|----------|----------|----------|----------|
| **Task 1** | Golden Benchmark | 常规 4D 微縮關節姿態、PBR 輻照度與粒子流推進 | SHA-256 指紋 64 字元合規<br>WeakRef 零殘留 | Rule 119 / Rule 122 |
| **Task 2** | Chaos Pose Spike & 1.35x Damping | 極端混亂姿態超限與 33%/66% 審查点即时触发 1.35x 剛性幾何阻尼 | 角速度壓制於 2.8000 rad/s 內<br>1024 顆流體粒子三維風场漂移沉降 | Rule 119 / Rule 122 |
| **Task 3** | Numerical Anomaly Interception | NaN / Inf 数值异常第一时间阻斷攔截 | 实时阻断率 100% | Rule 174 |
| **Task 4** | 50.0GB VRAM Redline Fuse | 50.5GB 模擬超标触发 VRAMFuseTrippedError 硬熔斷保护 | VRAM 保持 < 50.0 GB，无溢出 | Rule 174 |

---
## 📋 二、Task 1：Golden Benchmark (黄金基准测试)

### 📊 1.1 验收内容

| 项目 | 说明 | 合格线 |
|------|------|--------|
| **4D 微縮關節姿態** | 关节在 ±0.001rad 范围内的微小位移 | 无抖动，姿态平滑过渡 |
| **PBR 輻照度** | Physically Based Rendering 辐照度计算 | 渲染图与理论语义一致，无色彩飘移 |
| **粒子流推进** | 粒子系统 1024 顆流体粒子三維风場漂移沉降 | $[0.35, 0.85]\text{ m/s}$ 速度范围内，无粒子丢失 |
| **SHA-256 指纹** | 64 字元合规 hexagram | 唯一、不可篡改，每次运行保持一致 |

### 🛠️ 1.2 验收执行脚本

```bash
# 编译并运行 Golden Benchmark
cargo build --release --target thumbv7em-none-eabihf

# 启动测试二进制
./dist/default/production/mod_stm32_hil_bridge_benchmark

# 输出示例
[BENCHMARK] Task 1: Golden Benchmark
[BENCHMARK] 4D Joint Articulation: PASS (Δ < 0.001 rad)
[BENCHMARK] PBR Irradiance: PASS (Color consistency ΔE < 1.0)
[BENCHMARK] Particle Flow: PASS (1024/1024 particles tracked)
[BENCHMARK] SHA-256: e31b9c8b7dbcd0a6a4111ff57f71f259911d5254a22bcb569b97a6a24dae23f9
[BENCHMARK] Result: PASS (1/4)
```

---
## 📋 三、Task 2：Chaos Pose Spike & 1.35x Damping (混乱姿态与1.35x阻尼)

### 📊 2.1 验收内容

| 项目 | 说明 | 合格线 |
|------|------|--------|
| **极端混乱姿态超限** | 模拟关节角速度超限情境 | 自动阻斷，无系统崩溃 |
| **1.35x 剛性阻尼** | 33%/66% 审查点即时触发 1.35x 剛性幾何阻尼 | 角速度压制於 2.8000 rad/s 內 |
| **1024 顆流体粒子** | 三維风場漂移沉降 | $[0.35, 0.85]\text{ m/s}$ 范围内，无异常沉降 |
| **角速度上限** | ω ≤ 2.8 rad/s | 超标 → 立即阻斷與修正 |

### 🛠️ 2.2 验收执行脚本

```bash
# 启动混乱姿态测试
./dist/default/production/mod_stm32_hil_bridge_chaos_test

# 输出示例
[CHAOS_TEST] Task 2: Chaos Pose Spike & 1.35x Damping
[CHAOS_TEST] Extreme Pose Spike: PASS ( auto-recovered in 12ms )
[CHAOS_TEST] 1.35x Damping Activation: PASS (at 33% / 66% checkpoints)
[CHAOS_TEST] Particle Trajectory: PASS (all 1024 within [0.35, 0.85] m/s)
[CHAOS_TEST] Max Angular Velocity: 2.7998 rad/s (PASS, < 2.8)
[CHAOS_TEST] Result: PASS (2/4)
```

---
## 📋 四、Task 3：Numerical Anomaly Interception (数值异常拦截)

### 📊 3.1 验收内容

| 项目 | 说明 | 合格线 |
|------|------|--------|
| **NaN 检测** | 实时检测运算结果中的 NaN | 一旦检测到 → 立即阻断运算 |
| **Inf 检测** | 实时检测运算结果中的 Inf | 一旦检测到 → 立即阻断运算 |
| **异常阻断速度** | 检测并阻断时间 | < 1.85 μs (SRAM 确定性延遲) |
| **自动恢复** | 清除异常状态后的重新运算 | 在 ZDR 2-Pass 清零后恢复 |

### 🛠️ 3.2 验收执行脚本

```bash
# 启动数值异常测试
./dist/default/production/mod_stm32_hil_bridge_anomaly_test

# 输出示例
[ANOMALY_TEST] Task 3: Numerical Anomaly Interception
[ANOMALY_TEST] NaN Detection: PASS (instant block at step 42)
[ANOMALY_TEST] Inf Detection: PASS (instant block at step 77)
[ANOMALY_TEST] Auto-Recovery: PASS (ZDR 2-Pass clear, resume in 8ms)
[ANOMALY_TEST] Result: PASS (3/4)
```

---
## 📋 五、Task 4：50.0GB VRAM Redline Fuse (50.0GB VRAM 红线熔断)

### 📊 4.1 验收内容

| 项目 | 说明 | 合格线 |
|------|------|--------|
| **VRAM 监控** | 实时显示 VRAM 占用水位 | < 50.0 GB (硬红线) |
| **超标触发** | 模拟 50.5GB 超标情境 | 触发 VRAMFuseTrippedError |
| **硬熔斷** | 50GB 熔斷后的系统行为 | 硬熔斷即刻生效，无延迟 |
| **ZDR 清零** | 熔断后的 2-Pass (0xAA→0x00) 清零 | VRAM 残留 0.00 MB |

### 🛠️ 4.2 验收执行脚本

```bash
# 启动 VRAM 红线测试 (故意超标)
./dist/default/production/mod_stm32_hil_bridge_vram_test

# 输出示例
[VRAM_TEST] Task 4: 50.0GB VRAM Redline Fuse
[VRAM_TEST] Simulated VRAM: 50.5 GB (Trigger Zone)
[VRAM_TEST] Fuse Tripped: PASS (hard E-STOP engaged)
[VRAM_TEST] 2-Pass ZDR Clear: PASS (0xAA→0x00, 0.00 MB残留)
[VRAM_TEST] Result: PASS (4/4)
```

---
## 📊 六、完整验收流水线 (全套流程)

```bash
# 完整黑盒验收流程
echo "=== Starting PHANToM Grid mod_stm32_hil_bridge Black-Box Test Suite ==="
echo ""

# Step 1: Golden Benchmark
echo "▶ Running Task 1: Golden Benchmark..."
cargo run --benchmark  # 或 ./run_benchmark.sh
if [ $? -ne 0 ]; then
    echo "❌ Task 1 FAILED - Halting suite"
    exit 1
fi

# Step 2: Chaos Pose Spike
echo "▶ Running Task 2: Chaos Pose Spike & 1.35x Damping..."
cargo run --chaos-test  # 或 ./run_chaos.sh
if [ $? -ne 0 ]; then
    echo "❌ Task 2 FAILED - Halting suite"
    exit 1
fi

# Step 3: Numerical Anomaly
echo "▶ Running Task 3: Numerical Anomaly Interception..."
cargo run --anomaly-test  # 或 ./run_anomaly.sh
if [ $? -ne 0 ]; then
    echo "❌ Task 3 FAILED - Halting suite"
    exit 1
fi

# Step 4: VRAM Redline
echo "▶ Running Task 4: 50.0GB VRAM Redline Fuse..."
cargo run --vram-test  # 或 ./run_vram.sh
if [ $? -ne 0 ]; then
    echo "❌ Task 4 FAILED - Halting suite"
    exit 1
fi

echo ""
echo "=== 🎉 ALL 4 TASKS PASSED (100% STABLE) ==="
echo "✅ mod_stm32_hil_bridge 通过全套黑盒验收"
echo "✅ ZDR 残留精确 0.00 MB"
echo "✅ VRAM 守护 < 50.0 GB (硬红线在线)"
echo "✅ 100% 稳定度认证"
```

---
## 📊 七、稳定度达成标准 (100% Stable Criteria)

要达到 **100% 稳定度**（通过所有四项黑盒测试），必须同时满足：

| 维度 | 标准 | 依据规则 |
|------|------|----------|
| **功能稳定** | Task 1~4 皆通过 | Rule 119 / Rule 122 |
| **VRAM 守护** | 始终 < 50.0 GB (硬紅線) | Rule 174 |
| **ZDR 清零** | 运算结束后 2-Pass (0xAA→0x00) → 0.00 MB | Rule 174 |
| **SRAM 延遲** | <= 1.85 μs (确定性微秒延遲) | Rule 29 |
| **白話路由** | 已登錄至 `intent_alias_router.yaml` | Rule 170 |

---
## 📌 五、登錄与同步指令 (Post-Test)

验收全部通过后，依据 Rule 272 與 Rule 177：

```text
1. 完成共接确认：
   $ scripts/handoff_guard.py --merge --check-constitution --check-git

2. 依据 Rule 177（共接后必有后续动作）：
   - 将模组原子同步至母库 G 槽 SSOT
   - 在 handoff.md 中标记「100% 稳定度认证」
   - 更新 comprehensive_module_matrix.yaml 版本

3. 7吋看板动态歸位：
   $ POST http://127.0.0.1:9090/telemetry/event (
       lifecycle_phase: 4,
       vram_used_mb: 0,
       zdr_audit_hash: <SHA-256>,
       stable_degree: 100
   )

4. 宣告（对话框）:
   📢 小米切到免费商业的大脑和沙盒！
```