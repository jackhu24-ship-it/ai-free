# -*- coding: utf-8 -*-
import sys, os, time
sys.path.insert(0, os.path.dirname(__file__))
from swarm_spec import SwarmState, SwarmProposal
from swarm_runner import DistributedSwarmConsensus

def test_swarm_closures():
    print("=" * 80)
    print("🛡️ PG-MOD-07-SWARM :: Step 3 三大閉環自動化驗證啟動")
    print("=" * 80)

    swarm = DistributedSwarmConsensus()
    swarm.cold_start()

    # 閉環一：標稱 BFT Quorum 達成與極速結算
    p1 = SwarmProposal("prop_101", "leader_0", total_nodes=4, votes_granted=3, is_signature_valid=True, payload_data={"pose_x": 1.2}, timestamp_ns=time.time_ns())
    t1 = swarm.process_proposal(p1)
    assert t1.quorum_achieved is True and t1.e_stop_active is False
    assert t1.damping_factor == 1.0
    print("[*] 閉環一 (標稱 BFT Quorum 75% 達成與原子交付結算) : PASS [✔]")

    # 閉環二：偽造簽名攻擊沙盒防禦攔截
    p2_bad = SwarmProposal("prop_102", "byzantine_node", total_nodes=4, votes_granted=4, is_signature_valid=False, payload_data={}, timestamp_ns=time.time_ns())
    t2 = swarm.process_proposal(p2_bad)
    assert t2.state == SwarmState.EMERGENCY_TRIPPED and t2.e_stop_active is True
    print("[*] 閉環二 (偽造簽名攻擊攔截與 E-STOP 抱閘) : PASS [✔]")

    # 閉環三：投票率未達標 (<67%) 熔斷保護與 ZDR 0 殘留
    p3_fail = SwarmProposal("prop_103", "leader_0", total_nodes=4, votes_granted=2, is_signature_valid=True, payload_data={}, timestamp_ns=time.time_ns()) # 50% < 67%
    t3 = swarm.process_proposal(p3_fail)
    assert t3.state == SwarmState.EMERGENCY_TRIPPED and t3.quorum_achieved is False
    assert t3.zdr_residual_mb == 0.00
    print("[*] 閉環三 (Quorum 投票未達標 50% 熔斷 / ZDR 0.00MB) : PASS [✔]")

    print("=" * 80)
    print("✔ [ ALL 3 CLOSURES 100% PASS ] 叢集共識三大閉環全部合格通關！")
    print("=" * 80)

if __name__ == "__main__":
    test_swarm_closures()