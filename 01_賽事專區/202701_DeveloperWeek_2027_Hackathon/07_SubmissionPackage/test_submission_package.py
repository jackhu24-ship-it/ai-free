import os, unittest

class TestSubmissionPackage(unittest.TestCase):
    def test_package_exists(self):
        p = os.path.join(os.path.dirname(__file__), "Official_Submission_Copy_Package.md")
        self.assertTrue(os.path.exists(p))
        self.assertGreater(os.path.getsize(p), 500)

if __name__ == "__main__":
    unittest.main()
