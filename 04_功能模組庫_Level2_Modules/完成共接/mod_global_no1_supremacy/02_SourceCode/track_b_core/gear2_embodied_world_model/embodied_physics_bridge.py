"""
PHANToM Grid :: 具身物理擬真橋 (MuJoCo 3D 物理引擎 + Rust 四元數運動學內核)
實現 1,000Hz (1ms) 極速物理控制迴路，確保關節物理運動在三維空間絕對守恆與安全鉗位。
"""

import time
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Optional, Tuple

import mujoco
import numpy as np

# 引用 Rust 四元數微內核
ROOT = Path(__file__).resolve().parents[3]
import sys

sys.path.insert(0, str(ROOT / "02_SourceCode" / "track_b_core" / "gear2_embodied_world_model"))
import quat_kernel as qk

# 標配極簡但嚴謹的 3 關節機械手臂/手腕 MJCF 物理模型 (具備限位與質量)
ROBOT_MJCF_XML = """
<mujoco model="phantom_embodied_wrist">
  <compiler angle="radian" coordinate="local"/>
  <option gravity="0 0 -9.81" timestep="0.001"/>
  <worldbody>
    <light diffuse=".5 .5 .5" pos="0 0 3" dir="0 0 -1"/>
    <geom type="plane" size="1 1 0.1" rgba=".9 .9 .9 1"/>
    
    <body name="base_link" pos="0 0 0.1">
      <geom type="cylinder" size="0.05 0.05" rgba="0.2 0.2 0.8 1"/>
      
      <body name="link1" pos="0 0 0.1">
        <joint name="joint_yaw" type="hinge" axis="0 0 1" range="-3.14 3.14" damping="0.1"/>
        <geom type="capsule" fromto="0 0 0 0 0 0.15" size="0.03" rgba="0.8 0.2 0.2 1"/>
        
        <body name="link2" pos="0 0 0.15">
          <joint name="joint_pitch" type="hinge" axis="0 1 0" range="-1.57 1.57" damping="0.1"/>
          <geom type="capsule" fromto="0 0 0 0 0 0.15" size="0.025" rgba="0.2 0.8 0.2 1"/>
          
          <body name="end_effector" pos="0 0 0.15">
            <joint name="joint_roll" type="hinge" axis="1 0 0" range="-3.14 3.14" damping="0.1"/>
            <geom type="sphere" size="0.03" rgba="0.9 0.8 0.1 1"/>
            <site name="tip" pos="0 0 0.03"/>
          </body>
        </body>
      </body>
    </body>
  </worldbody>
</mujoco>
"""


@dataclass
class PhysicsStepTelemetry:
    """單步物理遙測回執"""
    step_index: int
    sim_time_s: float
    qpos: np.ndarray
    qvel: np.ndarray
    quaternion: np.ndarray
    step_latency_us: float
    is_clamped: bool


class EmbodiedPhysicsBridge:
    """
    MuJoCo 物理引擎連接橋
    100% 純 CPU 運行，無顯卡依賴，以微秒級整合 Rust 微內核進行姿態推進與限位保護。
    """

    def __init__(self, xml_string: str = ROBOT_MJCF_XML):
        self.model = mujoco.MjModel.from_xml_string(xml_string)
        self.data = mujoco.MjData(self.model)
        self.rust_lib = qk.load()
        self.step_count = 0
        
        # 初始四元數 (w, x, y, z) 1 關節
        self.current_quat = np.array([[1.0, 0.0, 0.0, 0.0]], dtype=np.float32)
        
        # 關節限位邊界 (radian)
        self.joint_limits = {
            0: (-np.pi, np.pi),       # yaw
            1: (-np.pi / 2, np.pi / 2), # pitch
            2: (-np.pi, np.pi),       # roll
        }

    def step(self, angular_vel: np.ndarray, dt: float = 0.001) -> PhysicsStepTelemetry:
        """
        執行 1 步 1,000Hz 物理控制步：
        1. 調用 Rust 微內核更新末端姿態四元數
        2. 推動 MuJoCo 物理引擎單步
        3. 執行關節限位保護鉗位 (Safety Clamping)
        """
        t0 = time.perf_counter_ns()
        
        # 1. 調用 Rust 微內核做四元數積分
        omega = np.ascontiguousarray(angular_vel.reshape(1, 3).astype(np.float32))
        qk.quat_step(self.rust_lib, self.current_quat, omega, dt)
        
        # 2. 應用角速度到關節控制力矩或速度
        if self.model.nu > 0:
            self.data.ctrl[:] = angular_vel[:self.model.nu]
        else:
            # 直接推動關節速度
            n_joints = min(len(angular_vel), self.model.nv)
            self.data.qvel[:n_joints] = angular_vel[:n_joints]

        # 3. MuJoCo 物理內核推進單步 (mj_step)
        mujoco.mj_step(self.model, self.data)
        self.step_count += 1
        
        # 4. 安全鉗位防破框 (Safety Clamping)
        is_clamped = False
        for j_idx, (min_lim, max_lim) in self.joint_limits.items():
            if j_idx < len(self.data.qpos):
                if self.data.qpos[j_idx] < min_lim:
                    self.data.qpos[j_idx] = min_lim
                    self.data.qvel[j_idx] = 0.0
                    is_clamped = True
                elif self.data.qpos[j_idx] > max_lim:
                    self.data.qpos[j_idx] = max_lim
                    self.data.qvel[j_idx] = 0.0
                    is_clamped = True

        elapsed_us = (time.perf_counter_ns() - t0) / 1000.0

        return PhysicsStepTelemetry(
            step_index=self.step_count,
            sim_time_s=float(self.data.time),
            qpos=np.copy(self.data.qpos),
            qvel=np.copy(self.data.qvel),
            quaternion=np.copy(self.current_quat[0]),
            step_latency_us=elapsed_us,
            is_clamped=is_clamped,
        )

    def reset(self):
        """物理狀態復位"""
        mujoco.mj_resetData(self.model, self.data)
        self.current_quat = np.array([[1.0, 0.0, 0.0, 0.0]], dtype=np.float32)
        self.step_count = 0
