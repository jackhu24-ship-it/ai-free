import os, unittest

class TestVideoAudit(unittest.TestCase):
    def test_video_exists_and_size(self):
        p = os.path.join(os.path.dirname(__file__), "demo_video_1440p.mp4")
        self.assertTrue(os.path.exists(p))
        self.assertGreater(os.path.getsize(p), 500000)

if __name__ == "__main__":
    unittest.main()
