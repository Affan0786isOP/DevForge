"""Build first, then run with Python Playwright and Chromium."""
import os
import re
import subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

url = Path("dist/index.html").resolve().as_uri()
# The inventory comes from the routing policy, so adding a skill changes no number here.
count = "import('./data.js').then(d=>{const s=d.load().skills;console.log(s.length,new Set(s.map(x=>x.group)).size)})"
total, families = map(int, subprocess.check_output(["node", "-e", count], text=True).split())
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
    p = browser.new_page(has_touch=True)
    p.set_default_timeout(3000)
    errors = []
    p.on("pageerror", lambda error: errors.append(str(error)))
    p.goto(url)
    p.evaluate("document.fonts.ready")
    find = p.locator
    fonts = re.findall(r"url\((fonts/[^)]+)\)", Path("dist/style.css").read_text())
    preloads = find("link[rel=preload][as=font][crossorigin]").evaluate_all("els=>els.map(el=>el.getAttribute('href'))")
    assert len(fonts) == 2 and sorted(fonts) == sorted(preloads), (fonts, preloads)
    # If a font never arrives, the stand-in must take almost the same space.
    late = browser.new_page(viewport={"width": 390, "height": 844})
    late.route("**/app.js*", lambda route: route.abort())
    late.goto(url, wait_until="commit")
    expect(late.locator("#links")).not_to_be_visible()
    late.close()
    slow = browser.new_page(viewport={"width": 390, "height": 844})
    slow.goto(url)
    slow.evaluate("document.fonts.ready")
    size = """() => ['h1', '.instruction'].map((s) => {
      const r = document.createRange()
      r.selectNodeContents(document.querySelector(s))
      return r.getBoundingClientRect().width
    })"""
    real = slow.evaluate(size)
    slow.route("**/*.woff2", lambda route: route.abort())
    slow.reload()
    slow.wait_for_timeout(300)
    for a, b in zip(real, slow.evaluate(size)):
        assert abs(a - b) / a < 0.08, (a, b)
    slow.close()
    icon = find("link[rel=icon]").get_attribute("href")
    assert Path("dist", icon).is_file(), icon
    assert find(".family:visible").count() == families
    assert find(".card:visible").count() == total
    # Fixed-screen stages use a 1280x720 design space, independent of the
    # physical viewport. Mobile remains ordinary, unzoomed document flow.
    geometry = """() => {
      const rect = (s) => document.querySelector(s).getBoundingClientRect()
      const shell = document.querySelector('.page-shell')
      const hero = rect('.hero')
      const center = (r) => ({x: r.x + r.width / 2, y: r.y + r.height / 2})
      const origin = center(hero)
      const zoom = shell ? Number(getComputedStyle(shell).zoom) : 1
      return {
        zoom, hasZoom: !!shell?.style.zoom,
        header: rect('header').height / zoom,
        heroEnd: rect('#how').top,
        howHeight: rect('#how').height,
        skillsHeight: rect('#skills').height,
        titleSize: parseFloat(getComputedStyle(document.querySelector('h1')).fontSize),
        title: ['h1', '.hero > p:not(.instruction)', '#start', '#line', '.forge'].map(s => {
          const r = rect(s), c = center(r)
          return [(c.x-origin.x)/zoom, (c.y-origin.y)/zoom, r.width/zoom, r.height/zoom]
        }),
        // This link sizes to its text; compare its position and tap height,
        // not the glyph-dependent intrinsic width at a fractional zoom.
        explore: [(rect('.explore').left-origin.x)/zoom,
          (center(rect('.explore')).y-origin.y)/zoom, rect('.explore').height/zoom],
      }
    }"""
    p.set_viewport_size({"width": 1280, "height": 720})
    p.evaluate("scrollTo(0, 0)")
    baseline = p.evaluate(geometry)
    assert baseline["zoom"] == 1
    assert find("h1").evaluate("el=>Math.round(el.offsetHeight/parseFloat(getComputedStyle(el).lineHeight))") == 2
    for w, h in [(768, 800), (800, 800), (801, 800), (900, 800),
                 (1024, 800), (1280, 720), (1280, 800), (1366, 768),
                 (1440, 900), (1920, 1080), (2560, 1440), (3840, 2160),
                 (3440, 1440), (1920, 600)]:
        p.set_viewport_size({"width": w, "height": h})
        p.evaluate("scrollTo(0, 0)")
        scale = min(w / 1280, h / 720)
        p.wait_for_function("""([s, h]) => {
          const shell = document.querySelector('.page-shell')
          return Math.abs(Number(getComputedStyle(shell).zoom)-s)<1e-5 &&
            Math.abs(parseFloat(shell.style.getPropertyValue('--stage-height'))-h/s)<1e-5
        }""", arg=[scale, h])
        m = p.evaluate(geometry)
        # The extra legacy breakpoints exercise fractional zoom. Chromium rounds
        # physical rects before normalization; allow the same .05 physical px
        # there, while retaining the original design-space tolerance elsewhere.
        normalized_tolerance = max(0.05, 0.05 / scale) if w in (800, 801, 900, 1024) else 0.05
        assert abs(m["zoom"] - scale) < 1e-5, (w, h, m)
        assert abs(m["heroEnd"] - h) <= 0.05, (w, h, m)
        assert abs(m["howHeight"] - h) <= 0.05, (w, h, m)
        assert m["skillsHeight"] >= h - 0.05, (w, h, m)
        assert abs(m["header"] - baseline["header"]) <= normalized_tolerance, (w, h, m)
        assert m["titleSize"] == baseline["titleSize"]
        assert find("#start").evaluate("el=>el.offsetHeight>=44")
        assert find(".hero").evaluate("el=>el.clientWidth-2*parseFloat(getComputedStyle(el).paddingLeft)<=1121")
        for actual, original in zip(m["title"], baseline["title"]):
            assert all(abs(a - b) <= normalized_tolerance for a, b in zip(actual, original)), (w, h, actual, original)
        assert all(abs(a-b) <= normalized_tolerance for a,b in zip(m["explore"],baseline["explore"])), (w,h,m["explore"])
        assert find("#menu").is_hidden()
        assert p.evaluate("document.documentElement.scrollWidth<=innerWidth"), (w, h)
        # SVG paths are expressed in unscaled SVG coordinates; compare their
        # physical endpoints with the node edges after each resize.
        p.wait_for_function("""() => {
          const nodes = ['#ask', '#hub', '#families [aria-pressed=true]', '#pick', '#done']
            .map(s => document.querySelector(s).getBoundingClientRect())
          const close = (point, x, y) => Math.abs(point.x-x)<=.05 && Math.abs(point.y-y)<=.05
          return [...document.querySelectorAll('.live')].every((path, i) => {
            const a = nodes[i], b = nodes[i+1], matrix = path.getScreenCTM()
            const start = path.getPointAtLength(0).matrixTransform(matrix)
            const end = path.getPointAtLength(path.getTotalLength()).matrixTransform(matrix)
            return close(start, a.right, (a.top+a.bottom)/2) &&
              close(end, b.left, (b.top+b.bottom)/2)
          })
        }""")
    for w, h in [(390, 844), (1440, 900)]:
        p.set_viewport_size({"width": w, "height": h})
        p.evaluate("scrollTo(0, 0)")
        expected_zoom = min(w / 1280, h / 720) if w >= 768 else 1
        p.wait_for_function("""s => Math.abs(Number(getComputedStyle(
            document.querySelector('.page-shell')).zoom)-s)<1e-5""", arg=expected_zoom)
        if w < 768:
            expect(find("#menu")).to_be_visible()
            expect(find(".find kbd")).to_be_hidden()
        assert p.evaluate("document.documentElement.scrollWidth<=innerWidth"), (w, h)
        for sel in [".explore", "#line"]:
            box = find(sel).bounding_box()
            assert box and box["y"] >= 0 and box["y"] + box["height"] <= h, (sel, w, h, box)
        how_p = find("#how p").bounding_box()
        graph = find(".graph").bounding_box()
        assert how_p["y"] + how_p["height"] <= graph["y"], (w, h, how_p, graph)
    for w in [320, 360, 390, 430, 600, 767]:
        p.set_viewport_size({"width": w, "height": 800})
        p.wait_for_function("!document.querySelector('.page-shell').hasAttribute('data-baseline') && !document.querySelector('.page-shell').style.zoom")
        assert p.evaluate(geometry)["zoom"] == 1, w
        expect(find("#menu")).to_be_visible()
        assert p.evaluate("document.documentElement.scrollWidth<=innerWidth"), w
        assert find("h1").evaluate("el=>Math.round(el.offsetHeight/parseFloat(getComputedStyle(el).lineHeight))") == 2, w
        assert find("#start").evaluate("el=>el.getBoundingClientRect().height>=44")
        for section in ["#how", "#skills"]:
            assert find(section).evaluate("el=>el.getBoundingClientRect().height>=innerHeight"), (section, w)
        assert find("#how").evaluate("el=>el.getBoundingClientRect().top + scrollY>=innerHeight-2"), w
        assert find(".hero").evaluate("el=>el.clientWidth-2*parseFloat(getComputedStyle(el).paddingLeft)<=1121")
        p.wait_for_function("""() => {
          const path = document.querySelector('.edges')
          const r = document.querySelector('#ask').getBoundingClientRect()
          const point = path.getPointAtLength(0).matrixTransform(path.getScreenCTM())
          return Math.abs(point.x - (r.left+r.right)/2) <= .05 &&
            Math.abs(point.y - r.bottom) <= .05
        }""")
    p.set_viewport_size({"width": 1920, "height": 1080})
    p.wait_for_function("Number(getComputedStyle(document.querySelector('.page-shell')).zoom)===1.5")
    # A future view that needs exact 1:1 browser coordinates can opt out.
    p.evaluate("""() => {
      document.querySelector('.page-shell').setAttribute('data-disable-scaling', '')
      dispatchEvent(new Event('resize'))
    }""")
    assert p.evaluate(geometry)["zoom"] == 1
    assert not p.evaluate(geometry)["hasZoom"]
    p.evaluate("""() => {
      document.querySelector('.page-shell').removeAttribute('data-disable-scaling')
      dispatchEvent(new Event('resize'))
    }""")
    assert p.evaluate(geometry)["zoom"] == 1.5
    find('[data-skill="security-audit"]').press("Enter")
    expect(find("#panel")).to_be_visible()
    assert find("#panel").evaluate("el=>el.getBoundingClientRect().width===460 && getComputedStyle(el).zoom==='1'")
    p.keyboard.press("Escape")
    expect(find("#panel")).not_to_be_visible()
    # Every family rail link lands on its chapter, clear of the sticky rail.
    for name in ["QualityForge", "Standalone", "UIForge"]:
        find(f'#rail a[href="#{name}"]').click()
        p.wait_for_function("""name => {
          const top = document.getElementById(name).getBoundingClientRect().top
          return Math.abs(top - document.querySelector('#rail').getBoundingClientRect().bottom) < 3
        }""", arg=name)
        expect(find("#rail [aria-current]")).to_have_text(name)
    row = find('[data-skill="security-audit"]')
    row.press("Enter")
    expect(find("#panel h2")).to_be_focused()
    p.keyboard.press("Escape")
    expect(find("#panel")).not_to_be_visible()
    expect(row).to_be_focused()
    row.press("Enter")
    assert p.url.endswith("#security-audit")
    p.evaluate("Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async t=>window.copied=t}})")
    find("#panel button.copy").click()
    assert p.evaluate("window.copied").endswith("use its security-audit skill.")
    # Related skills swap the panel; one step back still returns to the page.
    find("#related a").first.click()
    expect(find("#panel h2")).not_to_have_text("security-audit")
    assert find("#related a").count() == 4
    p.go_back()
    expect(find("#panel")).not_to_be_visible()
    row.press("Enter")
    p.go_back()
    expect(row).to_be_focused()
    p.go_forward()
    expect(find("#panel")).to_be_visible()
    find("#close").click()
    expect(find("#panel")).not_to_be_visible()
    find("#start").click()
    assert p.evaluate("window.copied").endswith("start with AutoForge.")
    p.evaluate("Object.defineProperty(navigator,'clipboard',{value:null})")
    find("#start").click()
    assert p.evaluate("getSelection().toString()") == find("#line").inner_text()
    search = find("input[type=search]")
    search.fill("xyz" * 300)
    expect(find("#empty")).to_be_visible()
    find("#empty button").click()
    search.fill("QualityForge")
    expect(find("[data-skill]:visible")).to_have_count(find("#QualityForge .card").count())
    search.fill("comprehensive security guidance")
    expect(row).to_be_visible()
    search.fill("animation performance")
    find("form button[type=button] + button").click()
    expect(find("[data-skill]:focus")).to_have_count(1)
    find("#clear").click()
    expect(find("[data-skill]:visible")).to_have_count(total)
    assert find(".family").evaluate_all("els=>els.map(e=>e.id)") == find("#rail a").evaluate_all("els=>els.map(e=>e.textContent)")
    # Everyday phrases put the right skill first.
    for phrase, first in [("I want to review my code", "code-review-workflow"),
                          ("Write tests", "test-driven-development"),
                          ("dark mode", "dark-mode-engineering"),
                          ("is my app secure? security audit", "security-audit"),
                          ("make my animations faster", "animation-performance")]:
        search.fill(phrase)
        assert find("[data-skill]:visible").first.get_attribute("data-skill") == first, phrase
    for idea in find("#ideas button").all():
        idea.click()
        assert find("[data-skill]:visible").count() > 0
        assert find("#results").inner_text()
    p.keyboard.press("Control+k")
    expect(search).to_be_focused()
    find("#clear").click()
    # The installer command and folder follow the chosen agent.
    for host, dest in [("codex", ".agents/skills"), ("antigravity", ".agent/skills"), ("claude", ".claude/skills")]:
        find(f'label:has([value={host}])').click()
        assert f"--host {host} --project" in find("#install").inner_text()
        expect(find("#dest")).to_have_text(dest)
    # One spark per skill. Hovering names it and clicking opens it.
    f = browser.new_page(viewport={"width": 1440, "height": 900})
    f.on("pageerror", lambda error: errors.append(str(error)))
    f.goto(url)
    assert f.evaluate("n => sparks.length === n && new Set(sparks.map(s => s.a)).size === n", total)
    f.wait_for_timeout(2600)
    f.locator("#still").click()
    # The canvas covers the hero exactly and the sparks are centred on the anvil,
    # whatever the window does. Pointing at any spark names that spark.
    for w, h in [(1920, 950), (1536, 730), (1440, 900)]:
        f.set_viewport_size({"width": w, "height": h})
        f.wait_for_timeout(1900)
        off = f.evaluate("""() => {
          const h = hero.getBoundingClientRect(), c = canvas.getBoundingClientRect(), a = strike.getBoundingClientRect()
          const xs = sparks.map((s) => s.x)
          const middle = (Math.min(...xs) + Math.max(...xs)) / 2
          return [c.left - h.left, c.width - h.width, c.height - h.height,
            h.left + stage.x * baselineScale - (a.left + a.width * 0.493), (middle - stage.x) / 5]
        }""")
        assert max(map(abs, off)) < 1.5, (w, h, off)
        spots = f.evaluate("""() => {
          const r = canvas.getBoundingClientRect()
          return sparks.map((s) => [r.left + s.x / stage.w * r.width, r.top + s.y / stage.h * r.height, s.a.dataset.name])
        }""")
        for x, y, name in spots[:: 1 if w == 1440 else 9]:
            f.mouse.move(x, y)
            assert f.evaluate("hot?.a.dataset.name") == name, (w, name)
        f.wait_for_timeout(300)
        label = f.evaluate("""() => {
          const t = tip.getBoundingClientRect(), c = canvas.getBoundingClientRect()
          const point = parseFloat(tip.style.getPropertyValue('--point')) * baselineScale
          return t.left + t.width / 2 + point - (c.left + hot.x / stage.w * c.width)
        }""")
        assert abs(label) < 1.5, (w, label)
    at = f.evaluate("""() => {
      const s = sparks.find((s) => s.a.dataset.skill === 'seo-audit')
      const r = hero.getBoundingClientRect()
      return [r.left + s.x * baselineScale, r.top + s.y * baselineScale]
    }""")
    f.mouse.move(*at)
    expect(f.locator("#tip strong")).to_have_text("seo-audit")
    f.mouse.click(*at)
    expect(f.locator("#panel h2")).to_have_text("seo-audit")
    f.locator("#close").click()
    expect(f.locator("#strike")).to_be_focused()
    # Paused sparks stop drawing once the pointer leaves.
    f.mouse.move(5, 5)
    f.wait_for_function("frame === 0")
    f.close()
    for size in [(1440, 900), (390, 844)]:
        g = browser.new_page(viewport={"width": size[0], "height": size[1]})
        g.goto(url)
        first = g.locator("#pick").inner_text()
        g.evaluate("document.querySelector('#how').scrollIntoView()")
        g.wait_for_function("[...document.querySelectorAll('.live')].every(el=>el.getAnimations().length===1)")
        expect(g.locator("#pick")).not_to_have_text(first, timeout=8000)
        g.locator("#families button", has_text="VoiceForge").click()
        expect(g.locator("#play")).to_have_text("Play")
        expect(g.locator("#families [aria-pressed=true]")).to_have_text("VoiceForge")
        g.wait_for_timeout(1800)
        assert g.locator(".node.on").count() == 5
        g.wait_for_timeout(2800)
        expect(g.locator("#pick")).to_have_text("blader-rewrite")
        g.locator("#pick").click()
        expect(g.locator("#panel h2")).to_have_text("blader-rewrite")
        g.locator("#close").click()
        expect(g.locator("#pick")).to_be_focused()
        g.close()
    p.set_viewport_size({"width": 390, "height": 844})
    p.emulate_media(reduced_motion="reduce")
    p.goto(url + "#unknown")
    expect(find("#panel")).not_to_be_visible()
    find("#menu").tap()
    find("#links a").first.tap()
    expect(find("#menu")).to_have_attribute("aria-expanded", "false")
    row.scroll_into_view_if_needed()
    y = p.evaluate("scrollY")
    row.tap()
    expect(find("#panel")).to_be_visible()
    assert p.evaluate("document.getAnimations().length===0")
    expect(find("#play")).to_be_hidden()
    expect(find("#still")).to_be_hidden()
    assert p.evaluate("frame === 0")
    assert find(".node.on").count() == 5
    find("#close").tap()
    expect(row).to_be_focused()
    p.wait_for_function("y=>Math.abs(scrollY-y)<2", arg=y)
    for width in [320, 1280]:
        p.set_viewport_size({"width": width, "height": 720})
        assert p.evaluate("""() => {
          for (const a of document.querySelectorAll('[data-skill]')) {
            a.click()
            const d=document.querySelector("#panel")
            if (!d.open || d.scrollWidth>d.clientWidth ||
                d.querySelector('h2').textContent!==a.dataset.name) return false
          }
          return true
        }"""), width
    for width, height in [(1280, 720), (390, 844), (320, 640)]:
        page = browser.new_page(viewport={"width": width, "height": height})
        page.goto(url + "#mobile-native")
        page.evaluate("document.fonts.ready")
        assert "`" not in page.locator("#description").inner_text()
        assert ".agent/skills/AnimForge/SKILL.md" in page.locator("#description").inner_text()
        box = page.locator("#panel .copy").bounding_box()
        assert box["y"] >= 0 and box["y"] + box["height"] <= height, (width, box)
        page.locator("#file").focus()
        file = page.locator("#file").bounding_box()
        assert file["height"] >= 44, file
        assert file["y"] + file["height"] <= page.locator(".action").bounding_box()["y"], width
        # Text tops, not boxes: the link has extra tap padding.
        assert page.evaluate("""() => {
          const top = (el) => {
            const r = document.createRange()
            r.selectNodeContents(el)
            return r.getClientRects()[0].top
          }
          const link = document.querySelector('#file')
          return Math.abs(top(link) - top(link.closest('dd').previousElementSibling)) < 2
        }"""), width
        page.close()
    for width in [320, 390, 1280]:
        p.set_viewport_size({"width": width, "height": 800})
        assert p.evaluate("""() => {
          const el = document.querySelector('footer p')
          const r = document.createRange()
          r.selectNodeContents(el)
          const tops = [...new Set([...r.getClientRects()].map((x) => Math.round(x.top)))]
            .sort((a, b) => a - b)
          const height = parseFloat(getComputedStyle(el).lineHeight)
          return tops.length > 1 &&
            tops.slice(1).every((top, i) => Math.abs(top - tops[i] - height) < 2)
        }"""), width
    direct = browser.new_page()
    direct.goto(url + "#security-audit")
    expect(direct.locator("#panel h2")).to_have_text("security-audit")
    direct.locator("#close").click()
    expect(direct.locator("#panel")).not_to_be_visible()
    plain = browser.new_page(java_script_enabled=False)
    plain.goto(url)
    expect(plain.locator('a[data-skill][href^="https://github.com/"]:visible')).to_have_count(total)
    # Browser zoom keeps the window its size while the CSS viewport shrinks and
    # devicePixelRatio grows. set_viewport_size resizes the window too, so it
    # cannot imitate that: override the metrics of an unsized page instead.
    sizes = """sels => sels.map((s) => {
      const node = document.createTreeWalker(document.querySelector(s), NodeFilter.SHOW_TEXT,
        (n) => n.textContent.trim() ? 1 : 2).nextNode()
      const r = document.createRange(), i = node.textContent.search(/\\S/)
      r.setStart(node, i)
      r.setEnd(node, i + 1)
      return r.getBoundingClientRect().height * devicePixelRatio
    })"""
    text = ["h1", ".hero > p:not(.instruction)", "#line", "#how p", ".find h2"]
    for width, height in [(1280, 800), (1366, 768), (1920, 1080), (2560, 1440)]:
        z = browser.new_page(no_viewport=True, reduced_motion="reduce")
        z.set_default_timeout(5000)
        z.on("pageerror", lambda error: errors.append(str(error)))
        window = z.context.new_cdp_session(z)
        previous = start = None
        for zoom in [1, 1.1, 1.25, 1.5, 1.75, 2]:
            at = (width, zoom)
            window.send("Emulation.setDeviceMetricsOverride", {
                "width": round(width / zoom), "height": round(height / zoom),
                "screenWidth": width, "screenHeight": height,
                "deviceScaleFactor": zoom, "mobile": False})
            if not previous:
                window.send("Browser.setWindowBounds", {
                    "windowId": window.send("Browser.getWindowForTarget")["windowId"],
                    "bounds": {"width": width, "height": height}})
                z.goto(url)
            else:
                z.reload()
            z.evaluate("document.fonts.ready")
            assert z.evaluate("outerWidth") == width, (at, "window resized")
            if zoom == 1:
                assert z.evaluate("""Math.abs(getComputedStyle(document.querySelector('.page-shell')).zoom
                  - Math.min(innerWidth / 1280, innerHeight / 720)) < 1e-4"""), at
            now = z.evaluate(sizes, text)
            if previous:
                assert all(b > 1.02 * a for a, b in zip(previous, now)), (at, previous, now)
            previous, start = now, start or now
            assert z.evaluate("document.documentElement.scrollWidth <= innerWidth"), at
        assert all(b >= 1.8 * a for a, b in zip(start, now)), (width, start, now)
        # At 200% every window here is in the stacked layout.
        z.locator("#menu").click()
        z.locator('#links a[href="#how"]').click()
        expect(z.locator("#links")).not_to_be_visible()
        z.locator("input[type=search]").fill("security audit")
        z.locator('[data-skill="security-audit"]').press("Enter")
        expect(z.locator("#panel")).to_be_visible()
        assert z.locator("#panel").evaluate("""el => {
          const r = el.getBoundingClientRect()
          return r.left >= -1 && r.right <= innerWidth + 1 &&
            r.top >= -1 && r.bottom <= innerHeight + 1 && el.scrollWidth <= el.clientWidth
        }"""), width
        z.close()
    # Firefox multiplies outerWidth by page zoom, so zoom cannot be detected.
    # It must use plain responsive flow and still enlarge text at every step.
    firefox_text = ["h1", ".hero > p:not(.instruction)", "#line", "#how p",
                    ".find h2", "#setup h2", "#questions h2", ".head h3",
                    "header .brand", ".tagline"]
    firefox_ua = "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:159.0) Gecko/20100101 Firefox/159.0"
    for width, height in [(1280, 800), (1366, 768), (1920, 1080), (2560, 1440)]:
        fc = browser.new_context(viewport=None, reduced_motion="reduce", user_agent=firefox_ua)
        fc.add_init_script("Object.defineProperty(window,'outerWidth',{get:()=>innerWidth,configurable:true})")
        z = fc.new_page()
        z.set_default_timeout(5000)
        z.on("pageerror", lambda error: errors.append(str(error)))
        window = fc.new_cdp_session(z)
        previous = start = None
        for zoom in [1, 1.1, 1.25, 1.5, 1.75, 2]:
            at = ("firefox", width, zoom)
            window.send("Emulation.setDeviceMetricsOverride", {
                "width": round(width / zoom), "height": round(height / zoom),
                "screenWidth": width, "screenHeight": height,
                "deviceScaleFactor": zoom, "mobile": False})
            if not previous:
                window.send("Browser.setWindowBounds", {
                    "windowId": window.send("Browser.getWindowForTarget")["windowId"],
                    "bounds": {"width": width, "height": height}})
                z.goto(url)
            else:
                z.reload()
            z.evaluate("document.fonts.ready")
            assert z.evaluate("""() => {
              const shell = document.querySelector('.page-shell')
              return !shell.hasAttribute('data-baseline') &&
                shell.hasAttribute('data-no-zoom-detect') &&
                !shell.style.zoom && getComputedStyle(shell).zoom === '1'
            }"""), at
            now = z.evaluate(sizes, firefox_text)
            if previous:
                assert all(b > 1.02 * a for a, b in zip(previous, now)), (at, previous, now)
            previous, start = now, start or now
            assert z.evaluate("document.documentElement.scrollWidth <= innerWidth"), at
        assert all(b >= 1.8 * a for a, b in zip(start, now)), ("firefox", width, start, now)
        if width in (1280, 1366):
            z.locator("#menu").click()
            z.locator('#links a[href="#how"]').click()
            expect(z.locator("#links")).not_to_be_visible()
            z.locator("input[type=search]").fill("security audit")
            z.locator('[data-skill="security-audit"]').press("Enter")
            expect(z.locator("#panel")).to_be_visible()
            assert z.locator("#panel").evaluate("""el => {
              const r = el.getBoundingClientRect()
              return r.left >= -1 && r.right <= innerWidth + 1 &&
                r.top >= -1 && r.bottom <= innerHeight + 1 && el.scrollWidth <= el.clientWidth
            }"""), ("firefox", width)
        fc.close()
    assert not errors, errors
    print("Catalogue browser checks passed")
