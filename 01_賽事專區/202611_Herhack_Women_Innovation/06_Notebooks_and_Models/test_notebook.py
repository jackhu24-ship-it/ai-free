import os, unittest

class TestNotebook(unittest.TestCase):
    def test_notebook_exists(self):
        p = os.path.join(os.path.dirname(__file__), "submission_kernel.ipynb")
        self.assertTrue(os.path.exists(p))

if __name__ == "__main__":
    unittest.main()
