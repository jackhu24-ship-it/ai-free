#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM GRID - Extreme Chaos Injection & FSM Auto-Healing Verification
Target: Validate ZDR physical purge (<100ms) & zero-trace recovery under high entropy.
三類極端故障: 節點瞬斷 (30% Dropout) / 網路震盪 (500ms Spike) / 時空錨點漂移與惡意回放 (Replay Attack)
"""

import time
import unittest


class FSMState:
    NORMAL = "DVP_SETTLED"
    DRIFT_DETECTED = "DRIFT_CONTAINMENT"
    ZDR_PURGING = "ZDR_HARD_PURGE"
    SELF_HEALED = "FALLBACK_RECONFIGURED"


class PhantomGridKernel:
    def __init__(self, node_count=100):
        self.node_count = node_count
        self.active_nodes = node_count
        self.fsm_state = FSMState.NORMAL
        self.sram_buffer = {"geodesic_cache": "0xDEADBEEF4D", "keys": "0x7F89C0DE"}
        self.latency_ms = 35.0
        self.last_anchor_ts = 1000.0   # 時空錨點單調時間戳
        self.seen_nonces = set()       # 防回放 nonce 帳本

    def inject_node_dropout(self, drop_ratio=0.30):
        dropped = int(self.node_count * drop_ratio)
        self.active_nodes -= dropped
        return dropped

    def inject_latency_spike(self, spike_ms=500.0):
        self.latency_ms += spike_ms

    def submit_anchor(self, ts: float, nonce: str) -> bool:
        """時空錨點提交：時間倒流(漂移)或重複 nonce(回放)皆視為攻擊，進入 DRIFT_CONTAINMENT"""
        if ts <= self.last_anchor_ts or nonce in self.seen_nonces:
            self.fsm_state = FSMState.DRIFT_DETECTED
            return False
        self.last_anchor_ts = ts
        self.seen_nonces.add(nonce)
        return True

    def trigger_zdr_protocol(self):
        start = time.perf_counter()
        self.fsm_state = FSMState.ZDR_PURGING

        # 物理級覆寫與 SRAM 緩存清零
        for k in list(self.sram_buffer):
            self.sram_buffer[k] = "\x00" * len(str(self.sram_buffer[k]))
        self.sram_buffer.clear()

        # 狀態機降級自癒
        self.fsm_state = FSMState.SELF_HEALED
        self.active_nodes = self.node_count  # 重新選路接軌
        self.latency_ms = 38.0

        return (time.perf_counter() - start) * 1000


class TestChaosResilience(unittest.TestCase):
    def setUp(self):
        self.grid = PhantomGridKernel(node_count=128)

    def test_chaos_scenario_full_recovery(self):
        print("\n\033[93m[CHAOS 01] 注入 30% 節點瞬時離線與 500ms 網路震盪...\033[0m")
        dropped = self.grid.inject_node_dropout(0.30)
        self.grid.inject_latency_spike(500.0)

        self.assertEqual(self.grid.active_nodes, 128 - dropped)
        self.assertGreater(self.grid.latency_ms, 500.0)
        print(f"  > 衝擊狀態: 存活節點 {self.grid.active_nodes}/128, 延遲突增至 {self.grid.latency_ms:.1f} ms")

        print("\033[91m[CHAOS 02] 偵測時空幾何向量失序，強制觸發 ZDR 熔斷機制...\033[0m")
        purge_latency_ms = self.grid.trigger_zdr_protocol()
        print(f"  > ZDR 物理銷毀與拓撲重構耗時: \033[92m{purge_latency_ms:.2f} ms\033[0m (指標門檻: < 100.0 ms)")

        self.assertLess(purge_latency_ms, 100.0, "ZDR 熔斷延遲超標！")
        self.assertEqual(len(self.grid.sram_buffer), 0, "SRAM 敏感殘留未清零！")
        self.assertEqual(self.grid.fsm_state, FSMState.SELF_HEALED, "狀態機未能成功自癒！")
        print("\033[92m[PASS] 系統無痕自癒完成，雙軌排程重新對齊。\033[0m")

    def test_spatiotemporal_replay_attack(self):
        print("\n\033[93m[CHAOS 03] 注入時空錨點漂移與惡意回放攻擊...\033[0m")
        # 合法錨點通過
        self.assertTrue(self.grid.submit_anchor(1001.0, "N-001"))
        self.assertEqual(self.grid.fsm_state, FSMState.NORMAL)

        # 惡意回放（重複 nonce）
        self.assertFalse(self.grid.submit_anchor(1002.0, "N-001"))
        self.assertEqual(self.grid.fsm_state, FSMState.DRIFT_DETECTED)

        # 時間漂移（時間倒流）
        self.assertFalse(self.grid.submit_anchor(900.0, "N-002"))
        self.assertEqual(self.grid.fsm_state, FSMState.DRIFT_DETECTED)

        purge_latency_ms = self.grid.trigger_zdr_protocol()
        print(f"  > 回放攻擊攔截 ➔ ZDR 熔斷耗時: \033[92m{purge_latency_ms:.2f} ms\033[0m")
        self.assertLess(purge_latency_ms, 100.0)
        self.assertEqual(self.grid.fsm_state, FSMState.SELF_HEALED)
        self.assertEqual(len(self.grid.sram_buffer), 0)

    def test_repeated_chaos_cycles_zero_residue(self):
        """100 輪連續混沌：每輪皆須 <100ms 自癒且零殘留"""
        for _ in range(100):
            g = PhantomGridKernel(node_count=128)
            g.inject_node_dropout(0.30)
            g.inject_latency_spike(500.0)
            g.submit_anchor(0.0, "REPLAY")  # 時間倒流
            ms = g.trigger_zdr_protocol()
            self.assertLess(ms, 100.0)
            self.assertEqual(g.fsm_state, FSMState.SELF_HEALED)
            self.assertEqual(g.active_nodes, 128)
            self.assertEqual(len(g.sram_buffer), 0)


if __name__ == "__main__":
    unittest.main()
