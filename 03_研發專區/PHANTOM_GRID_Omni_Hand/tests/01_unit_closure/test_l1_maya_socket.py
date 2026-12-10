# -*- coding: utf-8 -*-
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "03_Drivers_L1_Native"))
from maya_commandport_driver import MayaCommandPortDriver

def test_maya_commandport_driver():
    driver = MayaCommandPortDriver()
    res = driver.execute_command("cmds.polySphere()", mock_live=True)
    assert res["status"] == "SUCCESS"
    assert res["channel"] == "L1_NATIVE_SOCKET"
    assert res["latency_ms"] < 1.0
