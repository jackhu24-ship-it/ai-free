# -*- coding: utf-8 -*-
import sys, os, time, json

def build_sast_standalone_spec():
    print("🛠️ [3. 安全審計打包] 建立 PyInstaller 獨立二進制安全審計工具規範...")
    spec_data = {
        "target_script": "tools/full_sast_security_audit.py",
        "binary_name": "sast-auditor-v1.0.3-win-x64.exe",
        "options": ["--onefile", "--clean", "--icon=docs/assets/shield.ico", "--noconsole"],
        "embed_pqc_engine": True,
        "build_status": "STANDALONE_SPEC_GENERATED_READY_TO_COMPILE"
    }
    print(f"  -> 二進制審計工具規格 [{spec_data['binary_name']}] 建立完成 🟢")
    return spec_data

if __name__ == "__main__":
    build_sast_standalone_spec()
