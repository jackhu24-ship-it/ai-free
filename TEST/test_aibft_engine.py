import unittest
from src.consensus.aibft_engine import AIBFTEngine

class TestAIBFTEngine(unittest.TestCase):
    def setUp(self):
        self.engine = AIBFTEngine(total_nodes=100)

    def test_01_consensus_with_max_malicious_nodes(self):
        """Verify consensus is reached even with 33% malicious nodes"""
        self.engine.initialize_network(malicious_count=33)
        
        result = self.engine.propose_and_reach_consensus("BLOCK_DATA_9942")
        
        self.assertTrue(result["consensus_reached"])
        self.assertEqual(result["valid_votes"], 67)
        self.assertEqual(result["required_votes"], 67) 

    def test_02_finality_time_under_limit(self):
        """Verify finality time is <= 1.5s (1500ms)"""
        self.engine.nodes = [] 
        self.engine.initialize_network(malicious_count=20)
        
        result = self.engine.propose_and_reach_consensus("BLOCK_DATA_9943")
        
        finality = result["finality_time_ms"]
        self.assertLessEqual(finality, 1500.0)
        print(f"\n[M238 Benchmark] A-IBFT Finality Time: {finality:.2f} ms")

if __name__ == "__main__":
    unittest.main()
