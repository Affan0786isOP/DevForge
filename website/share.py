"""Redraw share.png from the hero. Build first. Needs Python Playwright and Chromium."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
    page = browser.new_page(viewport={"width": 1200, "height": 630})
    page.goto(Path("dist/index.html").resolve().as_uri())
    page.add_style_tag(content="#links,header>a,#menu,.actions,.instruction,.caption,#scroll,#progress{display:none!important}")
    # No skill count in the image: it is committed, so a number would go stale.
    page.evaluate("document.querySelector('h1').innerHTML = 'Skills for<br> coding agents.'")
    page.evaluate("document.fonts.ready")
    # Let the sparks settle after the first strike.
    page.wait_for_timeout(3500)
    page.screenshot(path="share.png")
    browser.close()
