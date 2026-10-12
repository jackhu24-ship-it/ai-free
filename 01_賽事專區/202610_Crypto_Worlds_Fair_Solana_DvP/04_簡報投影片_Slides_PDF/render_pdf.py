"""
Convert slides.html to high-resolution vector PDF using Playwright
"""

import os
from playwright.sync_api import sync_playwright

def render_slides_pdf():
    html_file = r"G:\我的雲端硬碟\260803_opencode\01_賽事專區\202610_Crypto_Worlds_Fair_Solana_DvP\04_簡報投影片_Slides_PDF\slides.html"
    out_pdf = r"G:\我的雲端硬碟\260803_opencode\01_賽事專區\202610_Crypto_Worlds_Fair_Solana_DvP\04_簡報投影片_Slides_PDF\PHANTOM_GRID_Solana_DvP_Slides.pdf"
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        page.goto(f"file:///{html_file.replace(os.sep, '/')}", wait_until="networkidle")
        page.pdf(
            path=out_pdf,
            width="1920px",
            height="1440px",
            print_background=True,
            margin={"top": "0px", "right": "0px", "bottom": "0px", "left": "0px"}
        )
        browser.close()
    try:
        print(f"[OK] PDF rendered successfully: {out_pdf}")
    except Exception:
        pass

if __name__ == "__main__":
    render_slides_pdf()
