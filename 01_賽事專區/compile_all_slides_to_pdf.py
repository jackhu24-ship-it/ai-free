#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Slides HTML to PDF Vector Compiler (compile_all_slides_to_pdf.py)
Iterates through all 04_Slides_PDF drawers, renders slides.html via Headless Chrome / Edge,
and outputs broadcast-grade slides.pdf matching Rule 65 Typesetting Scroll specifications.
Syncs to both local worktree and G: drive repository.
"""

import os
import shutil
import subprocess
import sys

CHROME_PATHS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
]

COMPETITIONS = [
    "202611_Google_Gemma4_Developer_Agent_Competition",
    "202612_ARC_Prize_2026_AGI_Reasoning",
    "202612_Google_Quantum_AI_Circuit_Compilation",
    "202611_Kaggle_Name_That_LLM_Fingerprinting",
]

def find_browser():
    for path in CHROME_PATHS:
        if os.path.exists(path):
            return path
    raise RuntimeError("No compatible headless browser (Chrome or Edge) found.")

def compile_slides():
    browser = find_browser()
    base_dir = os.path.dirname(os.path.abspath(__file__))
    g_base_dir = r"G:\我的雲端硬碟\260803_opencode\01_賽事專區"

    print(f">> Browser found: {browser}")

    for comp in COMPETITIONS:
        local_slides_dir = os.path.join(base_dir, comp, "04_Slides_PDF")
        html_file = os.path.join(local_slides_dir, "slides.html")
        pdf_file = os.path.join(local_slides_dir, "slides.pdf")

        if not os.path.exists(html_file):
            print(f"[SKIP] No slides.html in {comp}")
            continue

        cmd = [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--print-to-pdf={pdf_file}",
            html_file,
        ]

        print(f">> Compiling: {comp}/04_Slides_PDF/slides.html -> slides.pdf")
        res = subprocess.run(cmd, capture_output=True, text=True)
        if os.path.exists(pdf_file) and os.path.getsize(pdf_file) > 10000:
            print(f"   [OK] Compiled {os.path.getsize(pdf_file)} bytes")
            # Mirror to G Drive
            g_dest_dir = os.path.join(g_base_dir, comp, "04_Slides_PDF")
            os.makedirs(g_dest_dir, exist_ok=True)
            g_dest_pdf = os.path.join(g_dest_dir, "slides.pdf")
            shutil.copy2(pdf_file, g_dest_pdf)
            print(f"   [OK] Mirrored to {g_dest_pdf}")
        else:
            print(f"   [FAIL] Failed to generate slides.pdf for {comp}: {res.stderr}")

if __name__ == "__main__":
    compile_slides()
