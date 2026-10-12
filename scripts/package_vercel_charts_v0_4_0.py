# -*- coding: utf-8 -*-
"""
Milestone 200: Vercel & Production Helm v0.4.0 Release Packager
Packages vercel-deploy-charts-0.4.0.zip containing all production dashboards, Helm configurations, and SDK demo packages.
"""

import sys
import os
import zipfile
import json
import time

if sys.platform == "win32":
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    if hasattr(sys.stderr, 'reconfigure'):
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')


def package_vercel_charts_v0_4_0():
    base_dir = r"G:\我的雲端硬碟\260803_opencode"
    out_dir = r"G:\我的雲端硬碟\AI產出成品總庫\00_🚀_一鍵工具站"
    os.makedirs(out_dir, exist_ok=True)
    zip_path = os.path.join(out_dir, "vercel-deploy-charts-0.4.0.zip")
    
    files_to_pack = [
        ("charts/customer-demo-scheduler/Chart.yaml", "Chart.yaml"),
        ("charts/customer-demo-scheduler/values.yaml", "values.yaml"),
        ("charts/customer-demo-scheduler/values-override.yaml", "values-override.yaml"),
        ("security_and_regulations.yml", "security_and_regulations.yml"),
        ("daos/stellar-chain-governance.yml", "stellar-chain-governance.yml"),
        ("docs/sdk-reference-v1.0.md", "sdk-reference-v1.0.md")
    ]
    
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for rel_src, arc_name in files_to_pack:
            abs_src = os.path.join(base_dir, rel_src)
            if os.path.exists(abs_src):
                zipf.write(abs_src, arcname=arc_name)
                
    print("Milestone 200 Production Bundle Packaged:", zip_path)
    return zip_path


if __name__ == "__main__":
    package_vercel_charts_v0_4_0()
