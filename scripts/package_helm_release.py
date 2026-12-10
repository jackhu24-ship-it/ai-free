# -*- coding: utf-8 -*-
"""
Milestone 173: Helm Chart Packaging & GitHub Releases Generator
Packages customer-demo-scheduler into .tgz tarball ready for GitHub release upload.
"""

import sys
import os
import tarfile

if sys.platform == "win32":
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    if hasattr(sys.stderr, 'reconfigure'):
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')


def package_helm_chart():
    chart_dir = r"G:\我的雲端硬碟\260803_opencode\charts\customer-demo-scheduler"
    out_dir = r"G:\我的雲端硬碟\AI產出成品總庫\00_🚀_一鍵工具站"
    os.makedirs(out_dir, exist_ok=True)
    pkg_path = os.path.join(out_dir, "customer-demo-scheduler-0.3.0.tgz")
    
    with tarfile.open(pkg_path, "w:gz") as tar:
        tar.add(chart_dir, arcname="customer-demo-scheduler")
    
    print("Helm Chart packaged for GitHub Releases:", pkg_path)
    return pkg_path


if __name__ == "__main__":
    package_helm_chart()
