# -*- coding: utf-8 -*-
"""
PHANToM GRID :: PG-MOD-SUB-TWIN-DYNO
Dyno Math & Dynamic Constraint Kernel
Deterministic, microsecond-grade physics equations.
"""
from dataclasses import dataclass
from typing import Dict, Any, Tuple
import math

@dataclass
class DynoPhysicsInput:
    stgca_residual: float      # e in [0.0, 1.0]
    wind_speed: float          # m/s
    cross_wind: float          # m/s
    friction_mu: float         # Road friction [0.05, 1.0]
    chassis_danger: float      # Danger weight [0.0, 1.0]
    opt_extinction: float      # Optical extinction [0.0, 1.0]
    emp_noise_ka: float        # Lightning EMP in kA

@dataclass
class DynoSimulationResult:
    wheel_speeds_rpm: Tuple[float, float, float, float]  # FL, FR, RL, RR
    slip_ratio: float
    lateral_accel_g: float
    damping_active: bool
    damping_multiplier: float
    escape_override_required: bool
    target_velocity_kmh: float

class DynoMathKernel:
    """Microsecond-grade physics solver for multi-physics vehicle dyno."""
    
    @staticmethod
    def solve_dynamics(params: DynoPhysicsInput, base_target_speed_kmh: float = 80.0) -> DynoSimulationResult:
        # 1. Check boundary conditions
        damping_active = False
        damping_mult = 1.0
        escape_required = False
        
        # Rule: Friction < 0.20 (Ice/Mud) or Crosswind > 55 m/s or Residual > 0.25 triggers 1.35x damping
        if params.friction_mu < 0.20 or params.cross_wind > 55.0 or params.stgca_residual > 0.25:
            damping_active = True
            damping_mult = 1.35
            
        # Severe anomaly requires immediate escape brake
        if params.stgca_residual > 0.40 or params.friction_mu < 0.12 or params.cross_wind > 70.0:
            escape_required = True

        # 2. Velocity scaling with damping
        if escape_required:
            target_velocity = 0.0 # Hard emergency brake
        elif damping_active:
            target_velocity = max(15.0, base_target_speed_kmh / damping_mult)
        else:
            target_velocity = base_target_speed_kmh

        # 3. Wheel speed calculation (assuming standard 0.32m rolling radius)
        # speed in m/s = target_velocity / 3.6
        wheel_radius_m = 0.32
        circumference = 2.0 * math.pi * wheel_radius_m
        target_v_ms = target_velocity / 3.6
        nominal_rpm = (target_v_ms / circumference) * 60.0
        
        # Calculate slip based on mu
        # Low friction causes higher slip
        slip = max(0.01, min(0.95, (1.0 - params.friction_mu) * 0.4))
        
        # Crosswind lateral acceleration estimate
        lateral_accel = (params.cross_wind ** 1.5) * 0.003
        if damping_active:
            lateral_accel /= damping_mult

        # Four wheel speeds (FL, FR, RL, RR)
        fl = nominal_rpm * (1.0 + slip * 0.1)
        fr = nominal_rpm * (1.0 - slip * 0.05)
        rl = nominal_rpm * (1.0 + slip * 0.15)
        rr = nominal_rpm * (1.0 - slip * 0.1)

        return DynoSimulationResult(
            wheel_speeds_rpm=(round(fl, 2), round(fr, 2), round(rl, 2), round(rr, 2)),
            slip_ratio=round(slip, 4),
            lateral_accel_g=round(lateral_accel, 4),
            damping_active=damping_active,
            damping_multiplier=damping_mult,
            escape_override_required=escape_required,
            target_velocity_kmh=round(target_velocity, 2)
        )
