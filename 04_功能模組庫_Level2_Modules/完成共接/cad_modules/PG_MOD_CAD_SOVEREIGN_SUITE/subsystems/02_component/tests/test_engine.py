#!/usr/bin/env python3
"""
MOD_AUTOCAD_COMPONENT_ENGINE - Automated Unit Test & Verification Script
Validates module operator integrity, file schema compliance, and BOM output generation.
"""

import os
import unittest
import json
import sys

# 將 scripts 目錄加入系統路徑以便匯入算子
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../scripts')))
from extract_bom import extract_attributes_from_dwg, generate_bom_reports

class TestAutoCADComponentEngine(unittest.TestCase):
    
    def test_extraction_operator(self):
        components = extract_attributes_from_dwg("templates/standard_parts.dwg")
        self.assertIsInstance(components, list)
        self.assertGreater(len(components), 0, "Extracted components list should not be empty.")
        
        for item in components:
            self.assertIn("PART_NO", item)
            self.assertIn("MATERIAL", item)
            self.assertIn("QUANTITY", item)
            
    def test_bom_generation(self):
        test_data = [
            {"PART_NO": "TEST-01", "DESCRIPTION": "Test Part", "MATERIAL": "AL6061", "QUANTITY": 5}
        ]
        test_out = "test_output"
        generate_bom_reports(test_data, test_out)
        
        json_file = os.path.join(test_out, "bom_report.json")
        csv_file = os.path.join(test_out, "bom_report.csv")
        
        self.assertTrue(os.path.exists(json_file))
        self.assertTrue(os.path.exists(csv_file))
        
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            self.assertEqual(data[0]["PART_NO"], "TEST-01")
            
        # 清理暫存測試檔案
        os.remove(json_file)
        os.remove(csv_file)
        os.rmdir(test_out)
        print("All AutoCAD Component Engine unit tests passed successfully!")

if __name__ == "__main__":
    unittest.main()
