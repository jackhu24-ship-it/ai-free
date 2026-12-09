# -*- coding: utf-8 -*-
"""Capture REAL assets for the VerifiVault demo video (no fabrication)."""
import os, sys, json, shutil, subprocess, threading, functools, http.server, glob

ROOT = r"G:\我的雲端硬碟\260803_opencode"
SBX  = r"C:\Users\user\AppData\Local\Temp\opencode\vv_demo\sbx"
PORT = 8899

def find_competition():
    cands = glob.glob(os.path.join(ROOT, "01_*", "202612_DoraHacks_Terminal3_Agent_Micro_Grant"))
    if not cands:
        raise SystemExit("competition folder not found")
    return cands[0]

def main():
    comp = find_competition()
    print("COMP:", comp)
    if os.path.isdir(SBX):
        shutil.rmtree(SBX)
    os.makedirs(SBX, exist_ok=True)

    src = os.path.join(comp, "02_SourceCode")
    shutil.copytree(src, os.path.join(SBX, "code"))
    shutil.copytree(os.path.join(comp, "06_LiveApp"), os.path.join(SBX, "06_LiveApp"))
    shutil.copytree(os.path.join(src, "dist"), os.path.join(SBX, "dist"))

    # --- 1. real node verification run -------------------------------------
    r = subprocess.run(["node", "tests/verify_wasm.mjs"], cwd=os.path.join(SBX, "code"),
                       capture_output=True, text=True, shell=False)
    out = (r.stdout or "") + (r.stderr or "")
    with open(os.path.join(SBX, "node_test_output.txt"), "w", encoding="utf-8") as f:
        f.write(out)
    print("NODE rc=", r.returncode)
    print(out)

    # --- 2. serve + real browser screenshots --------------------------------
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=SBX)
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), handler)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

    from playwright.sync_api import sync_playwright
    url = f"http://127.0.0.1:{PORT}/06_LiveApp/index.html"
    shots = {}
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page(viewport={"width": 1100, "height": 860}, device_scale_factor=2)
        page.goto(url, wait_until="load")
        page.wait_for_timeout(1200)
        print("READY TEXT:", page.inner_text("#out")[:120])

        def run_and_shot(name, age=29, kyc=2, bal=250000, pii=0, step=1):
            page.fill("#age", str(age)); page.fill("#kyc", str(kyc))
            page.fill("#bal", str(bal)); page.fill("#step", str(step))
            page.select_option("#pii", str(pii))
            page.click("#run")
            page.wait_for_timeout(350)
            path = os.path.join(SBX, name)
            page.locator(".card").screenshot(path=path)
            page.screenshot(path=os.path.join(SBX, name.replace(".png", "_full.png")), full_page=True)
            print(name, "->", page.inner_text("#out").replace("\n", " ")[:160])
            return path

        shots["allow"] = run_and_shot("shot_allow.png", pii=0, step=1)
        shots["deny_pii"] = run_and_shot("shot_deny_pii.png", pii=1, step=1)
        shots["deny_loop"] = run_and_shot("shot_deny_loop.png", pii=0, step=11)
        page.locator(".card").screenshot(path=os.path.join(SBX, "shot_default.png"))
        browser.close()

    with open(os.path.join(SBX, "capture_manifest.json"), "w", encoding="utf-8") as f:
        json.dump({"comp": comp, "shots": shots, "node_rc": r.returncode}, f, indent=1)
    print("DONE")

if __name__ == "__main__":
    main()
