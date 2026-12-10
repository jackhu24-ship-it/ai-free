# -*- coding: utf-8 -*-
"""
PHANToM GRID :: PG-MOD-09-VIS 軌道 B 契約規格模組 (vis_spec.py)
法定雙簽：[ RATIFIED BY: 🎖️ COMMANDER JACK HU ✕ 👩‍💼 EXECUTIVE SECRETARY XIAOMI ]
"""
class TeleprompterContract:
    MIN_FPS = 60.0 # 60 FPS 零丟幀渲染門禁

    @staticmethod
    def validate_fps(fps: float) -> bool:
        return fps >= TeleprompterContract.MIN_FPS