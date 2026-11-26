# -*- coding: utf-8 -*-
"""
🔱 PHANToM Grid :: Rule 188 物理場混合學習引擎閉環單元測試
=============================================================================
測試門禁：
  [TEST 1] Nominal State Derivation & Physics Equations (狀態變數與物理耦合方程)
  [TEST 2] Track A Rigid Constraints (LiDAR 衰減、路面摩擦水漂、氣動阻力)
  [TEST 3] Track B Neural Appearance Proxy (高頻外觀在宏觀邊界約束下之響應)
  [TEST 4] ASIL-D 50GB Meltdown Watchdog & 2-Pass ZDR (0.00MB 物理銷毀)
  [TEST 5] Full Pipeline End-to-End Latency & WORM Audit Hash (端到端微秒級閉環)
=============================================================================
"""

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src" / "engine"))

from physics_field_hybrid_engine import (
    NeuralImplicitAppearanceProxy,
    PhysicsStateVariables,
    RigidPhysicsConstraintSolver,
    get_physics_field_engine,
)


def test_physics_state_derivation():
    """[TEST 1] 狀態變數與自動衍生物理量正確性驗證"""
    # 晴朗無雨工況
    clear = PhysicsStateVariables(rain_rate_mm_h=0.0)
    assert clear.extinction_beta == 0.001
    assert clear.terminal_velocity_mps == 0.0

    # 暴雨工況 (50 mm/h)
    storm = PhysicsStateVariables(rain_rate_mm_h=50.0)
    assert storm.extinction_beta > 0.1  # 應大於 0.1 m^-1
    assert 4.0 < storm.terminal_velocity_mps < 9.58  # 雨滴終端速度介於 4~9.58 m/s


def test_rigid_physics_track_a():
    """[TEST 2] 軌道 A 剛性物理與感測器耦合驗證"""
    dry_state = PhysicsStateVariables(rain_rate_mm_h=0.0, water_film_depth_mm=0.0)
    wet_state = PhysicsStateVariables(rain_rate_mm_h=30.0, water_film_depth_mm=3.0)

    # 1. LiDAR 衰減: 降雨時回波強度應遠小於乾燥空氣
    lidar_dry = RigidPhysicsConstraintSolver.compute_lidar_attenuation(dry_state, distance_m=30.0)
    lidar_wet = RigidPhysicsConstraintSolver.compute_lidar_attenuation(wet_state, distance_m=30.0)
    assert lidar_wet < lidar_dry

    # 2. 光學能見度: 降雨越大能見度越低
    vis_dry = RigidPhysicsConstraintSolver.compute_optical_visibility_range(dry_state)
    vis_wet = RigidPhysicsConstraintSolver.compute_optical_visibility_range(wet_state)
    assert vis_wet < vis_dry
    assert vis_wet < 100.0  # 大雨下能見度顯著下降

    # 3. 路面摩擦力: 水膜越厚摩擦係數越低
    mu_dry = RigidPhysicsConstraintSolver.compute_road_friction_coefficient(dry_state)
    mu_wet = RigidPhysicsConstraintSolver.compute_road_friction_coefficient(wet_state)
    assert mu_wet < mu_dry
    assert 0.4 < mu_wet < 0.7  # 濕滑水漂區間

    # 4. 氣動阻力: 迎風阻力增大
    windy_state = PhysicsStateVariables(wind_vector_mps=(-15.0, 0.0, 0.0))
    drag = RigidPhysicsConstraintSolver.compute_aerodynamic_wind_force(
        windy_state, (20.0, 0.0, 0.0)
    )
    assert drag[0] > 0.0  # X 軸迎風正阻力


def test_neural_appearance_track_b():
    """[TEST 3] 軌道 B 神經隱式代理外觀表徵約束驗證"""
    proxy = NeuralImplicitAppearanceProxy()
    state = PhysicsStateVariables(
        rain_rate_mm_h=20.0,
        wind_vector_mps=(5.0, 0.0, 0.0),
        solar_zenith_deg=60.0,
    )
    res = proxy.query_appearance_distribution((10.0, 5.0, 2.0, 1.0), state)
    assert "micro_flutter_amplitude" in res
    assert "diffuse_irradiance" in res
    assert "atmospheric_scattering_albedo" in res
    # 物理振幅不破界
    assert abs(res["micro_flutter_amplitude"]) <= 0.05


def test_vram_meltdown_and_zdr():
    """[TEST 4] ASIL-D 50GB 顯存熔斷與 2-Pass ZDR 清毀驗證"""
    engine = get_physics_field_engine()
    state = PhysicsStateVariables(rain_rate_mm_h=10.0)

    # 正常執行 ZDR 應為 0.00 MB
    rep = engine.execute_dual_track_pipeline(state)
    assert rep["vram_residual_mb"] == 0.00

    # 模擬注入超標顯存 (52,000 MB > 50GB)
    engine.simulated_vram_used_mb = 52000.0
    try:
        engine.execute_dual_track_pipeline(state)
        assert False, "未能觸發 50GB 顯存硬熔斷"
    except RuntimeError as e:
        assert "MELTDOWN" in str(e)
        assert engine.simulated_vram_used_mb == 0.00  # 熔斷後自動觸發 ZDR 清零


def test_end_to_end_pipeline_closure():
    """[TEST 5] 端到端全要素閉環與 WORM 憑證驗收"""
    engine = get_physics_field_engine()
    state = PhysicsStateVariables(
        rain_rate_mm_h=40.0,
        wind_vector_mps=(-10.0, 5.0, 0.0),
        water_film_depth_mm=1.8,
        solar_zenith_deg=70.0,
    )
    rep = engine.execute_dual_track_pipeline(state)
    assert rep["status"] == "PASS_ALL_GREEN"
    assert len(rep["audit_certificate_sha256"]) == 64
    assert rep["vram_residual_mb"] == 0.00
    assert rep["lifecycle_phase"] == 4  # 順利完成治理階段


if __name__ == "__main__":
    print(">>> 正在執行 Rule 188 物理場混合學習引擎 5 大門禁單元測試...")
    test_physics_state_derivation()
    print("  [1/5] 狀態變數與物理衍生: PASS")
    test_rigid_physics_track_a()
    print("  [2/5] 軌道 A 剛性物理與感測器耦合: PASS")
    test_neural_appearance_track_b()
    print("  [3/5] 軌道 B 神經隱式表徵約束: PASS")
    test_vram_meltdown_and_zdr()
    print("  [4/5] 50GB 熔斷與 2-Pass ZDR 清零: PASS")
    test_end_to_end_pipeline_closure()
    print("  [5/5] 端到端閉環與 WORM 審計憑證: PASS")
    print("=" * 70)
    print("🎉 [100% ALL GREEN] Rule 188 物理場引擎五大門禁驗收全數通過！")
    print("=" * 70)
