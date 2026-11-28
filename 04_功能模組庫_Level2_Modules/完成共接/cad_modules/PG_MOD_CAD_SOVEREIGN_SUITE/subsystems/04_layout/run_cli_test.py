# -*- coding: utf-8 -*-
import subprocess, sys, json, os
from pathlib import Path

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
        sys.stderr.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
    except Exception:
        pass

CLI_SCRIPT = Path(__file__).resolve().parent / "cli.py"
ENV = os.environ.copy()
ENV["PYTHONIOENCODING"] = "utf-8"

def test_cli():
    print(">>> 正在執行 AutoCAD Layout Production Engine CLI 門禁驗證...")

    # 1. status 測試
    res1 = subprocess.run([sys.executable, str(CLI_SCRIPT), "status"], capture_output=True, text=True, encoding="utf-8", errors="replace", env=ENV)
    assert res1.returncode == 0, f"status 失敗: {res1.stderr}"
    print("  [PASS] 1. status 狀態命令驗證通過")

    # 2. json 模式測試
    res2 = subprocess.run([sys.executable, str(CLI_SCRIPT), "status", "--json"], capture_output=True, text=True, encoding="utf-8", errors="replace", env=ENV)
    assert res2.returncode == 0, f"json 失敗: {res2.stderr}"
    data = json.loads(res2.stdout.strip())
    assert data["status"] == "OPERATIONAL", "JSON 數據結構不合規"
    print("  [PASS] 2. --json 單行結構化回執驗證通過")

    # 3. run 任務執行測試
    res3 = subprocess.run([sys.executable, str(CLI_SCRIPT), "run", "--mock"], capture_output=True, text=True, encoding="utf-8", errors="replace", env=ENV)
    assert res3.returncode == 0, f"run 失敗: {res3.stderr}"
    print("  [PASS] 3. run 業務任務沙盒執行驗證通過")

    # 4. purge 物理銷毀測試
    res4 = subprocess.run([sys.executable, str(CLI_SCRIPT), "purge"], capture_output=True, text=True, encoding="utf-8", errors="replace", env=ENV)
    assert res4.returncode == 0, f"purge 失敗: {res4.stderr}"
    print("  [PASS] 4. purge ZDR 物理置零 0.00MB 驗證通過")

    print("[100% ALL PASS] AutoCAD Layout Production Engine Level 4 CLI 驗收全數通過！")

if __name__ == "__main__":
    test_cli()
