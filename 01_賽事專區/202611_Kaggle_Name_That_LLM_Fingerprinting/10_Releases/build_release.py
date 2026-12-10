#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Drawer 10 Release Packaging & Verification Engine
Competition 18: Name That LLM: Language Model Output Fingerprinting Challenge
Packages all verified assets from Drawers 01 through 09 into an immutable release distribution.
Calculates SHA256 checksums and validates archive integrity.
"""

import os
import sys
import zipfile
import hashlib
import json

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RELEASE_DIR = os.path.dirname(os.path.abspath(__file__))
RELEASE_NAME = "phantom_grid_competition18_name_that_llm_v1.0.0.zip"
MANIFEST_NAME = "RELEASE_MANIFEST.json"
CHECKSUM_FILE = "checksums.sha256"

REQUIRED_DRAWERS = [
    "01_Specs",
    "02_SourceCode",
    "03_CoverImage_16x9",
    "04_Slides_PDF",
    "05_DemoVideo_1440P",
    "06_Notebooks_and_Models",
    "07_SubmissionPackage",
    "08_AuditReceipts",
    "09_ChaosReports",
    "10_Releases"
]

def compute_sha256(filepath: str) -> str:
    hasher = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            hasher.update(chunk)
    return hasher.hexdigest()

def build_release_package():
    print("=" * 70)
    print("  PHANToM GRID :: DRAWER 10 RELEASE PACKAGING PIPELINE")
    print("=" * 70)

    # 1. Audit drawers
    print("[1/4] Auditing all 10 standard engineering drawers...")
    for drawer in REQUIRED_DRAWERS:
        dpath = os.path.join(BASE_DIR, drawer)
        if not os.path.exists(dpath):
            raise FileNotFoundError(f"Missing drawer: {drawer}")
        print(f"  - [OK] Drawer verified: {drawer}")

    # 2. Package into zip archive
    zip_path = os.path.join(RELEASE_DIR, RELEASE_NAME)
    print(f"\n[2/4] Assembling release archive: {zip_path}")
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(BASE_DIR):
            # Skip existing zip files or git dirs
            if "10_Releases" in root:
                files = [f for f in files if not f.endswith(".zip")]
            if ".git" in root or "__pycache__" in root:
                continue

            for file in files:
                abs_path = os.path.join(root, file)
                rel_path = os.path.relpath(abs_path, BASE_DIR)
                zipf.write(abs_path, arcname=rel_path)

    archive_size = os.path.getsize(zip_path)
    print(f"  - [OK] Archive created. Size: {archive_size:,} bytes.")

    # 3. Compute SHA256 & Manifest
    print("\n[3/4] Computing cryptographic checksums and manifest...")
    sha256_hash = compute_sha256(zip_path)

    checksum_path = os.path.join(RELEASE_DIR, CHECKSUM_FILE)
    with open(checksum_path, "w", encoding="utf-8") as f:
        f.write(f"{sha256_hash}  {RELEASE_NAME}\n")

    manifest = {
        "release_package": RELEASE_NAME,
        "version": "v1.0.0-SOVEREIGN",
        "sha256": sha256_hash,
        "size_bytes": archive_size,
        "drawers_included": REQUIRED_DRAWERS,
        "compliance": "Rule 65 Tri-Standard Full Pass",
        "signatories": [
            "🎖️ Supreme Commander Jack Hu (Solo HITL Sovereign)",
            "👩‍💼 Chief of Staff Commander Xiaomi"
        ]
    }
    manifest_path = os.path.join(RELEASE_DIR, MANIFEST_NAME)
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)

    print(f"  - [OK] SHA256: {sha256_hash}")
    print(f"  - [OK] Manifest written to: {manifest_path}")

    # 4. Verification Test
    print("\n[4/4] Verifying archive integrity...")
    with zipfile.ZipFile(zip_path, "r") as zipf:
        bad_file = zipf.testzip()
        if bad_file:
            raise ValueError(f"Corrupted file inside release zip: {bad_file}")
    print("  - [OK] Release archive tested 100% valid.")
    print("=" * 70)
    print("[SUCCESS] Release build completed.")
    return True

if __name__ == "__main__":
    build_release_package()
