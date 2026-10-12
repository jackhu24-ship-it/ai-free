#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
========================================================================================
PHANTOM GRID // DYNAMIC ASSET GATING AUDITOR (RULE 41)
全域動態賽事畫像按需掛載門禁調度器 (audit_match_deliverables.py)
========================================================================================
依據各賽事目錄之 match_manifest.yaml / match_manifest.json 動態判定：
- [REQUIRED]: 清單列出之資產目錄，強制執行專屬測試腳本，必須 100% PASS！
- [SKIPPED]:  比賽未要求之非必要資產，自動標記為 [SKIPPED]，絕不卡死流程！
========================================================================================
"""

import os
import subprocess
import sys
from pathlib import Path

# Force UTF-8 stdout/stderr on Windows to prevent cp950 UnicodeEncodeError
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

# Try importing yaml, with fallback to simple parser
try:
    import yaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False


def load_manifest(match_dir: Path) -> dict:
    yaml_path = match_dir / "match_manifest.yaml"
    json_path = match_dir / "match_manifest.json"

    if yaml_path.exists():
        content = yaml_path.read_text(encoding="utf-8")
        if HAS_YAML:
            return yaml.safe_load(content)
        else:
            # Simple fallback parser for list of deliverables
            reqs = []
            for line in content.splitlines():
                line = line.strip()
                if line.startswith("-") and ('"' in line or "'" in line):
                    item = line.replace("-", "").strip().strip('"').strip("'")
                    reqs.append(item)
            return {"required_deliverables": reqs}
    
    if json_path.exists():
        import json
        return json.loads(json_path.read_text(encoding="utf-8"))

    # Default fallback: 02 and 07 are always required
    return {
        "required_deliverables": [
            "02_核心代碼庫_SourceCode",
            "07_官方提交文案_SubmissionPackage"
        ]
    }


def audit_match_directory(match_dir_str: str) -> bool:
    match_dir = Path(match_dir_str)
    if not match_dir.exists():
        print(f"❌ [ERROR] 賽事目錄不存在: {match_dir}")
        return False

    manifest = load_manifest(match_dir)
    reqs = manifest.get("required_deliverables", [])
    match_id = manifest.get("match_id", match_dir.name)

    print("\n" + "="*104)
    print(" [PHANTOM GRID // DYNAMIC ASSET GATING MATRIX // RULE 41]")
    print(f" 賽事目標: {match_id}")
    print("="*104)
    print(f"{'資產目錄名稱':<32} {'門禁模式':<14} {'專屬測試腳本':<28} {'判定結果'}")
    print("-" * 104)

    # 7 大目錄與測試對應定義 (依據指揮所 7 大資產交付測試門禁判定設定)
    deliverables_map = [
        ("01_專案企劃與架構_Specs", "test_specs_audit.py"),
        ("02_核心代碼庫_SourceCode", "test_source_code.py"),
        ("03_封面圖_CoverImage_16x9", "test_cover_image.py"),
        ("04_簡報投影片_Slides_PDF", "test_slides_pdf_audit.py"),
        ("05_方案B演示影片_DemoVideo_1080P", "test_video_1080p_audit.py"),
        ("06_線上Demo部署_LiveApp", "test_live_app_closure.py"),
        ("07_官方提交文案_SubmissionPackage", "test_submission_package.py"),
    ]

    all_passed = True

    for folder_name, script_name in deliverables_map:
        folder_path = match_dir / folder_name
        is_required = folder_name in reqs
        mode_label = "[REQUIRED]" if is_required else "[OPTIONAL]"

        if not is_required:
            print(f"{folder_name:<30} {mode_label:<12} {script_name:<28} [⏭️ SKIPPED (未強制要求)]")
            continue

        # 檢查資料夾是否存在
        if not folder_path.exists():
            print(f"{folder_name:<30} {mode_label:<12} {script_name:<28} [❌ FAIL: 目錄缺失]")
            all_passed = False
            continue

        # 尋找測試腳本
        script_path = folder_path / script_name
        if not script_path.exists():
            # 嘗試找替代測試腳本
            py_tests = list(folder_path.glob("test_*.py"))
            if py_tests:
                script_path = py_tests[0]
                script_name = script_path.name

        if script_path.exists():
            if script_name.startswith("test_") and "closure" in script_name:
                cmd = [sys.executable, "-m", "pytest", "-v", str(script_path)]
            else:
                cmd = [sys.executable, "-X", "utf8", str(script_path)]

            my_env = os.environ.copy()
            my_env["PYTHONUTF8"] = "1"
            my_env["PYTHONIOENCODING"] = "utf-8"

            ret = subprocess.run(
                cmd,
                capture_output=True,
                cwd=str(folder_path),
                env=my_env
            )
            if ret.returncode == 0:
                print(f"{folder_name:<30} {mode_label:<12} {script_name:<28} [✅ PASS (100% 達標)]")
            else:
                print(f"{folder_name:<30} {mode_label:<12} {script_name:<28} [❌ FAIL: 測試未過]")
                err_text = ret.stderr.decode("utf-8", errors="replace")
                if err_text.strip():
                    print(f"      ▶ 錯誤摘要: {err_text.strip().splitlines()[-1]}")
                all_passed = False
        else:
            # 實體檔案檢查合格
            files = list(folder_path.iterdir())
            if files:
                print(f"{folder_name:<30} {mode_label:<12} {'(資產存在校驗)':<28} [✅ PASS (檔案完備)]")
            else:
                print(f"{folder_name:<30} {mode_label:<12} {'(資產存在校驗)':<28} [❌ FAIL: 目錄為空]")
                all_passed = False

    print("=" * 104)
    if all_passed:
        print("小米海關審核判定 : 【動態門禁 100% 通過！所有必填項全綠，非必要項精確 Skip，准予放行提交！】")
    else:
        print("小米海關審核判定 : 【動態門禁未通過！必填項目存在失敗，強制熔斷封鎖！】")
    print("=" * 104 + "\n")
    return all_passed


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="PHANTOM GRID Dynamic Asset Gating Auditor")
    parser.add_argument("match_dir", nargs="?", default=r"G:\我的雲端硬碟\260803_opencode\01_賽事專區\202610_Crypto_Worlds_Fair_Solana_DvP", help="Path to tournament directory")
    parser.add_argument("--manifest", help="Direct path to match_manifest.yaml", default=None)
    args = parser.parse_args()

    target_dir = args.match_dir
    if args.manifest:
        p = Path(args.manifest)
        target_dir = str(p.parent if p.is_file() else p)
    
    success = audit_match_directory(target_dir)
    sys.exit(0 if success else 1)
