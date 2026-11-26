# -*- coding: utf-8 -*-
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "03_Drivers_L1_Native"))
from blender_py_driver import BlenderPyDriver

def test_blender_bpy_driver():
    driver = BlenderPyDriver()
    res = driver.setup_camera_and_lights("MainScene", mock_live=True)
    assert res["status"] == "SUCCESS"
    assert res["channel"] == "L1_NATIVE_BPY"
    assert len(res["lights"]) == 3
