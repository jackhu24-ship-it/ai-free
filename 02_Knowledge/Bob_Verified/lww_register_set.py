"""
==============================================================================
 ARCHITECTURE : PHANTOM GRID / BOB CORE REPO
 MODULE       : lww_register_set.py
 SIGNED BY    : Commander Jack (指揮所權威落款)
 SEAL TIME    : 2026-10-01 23:43:52 CST
 STATUS       : OFFICIALLY RELEASED & SEALED
 INTEGRITY    : SHA256:93046195e59ca124... [VERIFIED]
==============================================================================
"""

# -*- coding: utf-8 -*-
class LWWRegisterSet:
    def __init__(self):
        self._regs = {}
    def set_val(self, k, v, ts):
        self._regs[k] = (v, ts)
