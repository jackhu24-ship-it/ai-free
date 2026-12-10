"""
具身物理擬真橋驗收測試：
1. 驗證 MuJoCo 物理加載與單步推進
2. 驗證 1,000 步物理推進之四元數守恆不變量 (||q|| = 1.0)
3. 驗證控制迴路極限耗時 (單步延遲遠低於 1.0ms 預算)
4. 驗證極限越界時的關節限位鉗位保護 (Safety Clamping)
"""

import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "02_SourceCode" / "track_b_core" / "gear2_embodied_world_model"))

pytest.importorskip("mujoco")
from embodied_physics_bridge import EmbodiedPhysicsBridge, ROBOT_MJCF_XML


@pytest.fixture
def bridge():
    return EmbodiedPhysicsBridge(ROBOT_MJCF_XML)


def test_bridge_initialization(bridge):
    """驗收物理模型基本拓撲與關節自由度"""
    assert bridge.model.nq == 3  # 3 個鉸鏈關節
    assert bridge.model.nv == 3
    assert bridge.step_count == 0
    assert np.allclose(bridge.current_quat, [[1.0, 0.0, 0.0, 0.0]])


def test_1000_steps_simulation_conservation(bridge):
    """連續推進 1,000 步 (相當於 1 秒真實物理時間)，驗收四元數幾何守恆不變量"""
    w = np.array([0.5, -0.3, 0.2], dtype=np.float32)
    latencies = []

    for _ in range(1000):
        telem = bridge.step(w, dt=0.001)
        latencies.append(telem.step_latency_us)
        # 四元數範數嚴格守恆 ||q|| == 1.0
        norm_q = np.linalg.norm(telem.quaternion)
        assert abs(norm_q - 1.0) < 1e-4

    # 驗證時間推進
    assert np.isclose(telem.sim_time_s, 1.0, atol=1e-3)
    assert bridge.step_count == 1000

    # 驗收單步延遲：99 分位延遲必須小於 1,000µs (1.0ms)
    p99_latency = np.percentile(latencies, 99)
    print(f"\n[Embodied Bridge] 1000 steps latency: p50={np.median(latencies):.2f}us, p99={p99_latency:.2f}us")
    assert p99_latency < 1000.0, f"單步延遲超過 1ms: {p99_latency}us"


def test_joint_limits_safety_clamping(bridge):
    """注入極端超速角速度，驗收安全鉗位 (Safety Clamping) 物理防禦"""
    extreme_w = np.array([100.0, 100.0, 100.0], dtype=np.float32)

    # 推動多次直到觸發鉗位
    clamped_any = False
    for _ in range(50):
        telem = bridge.step(extreme_w, dt=0.01)
        if telem.is_clamped:
            clamped_any = True
            break

    assert clamped_any, "極端運動未觸發關節限位鉗位保護！"
    # 確認關節未破框
    assert -np.pi <= telem.qpos[0] <= np.pi
    assert -np.pi / 2 <= telem.qpos[1] <= np.pi / 2
    assert -np.pi <= telem.qpos[2] <= np.pi


def test_bridge_reset(bridge):
    """驗收物理狀態重置"""
    bridge.step(np.array([1.0, 1.0, 1.0]), dt=0.01)
    assert bridge.step_count > 0
    bridge.reset()
    assert bridge.step_count == 0
    assert np.allclose(bridge.current_quat, [[1.0, 0.0, 0.0, 0.0]])
    assert np.allclose(bridge.data.qpos, 0.0)
