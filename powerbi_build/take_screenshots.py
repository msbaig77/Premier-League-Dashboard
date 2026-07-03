"""Takes high-res screenshots of all 3 dashboard pages using Playwright."""
from playwright.sync_api import sync_playwright
from pathlib import Path

URL = "http://localhost:8765/dashboard.html"
OUT = Path(__file__).parent / "screenshots"

pages = [
    ("1_league_table.png",    f"{URL}?page=p1",                         1440, 1000),
    ("2_team_deep_dive.png",  f"{URL}?page=p2&team=Liverpool",          1440, 1500),
    ("3_league_trends.png",   f"{URL}?page=p3",                         1440, 1100),
]

with sync_playwright() as p:
    browser = p.chromium.launch()
    for fname, url, w, h in pages:
        page = browser.new_page(viewport={"width": w, "height": h})
        page.goto(url, wait_until="networkidle")
        page.wait_for_timeout(1500)  # let charts animate
        # for league table: ensure All Teams tab is active
        if "page=p1" in url:
            page.locator('.zone-tab[data-zone="ALL"]').click()
            page.wait_for_timeout(300)
        path = str(OUT / fname)
        page.screenshot(path=path, full_page=False)
        print(f"Saved {fname}")
        page.close()
    browser.close()
