# -*- coding: utf-8 -*-
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "08_Audit_and_Safety"))
from zdr_process_scrubber import ZDRProcessScrubber

def test_zdr_double_pass_scrub():
    buf = bytearray(b"CLASSIFIED_TOP_SECRET_IPC_DATA_12345")
    report = ZDRProcessScrubber.scrub_buffer(buf)
    assert report["zdr_cleared"] is True
    assert report["remnant_mb"] == 0.00
    assert all(b == 0 for b in buf)
