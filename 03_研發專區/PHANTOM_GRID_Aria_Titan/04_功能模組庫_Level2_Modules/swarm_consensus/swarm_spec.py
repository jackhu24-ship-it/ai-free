# -*- coding: utf-8 -*-
"""
PHANToM GRID :: PG-MOD-07-SWARM 軌道 B 契約規格模組 (swarm_spec.py)
法定雙簽：[ RATIFIED BY: 🎖️ COMMANDER JACK HU ✕ 👩‍💼 EXECUTIVE SECRETARY XIAOMI ]
"""
class SwarmConsensusContract:
    MIN_SHADOWING_RATIO = 0.85 # 通訊遮蔽率門禁 > 85%

    @staticmethod
    def validate_shadowing(ratio: float) -> bool:
        return ratio >= SwarmConsensusContract.MIN_SHADOWING_RATIO