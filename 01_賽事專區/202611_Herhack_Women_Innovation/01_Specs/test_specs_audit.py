import os, unittest

class TestSpecsAudit(unittest.TestCase):
    def test_diagrams_exist(self):
        d = os.path.dirname(__file__)
        for f in ["01_system_topology.mmd", "02_sequence_flow.mmd", "03_state_machine.mmd", "04_security_boundary.mmd", "table1_resource_defense_matrix.csv"]:
            p = os.path.join(d, f)
            self.assertTrue(os.path.exists(p), f"Missing {f}")
            self.assertGreater(os.path.getsize(p), 10)

if __name__ == "__main__":
    unittest.main()
