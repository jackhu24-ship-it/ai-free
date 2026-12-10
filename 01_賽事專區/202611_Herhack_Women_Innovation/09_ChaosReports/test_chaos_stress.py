import os, unittest

class TestChaos(unittest.TestCase):
    def test_report_exists(self):
        p = os.path.join(os.path.dirname(__file__), "chaos_test_report.md")
        self.assertTrue(os.path.exists(p))

if __name__ == "__main__":
    unittest.main()
