import unittest
from src.consensus.aibft_engine_v2 import AIBFTEngine, BlockStatus

class TestAIBFTEngine(unittest.TestCase):
    def setUp(self):
        self.nodes = [f"Node-Interstellar-{i:02d}" for i in range(10)]
        self.engine = AIBFTEngine(node_ids=self.nodes, max_latency_ms=250.0, max_finality_s=1.5)

    def test_01_consensus_quorum_configuration(self):
        self.assertEqual(self.engine.total_nodes, 10)
        self.assertEqual(self.engine.max_faulty_nodes, 3)
        self.assertEqual(self.engine.quorum_size, 7)

    def test_02_pipelined_consensus_finality_speed(self):
        txs = ["TX_QUANTUM_001", "TX_GALAXY_SETTLE_002", "TX_ASTRO_ORACLE_003"]
        block, duration_s = self.engine.execute_pipelined_consensus(
            proposer_id=self.nodes[0],
            block_height=238001,
            round_num=1,
            txs=txs,
            prev_hash="0x0000000000000000000000000000000000000000000000000000000000000000"
        )
        self.assertEqual(block.status, BlockStatus.FINALIZED)
        self.assertLess(duration_s, 1.5)
        print(f"\n[A-IBFT V2 Benchmark] Finality Completed in: {duration_s * 1000.0:.4f} ms")

    def test_03_byzantine_fault_tolerance_33_percent(self):
        malicious_group = self.nodes[7:]
        for bad_node in malicious_group:
            self.engine.mark_node_malicious(bad_node)

        txs = ["TX_BFT_TOLERANCE_TEST"]
        block = self.engine.propose_block(self.nodes[0], 238002, 1, txs, "0xPREV")

        for node in self.nodes:
            self.engine.submit_vote(node, block.block_hash, 1, "PREPARE")

        self.assertEqual(block.status, BlockStatus.PREPARED)

        for node in self.nodes:
            self.engine.submit_vote(node, block.block_hash, 1, "COMMIT")

        self.assertEqual(block.status, BlockStatus.FINALIZED)

    def test_04_byzantine_failure_over_threshold(self):
        for bad_node in self.nodes[6:]:
            self.engine.mark_node_malicious(bad_node)

        txs = ["TX_SAFETY_TEST"]
        block = self.engine.propose_block(self.nodes[0], 238003, 1, txs, "0xPREV")

        for node in self.nodes:
            self.engine.submit_vote(node, block.block_hash, 1, "PREPARE")

        self.assertEqual(block.status, BlockStatus.PROPOSED)

if __name__ == '__main__':
    unittest.main()
