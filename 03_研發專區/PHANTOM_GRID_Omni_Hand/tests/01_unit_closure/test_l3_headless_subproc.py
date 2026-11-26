# -*- coding: utf-8 -*-
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "05_Headless_L3_CLI"))
from subproc_sanitizer import SubprocSanitizer

def test_subproc_sanitizer():
    cmd = ["python", "-c", "print('hello'); rm -rf /;"]
    cleaned = SubprocSanitizer.sanitize_args(cmd)
    assert ";" not in cleaned[2]
    res = SubprocSanitizer.run_safe_process(["echo", "hello"], mock_mode=True)
    assert res["status"] == "SUCCESS"
    assert res["channel"] == "L3_HEADLESS_CLI"
