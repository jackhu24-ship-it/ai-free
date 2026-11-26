# -*- coding: utf-8 -*-
"""
Auditing 01_Specs drawer for Rule 57/58 and Rule 65 compliance:
Validating existence and integrity of Four Diagrams and One Table ( ).
"""
import os
import csv
import pytest

SPEC_DIR = os.path.dirname(os.path.abspath(__file__))

def test_four_diagrams_exist_and_non_empty():
 diagrams = [
 "01_system_topology.mmd",
 "02_sequence_flow.mmd",
 "03_state_machine.mmd",
 "04_security_boundary.mmd"
 ]
 for d in diagrams:
 path = os.path.join(SPEC_DIR, d)
 assert os.path.exists(path), f"Missing diagram: {d}"
 with open(path, "r", encoding="utf-8") as f:
 content = f.read().strip()
 assert len(content) > 10, f"Diagram {d} is empty or too short."

def test_table1_csv_exists_and_valid():
 table1_path = os.path.join(SPEC_DIR, "table1_resource_defense_matrix.csv")
 assert os.path.exists(table1_path), "Missing table1_resource_defense_matrix.csv"
 
 with open(table1_path, "r", encoding="utf-8") as f:
 reader = list(csv.DictReader(f))
 assert len(reader) >= 5, "Table 1 must contain at least 5 invariant entries."
 required_headers = {"Metric_ID", "Specification", "Target_Limit", "Defense_Level", "Action_On_Violation"}
 assert required_headers.issubset(set(reader[0].keys())), "Table 1 CSV missing required columns."

def test_spec_master_markdown_exists():
 spec_md = os.path.join(SPEC_DIR, "SPEC_01_Architecture_and_Mathematical_Model.md")
 assert os.path.exists(spec_md), "Missing master SPEC_01 markdown."
 with open(spec_md, "r", encoding="utf-8") as f:
 content = f.read()
 assert "50GB" in content
 assert "ZDR" in content
