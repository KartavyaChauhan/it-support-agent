"""Step 1: deterministic Playwright check — panel must be running."""

from playwright.async_api import async_playwright


async def run_smoke(base_url: str) -> None:
    """
    Open login, submit admin credentials, assert dashboard and users table load.
    Requires: Flask app running at base_url (e.g. python admin_panel/app.py).
    """
    base = base_url.rstrip("/")
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        try:
            page = await browser.new_page()
            await page.goto(f"{base}/login", wait_until="domcontentloaded", timeout=20000)
            await page.fill("#username-input", "admin")
            await page.fill("#password-input", "admin123")
            await page.click("#login-submit-btn")
            await page.wait_for_url("**/dashboard**", timeout=20000)
            heading = await page.locator("#page-heading-dashboard").inner_text()
            if "dashboard" not in heading.lower():
                raise AssertionError(f"Unexpected dashboard heading: {heading!r}")
            await page.click("#nav-view-all-users-link")
            await page.wait_for_url("**/users**", timeout=15000)
            await page.wait_for_selector("#users-table", timeout=10000)
            rows = await page.locator("#users-table-body tr").count()
            if rows < 1:
                raise AssertionError("Expected at least one user row in #users-table-body")
        finally:
            await browser.close()
    print("OK: smoke passed (login -> dashboard -> users table).")
