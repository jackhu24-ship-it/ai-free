import os, unittest, pypdf

class TestSlidesPdf(unittest.TestCase):
    def test_slides_10_pages(self):
        pdf_p = os.path.join(os.path.dirname(__file__), "slides.pdf")
        self.assertTrue(os.path.exists(pdf_p))
        reader = pypdf.PdfReader(pdf_p)
        self.assertEqual(len(reader.pages), 10)

if __name__ == "__main__":
    unittest.main()
