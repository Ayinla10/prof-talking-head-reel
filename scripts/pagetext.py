import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b = pw.chromium.launch(channel="msedge"); pg = b.new_page()
    pg.goto(sys.argv[1], wait_until="domcontentloaded", timeout=60000); pg.wait_for_timeout(4000)
    open(sys.argv[2], "w", encoding="utf-8").write(pg.title() + "\n\n" + pg.inner_text("body")); b.close()
