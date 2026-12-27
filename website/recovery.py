"""Check the recovery pages and conveniences over HTTP. Run after `npm run build`."""

import http.server
import json
import os
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

DIST = Path(__file__).parent / "dist"
BASE = "/DevForge/"  # The default build's address; see SITE_URL in build.js.
STATE = {"fail": None}


class Site(http.server.SimpleHTTPRequestHandler):
    """Stands in for the host: 404.html for missing paths, 5xx or a dropped line on demand."""

    def __init__(self, *args):
        super().__init__(*args, directory=str(DIST))

    def log_message(self, *args):
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "max-age=0, must-revalidate")
        super().end_headers()

    def do_GET(self):
        if STATE["fail"] == "500":
            return self.send_error(500)
        if STATE["fail"] == "drop":
            return self.connection.close()
        self.path = "/" + self.path.removeprefix(BASE)
        path = self.path.split("?")[0].lstrip("/") or "index.html"
        if (DIST / path).is_file():
            return super().do_GET()
        body = (DIST / "404.html").read_bytes()
        self.send_response(404)
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        self.wfile.write(body)


def main():
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Site)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://localhost:{server.server_port}{BASE}"
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM"))
        context = browser.new_context(viewport={"width": 1280, "height": 800})
        context.grant_permissions(["clipboard-read", "clipboard-write"])
        page = context.new_page()
        page.set_default_timeout(5000)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(url)
        page.evaluate("navigator.serviceWorker.ready")
        page.wait_for_function("navigator.serviceWorker.controller")
        page.wait_for_function(
            "async()=>{for(const k of await caches.keys())"
            "if((await(await caches.open(k)).keys()).length>=11)return true}"
        )

        # Recovery pages
        assert page.goto(url + "skills/security-audit").status == 404
        assert page.locator("h1").inner_text() == "This page isn’t here."
        assert page.locator("#guess a").inner_text() == "security-audit"
        page.fill("input", "review my code")
        page.keyboard.press("Enter")
        page.wait_for_url("**/?q=*")
        assert page.input_value("#skills [type=search]") == "review my code"
        STATE["fail"] = "500"
        assert page.goto(url).status == 500
        assert "broke" in page.locator("h1").inner_text()
        assert page.locator("#trace").is_hidden()
        STATE["fail"] = None
        page.click("#again")
        page.wait_for_selector("#strike")
        STATE["fail"] = "drop"
        page.goto(url)
        assert "reach" in page.locator("h1").inner_text()
        page.click("text=Open the saved catalogue")
        page.wait_for_selector("#strike")
        STATE["fail"] = None
        context.set_offline(True)
        page.goto(url + "mcp")
        assert "offline" in page.locator("h1").inner_text()
        page.goto(url)
        assert page.locator("[data-skill]").count() > 100
        page.wait_for_selector("#notice:popover-open")
        context.set_offline(False)

        # Scrolling
        page.goto(url)
        assert page.locator("#top").is_hidden()
        page.mouse.wheel(0, 3000)
        page.wait_for_function("scrollY>2000")
        page.wait_for_selector("#top:not([hidden])")
        assert page.evaluate("new DOMMatrix(getComputedStyle(progress).transform).a") > 0.05
        box = page.locator("#thumb").bounding_box()
        before = page.evaluate("scrollY")
        page.mouse.move(box["x"] + 3, box["y"] + 10)
        page.mouse.down()
        page.mouse.move(box["x"] + 3, box["y"] + 200, steps=4)
        assert page.locator("#hint").inner_text()
        page.mouse.up()
        page.wait_for_function("y=>scrollY>y+500", arg=before)
        page.keyboard.press("t")
        page.wait_for_function("scrollY===0")

        # Shortcuts, and staying out of the way while typing
        page.keyboard.press("?")
        page.wait_for_selector("#keys[open]")
        page.keyboard.press("Escape")
        page.keyboard.press("/")
        assert page.evaluate("document.activeElement.type") == "search"
        page.keyboard.type("st?")
        assert page.input_value("#skills [type=search]") == "st?"
        page.fill("#skills [type=search]", "")
        page.keyboard.press("Escape")
        page.evaluate("document.activeElement.blur()")
        page.keyboard.press("]")
        assert page.evaluate("document.activeElement.classList.contains('family')")

        # Context menu, with the browser's own on Shift
        card = page.locator("[data-skill]").first
        card.scroll_into_view_if_needed()
        card.click(button="right")
        menu = page.locator("#menu-context")
        assert "Copy link" in menu.inner_text()
        page.keyboard.press("ArrowDown")
        page.keyboard.press("Escape")
        assert menu.is_hidden()
        card.click(button="right", modifiers=["Shift"])
        assert menu.is_hidden()
        card.click(button="right")
        menu.get_by_text("Share…").click()
        page.click("#share-copy")
        page.wait_for_selector("#notice:popover-open")
        assert "#" in page.evaluate("navigator.clipboard.readText()")
        page.keyboard.press("Escape")

        # Drawing viewer
        page.locator("[data-view]").first.click()
        first = page.locator("#art-title").inner_text()
        page.keyboard.press("ArrowRight")
        assert page.locator("#art-title").inner_text() != first
        page.click("#art-zoom")
        assert page.locator("#art.zoomed").count() == 1
        page.keyboard.press("Escape")
        assert page.locator("#lightbox").is_hidden()

        graph = json.loads(page.locator('script[type="application/ld+json"]').text_content())["@graph"]
        items = next(n for n in graph if n["@type"] == "CollectionPage")["mainEntity"]
        assert items["numberOfItems"] == len(items["itemListElement"]) == page.locator("[data-skill]").count()

        # Pull to refresh
        phone = browser.new_context(viewport={"width": 390, "height": 844}, has_touch=True, is_mobile=True)
        page = phone.new_page()
        page.set_default_timeout(5000)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(url)
        assert page.locator("#scroll").is_hidden()
        page.evaluate("window.old=true")
        cdp = phone.new_cdp_session(page)

        def touch(kind, y=None):
            points = [] if y is None else [{"x": 200, "y": y}]
            cdp.send("Input.dispatchTouchEvent", {"type": kind, "touchPoints": points})

        touch("touchStart", 200)
        for y in range(220, 460, 20):
            touch("touchMove", y)
        assert page.locator("#pull.ready").count() == 1
        with page.expect_navigation():
            touch("touchEnd")
        assert page.evaluate("window.old") is None
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        assert not errors, errors
        browser.close()
    print("Recovery and convenience checks passed")


if __name__ == "__main__":
    main()
