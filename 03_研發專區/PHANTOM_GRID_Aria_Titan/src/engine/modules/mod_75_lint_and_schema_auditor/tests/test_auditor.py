"""
PHANToM Grid - MOD_75_LINT_AND_SCHEMA_AUDITOR
單元測試
"""
import os
import sys
import tempfile
import unittest
from pathlib import Path

MODULE_ROOT = Path(__file__).resolve().parent.parent
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

from src.auditor import DeliverableAuditor

class TestDeliverableAuditor(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.TemporaryDirectory()
        self.auditor = DeliverableAuditor(project_root=self.test_dir.name)

    def tearDown(self):
        self.test_dir.cleanup()

    def test_non_empty_check(self):
        file_path = os.path.join(self.test_dir.name, "test.md")
        with open(file_path, "w", encoding="utf-8") as f:
            f.write("A" * 150)
        self.assertTrue(self.auditor.check_file_exists_and_non_empty(file_path, min_chars=100))

        # Test empty file
        empty_path = os.path.join(self.test_dir.name, "empty.md")
        with open(empty_path, "w", encoding="utf-8") as f:
            f.write("   ")
        with self.assertRaises(ValueError):
            self.auditor.check_file_exists_and_non_empty(empty_path, min_chars=100)

    def test_markdown_tables(self):
        valid_table = "| Header 1 | Header 2 |\n| --- | --- |\n| Cell 1 | Cell 2 |"
        self.assertTrue(self.auditor.check_markdown_tables(valid_table))

        broken_table = "| Broken Table without enough pipes"
        with self.assertRaises(SyntaxError):
            self.auditor.check_markdown_tables(broken_table)

    def test_path_references(self):
        # Create referenced file
        src_dir = os.path.join(self.test_dir.name, "src")
        os.makedirs(src_dir, exist_ok=True)
        valid_file = os.path.join(src_dir, "runner.py")
        with open(valid_file, "w") as f:
            f.write("# runner")

        doc = "Refer to `src/runner.py` for implementation."
        self.assertTrue(self.auditor.check_path_references(doc))

        broken_doc = "Refer to `src/missing.py` for implementation."
        with self.assertRaises(FileNotFoundError):
            self.auditor.check_path_references(broken_doc)

if __name__ == "__main__":
    unittest.main()
