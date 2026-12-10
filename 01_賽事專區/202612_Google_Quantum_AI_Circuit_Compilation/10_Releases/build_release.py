# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Drawer 10 Release Build & Packaging Automation
Packages tournament release artifacts, verifies 10 standard drawers, and computes SHA-256 manifests.
Author: Office 3 (Commander Xiaoma ✕ Pioneer Xiaokai) ✕ Office 1 (Pioneer Xiaoke)
"""
import os
import sys
import json
import hashlib
import zipfile
import shutil

TOURNAMENT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RELEASE_DIR = os.path.abspath(os.path.dirname(__file__))

DRAWERS = [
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

def calculate_sha256(filepath: str) -> str:
    hasher = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            hasher.update(chunk)
    return hasher.hexdigest()

def build_release():
    print("[RELEASE BUILD] Verifying 10 standard drawers...")
    for drawer in DRAWERS:
        d_path = os.path.join(TOURNAMENT_DIR, drawer)
        if not os.path.exists(d_path):
            raise FileNotFoundError(f"Required drawer missing: {drawer}")
        print(f"  [OK] Drawer present: {drawer}")

    zip_filename = "phantom_grid_quantum_compilation_release_v1.0.0.zip"
    zip_filepath = os.path.join(RELEASE_DIR, zip_filename)

    print(f"[RELEASE BUILD] Packaging into {zip_filename}...")
    with zipfile.ZipFile(zip_filepath, "w", zipfile.ZIP_DEFLATED) as zipf:
        # Include key files across drawers
        for root, dirs, files in os.walk(TOURNAMENT_DIR):
            if "10_Releases" in root and zip_filename in files:
                continue
            if "__pycache__" in root or ".git" in root or "test_tmp" in root:
                continue
            for file in files:
                if file.endswith(".zip"):
                    continue
                abs_file = os.path.join(root, file)
                rel_path = os.path.relpath(abs_file, TOURNAMENT_DIR)
                zipf.write(abs_file, rel_path)

    sha256_hash = calculate_sha256(zip_filepath)
    file_size_bytes = os.path.getsize(zip_filepath)

    manifest = {
        "release_tag": "v1.0.0-SOVEREIGN",
        "tournament_id": "17",
        "tournament_name": "Google Quantum AI - Verifiable Quantum Circuit Compilation",
        "archive_name": zip_filename,
        "archive_size_bytes": file_size_bytes,
        "archive_sha256": sha256_hash,
        "lead_architect": "Solo Architect Commander Jack Hu (Ba-Wan)",
        "lead_commander": "Commander Xiaomi (Commander & Chief of StaffXiaomi)",
        "co_signed_seal": "[ RATIFIED & CO-SIGNED BY: 🎖️ SUPREME COMMANDER JACK HU ✕ 👩‍💼 COMMANDER XIAOMI ]",
        "status": "READY_FOR_OFFICIAL_SUBMISSION"
    }

    manifest_path = os.path.join(RELEASE_DIR, "release_manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    print(f"[RELEASE BUILD] Success! SHA256: {sha256_hash}")
    print(f"[RELEASE BUILD] Manifest written to: {manifest_path}")
    return manifest

if __name__ == "__main__":
    build_release()
