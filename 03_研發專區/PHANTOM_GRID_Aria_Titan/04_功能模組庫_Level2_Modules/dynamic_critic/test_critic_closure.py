# -*- coding: utf-8 -*-
import sys, os, time
sys.path.insert(0, os.path.dirname(__file__))
from critic_spec import CriticState, CriticFrame
from critic_runner import DynamicPhysicsCritic

def test_critic_closures():
    print("=" * 80)
    print("🛡️ PG-MOD-04-CRITIC :: Step 3 三大閉環自動化驗證啟動")
    print("=" * 80)

    critic = DynamicPhysicsCritic()
    critic.cold_start()

    # 閉環一：標稱平滑收斂
    f1 = CriticFrame(101, torque_nm=35.0, acc_mps2=3.0, geodesic_residual=0.03, timestamp_ns=time.time_ns())
    t1 = critic.evaluate_frame(f1)
    assert t1.e_stop_active is False and t1.damping_factor == 1.0
    print("[*] 閉環一 (標稱平滑收斂與動力學合規) : PASS [✔]")

    # 閉環二：測地曲率突波 1.35x 剛性阻尼自癒
    f2_jitter = CriticFrame(102, torque_nm=40.0, acc_mps2=4.0, geodesic_residual=0.12, timestamp_ns=time.time_ns())
    t2_j = critic.evaluate_frame(f2_jitter)
    assert t2_j.damping_factor == 1.35 and t2_j.e_stop_active is False
    f2_healed = CriticFrame(103, torque_nm=38.0, acc_mps2=3.5, geodesic_residual=0.04, timestamp_ns=time.time_ns())
    t2_h = critic.evaluate_frame(f2_healed)
    assert t2_h.damping_factor == 1.0
    print("[*] 閉環二 (幾何突波 1.35x 剛性阻尼自癒狀態機) : PASS [✔]")

    # 閉環三：扭矩超載 85Nm 硬熔斷抱閘與 ZDR 0 殘留
    f3 = CriticFrame(104, torque_nm=92.0, acc_mps2=3.0, geodesic_residual=0.02, timestamp_ns=time.time_ns())
    t3 = critic.evaluate_frame(f3)
    assert t3.state == CriticState.EMERGENCY_TRIPPED and t3.e_stop_active is True
    assert t3.zdr_residual_mb == 0.00
    print("[*] 閉環三 (扭矩超載 85Nm FTTI 熔斷抱閘 / ZDR 0.00MB) : PASS [✔]")

    print("=" * 80)
    print("✔ [ ALL 3 CLOSURES 100% PASS ] 動態物理 Critic 三大閉環全部合格通關！")
    print("=" * 80)

if __name__ == "__main__":
    test_critic_closures()