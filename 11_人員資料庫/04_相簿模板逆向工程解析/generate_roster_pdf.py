import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

async def render_pdf():
    work_dir = Path(r"C:\Users\user\.gemini\antigravity\worktrees\260803_opencode\start_coding_session")
    html_path = work_dir / "scratch" / "roster_pdf_template.html"
    
    # Target 1: 11_人員資料庫 in G:\我的雲端硬碟\260803_opencode
    target_vault = Path(r"G:\我的雲端硬碟\260803_opencode\11_人員資料庫")
    target_vault.mkdir(parents=True, exist_ok=True)
    pdf_vault = target_vault / "PHANTOMGRID_全軍23員官方正式造冊檔案.pdf"

    # Target 2: 11_📸_PHANTOMGRID_開源戰隊寫真相冊 in AI產出成品總庫
    target_album = Path(r"G:\我的雲端硬碟\AI產出成品總庫\11_📸_PHANTOMGRID_開源戰隊寫真相冊")
    target_album.mkdir(parents=True, exist_ok=True)
    pdf_album = target_album / "PHANTOMGRID_全軍23員官方正式造冊檔案.pdf"

    # Target 3: local workspace 11_人員資料庫
    target_local = work_dir / "11_人員資料庫"
    target_local.mkdir(parents=True, exist_ok=True)
    pdf_local = target_local / "PHANTOMGRID_全軍23員官方正式造冊檔案.pdf"

    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        await page.goto(html_path.resolve().as_uri(), wait_until="networkidle")
        
        pdf_bytes = await page.pdf(
            format="A4",
            print_background=True,
            margin={"top": "0mm", "bottom": "0mm", "left": "0mm", "right": "0mm"}
        )
        await browser.close()

    pdf_vault.write_bytes(pdf_bytes)
    pdf_album.write_bytes(pdf_bytes)
    pdf_local.write_bytes(pdf_bytes)
    print(f"SUCCESS: Generated PDF ({len(pdf_bytes)} bytes)")
    print(f"  -> Vault 11庫: {pdf_vault}")
    print(f"  -> Album 11庫: {pdf_album}")
    print(f"  -> Local 11庫: {pdf_local}")

if __name__ == "__main__":
    asyncio.run(render_pdf())
