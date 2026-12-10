import os, unittest
from PIL import Image

class TestCoverImage(unittest.TestCase):
    def test_cover_exists_and_ratio(self):
        p = os.path.join(os.path.dirname(__file__), "cover_16x9.png")
        self.assertTrue(os.path.exists(p))
        self.assertGreater(os.path.getsize(p), 10000)
        img = Image.open(p)
        w, h = img.size
        self.assertAlmostEqual(w / h, 16.0 / 9.0, places=2)

if __name__ == "__main__":
    unittest.main()
