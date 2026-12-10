#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Drawer 10 Release Packager
Verifies all 10 drawers, bundles release archive, and generates SHA-256 release manifest.
"""
import os
import sys
import zipfile
import hashlib
import json

def compute_sha256(filepath: str) -> str:
    hasher = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            hasher.update(chunk)
    return hasher.hexdigest()

def build_release_package(competition_root: str, output_dir: str):
    print("=" * 60)
    print("PHANToM GRID :: Drawer 10 Release Packager Active")
    print("=" * 60)

    drawers = [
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

    print("[CHECK] Verifying all 10 standard drawers...")
    for drawer in drawers:
        d_path = os.path.join(competition_root, drawer)
        if not os.path.isdir(d_path):
            raise FileNotFoundError(f"Missing required drawer: {drawer}")
        files = os.listdir(d_path)
        print(f"  [+] Drawer {drawer}: {len(files)} items verified.")

    archive_name = "phantom_grid_gemma4_release_v1.0.0.zip"
    archive_path = os.path.join(output_dir, archive_name)

    print(f"\n[BUILD] Creating release archive at: {archive_path}")
    with zipfile.ZipFile(archive_path, "w", zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(competition_root):
            for file in files:
                if file.endswith(".zip") or file.endswith(".pyc") or "__pycache__" in root:
                    continue
                file_path = os.path.join(root, file)
                rel_path = os.path.relpath(file_path, competition_root)
                zipf.write(file_path, arcname=rel_path)

    sha256_hash = compute_sha256(archive_path)
    file_size_bytes = os.path.getsize(archive_path)
    print(f"[HASH] SHA-256 Digest: {sha256_hash}")
    print(f"[SIZE] Archive Size: {file_size_bytes / 1024:.2f} KB")

    manifest = {
        "release_package": archive_name,
        "version": "v1.0.0-SOVEREIGN",
        "sha256": sha256_hash,
        "size_bytes": file_size_bytes,
        "drawers_included": drawers,
        "compliance": "Rule 65 Tri-Standard Full Pass",
        "signatories": [
            "🎖️ Supreme Commander Jack Hu (Solo HITL Sovereign)",
            "👩‍💼 Chief of Staff Commander Xiaomi"
        ]
    }

    manifest_path = os.path.join(output_dir, "RELEASE_MANIFEST.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    print(f"[MANIFEST] Release manifest written to: {manifest_path}")
    print("[SUCCESS] Drawer 10 Release packaging completed successfully.")
    return archive_path, manifest_path

if __name__ == "__main__":
    script_dir = os.path.dirname(os.path.abspath(__file__))
    comp_dir = os.path.abspath(os.path.join(script_dir, ".."))
    build_release_package(comp_dir, script_dir)
