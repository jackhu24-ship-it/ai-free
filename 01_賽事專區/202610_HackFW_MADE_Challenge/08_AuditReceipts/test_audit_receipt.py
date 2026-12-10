import os, unittest

class TestAuditReceipt(unittest.TestCase):
    def test_receipt_exists(self):
        p = os.path.join(os.path.dirname(__file__), "audit_receipt.json")
        self.assertTrue(os.path.exists(p))

if __name__ == "__main__":
    unittest.main()
