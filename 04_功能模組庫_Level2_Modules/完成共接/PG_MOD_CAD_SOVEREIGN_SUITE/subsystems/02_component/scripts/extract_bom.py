#!/usr/bin/env python3
"""
MOD_AUTOCAD_COMPONENT_ENGINE - Python BOM Extraction Operator
Extracts attribute metadata and generates Bill of Materials (BOM) in CSV and JSON formats.
"""

import os
import json
import csv
import logging
import hashlib
from typing import List, Dict, Any

logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')

def extract_attributes_from_dwg(dwg_path: str) -> list:
    """
    Simulates parsing DWG file headers and block attributes.
    In production, this interfaces with AutoCAD COM API or ODA File Converter.
    """
    logging.info(f"Scanning drawing for component attributes: {dwg_path}")
    
    # 模擬從圖面中解析出的標準零件屬性資料
    mock_components = [
        {"PART_NO": "PN-1001", "DESCRIPTION": "Hex Bolt M8x20", "MATERIAL": "SUS304", "QUANTITY": 12},
        {"PART_NO": "PN-1002", "DESCRIPTION": "Hex Nut M8", "MATERIAL": "SUS304", "QUANTITY": 12},
        {"PART_NO": "PN-2001", "DESCRIPTION": "Deep Groove Ball Bearing 6005", "MATERIAL": "Bearing Steel", "QUANTITY": 2},
        {"PART_NO": "PN-3005", "DESCRIPTION": "Linear Guide Rail 500mm", "MATERIAL": "SUJ2", "QUANTITY": 1}
    ]
    return mock_components

def generate_bom_reports(components: list, output_dir: str):
    os.makedirs(output_dir, exist_ok=True)
    
    json_path = os.path.join(output_dir, "bom_report.json")
    csv_path = os.path.join(output_dir, "bom_report.csv")
    
    # 匯出 JSON 格式
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(components, f, indent=4, ensure_ascii=False)
    logging.info(f"BOM JSON report generated: {json_path}")
    
    # 匯出 CSV 格式 (相容 Excel 檢視)
    if components:
        keys = components[0].keys()
        with open(csv_path, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            writer.writerows(components)
        logging.info(f"BOM CSV report generated: {csv_path}")


class BOMExtractor:
    """Class wrapper for Level 4 CLI integration, aggregation and ZDR."""
    def __init__(self):
        self._cache = []

    def load_instances(self, items: list):
        self._cache = items

    def aggregate_bom(self) -> list:
        agg = {}
        for item in self._cache:
            pno = item.get("PART_NO") or item.get("part_no", "UNKNOWN")
            mat = item.get("MATERIAL") or item.get("material", "SUS304")
            desc = item.get("DESCRIPTION") or item.get("description", "")
            qty = item.get("QUANTITY") or item.get("quantity", 1)
            name = item.get("name", desc or pno)
            cost = item.get("unit_cost", 0.5)
            key = f"{pno}|{mat}"
            if key not in agg:
                agg[key] = {
                    "part_no": pno,
                    "name": name,
                    "material": mat,
                    "description": desc,
                    "quantity": 0,
                    "unit_cost": cost,
                    "total_cost": 0.0
                }
            agg[key]["quantity"] += qty
            agg[key]["total_cost"] = round(agg[key]["quantity"] * agg[key]["unit_cost"], 2)
        return list(agg.values())

    def export_json(self) -> str:
        bom = self.aggregate_bom()
        canonical = json.dumps(bom, sort_keys=True)
        h = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        report = {
            "module": "MOD_AUTOCAD_COMPONENT_ENGINE",
            "total_parts": sum(i["quantity"] for i in bom),
            "unique_components": len(bom),
            "audit_hash": h,
            "items": bom
        }
        return json.dumps(report, indent=2, ensure_ascii=False)

    def export_csv(self) -> str:
        bom = self.aggregate_bom()
        if not bom:
            return ""
        output = []
        keys = list(bom[0].keys())
        output.append(",".join(keys))
        for item in bom:
            output.append(",".join(str(item[k]) for k in keys))
        return "\n".join(output)

    def purge_zdr(self):
        self._cache.clear()


if __name__ == "__main__":
    sample_dwg = "templates/standard_parts.dwg"
    components = extract_attributes_from_dwg(sample_dwg)
    generate_bom_reports(components, "reports")
