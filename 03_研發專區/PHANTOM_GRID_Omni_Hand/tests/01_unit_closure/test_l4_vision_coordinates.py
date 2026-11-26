# -*- coding: utf-8 -*-
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "06_Fallback_L4_VisionGUI"))
from screen_vlm_locator import ScreenVLMLocator

def test_screen_vlm_locator():
    vlm = ScreenVLMLocator(screen_res=(1920, 1080))
    res = vlm.locate_element_coordinates("Render_Button", mock_mode=True)
    assert res["status"] == "LOCATED"
    assert res["channel"] == "L4_VISION_FALLBACK"
    assert res["coordinates"] == (960, 540)
