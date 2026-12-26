"""Build first, then run with Python Playwright and Chromium."""
import os
import re
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

url = Path("dist/index.html").resolve().as_uri()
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
    late.route("**/app.js", lambda route: route.abort())
    late.goto(url, wait_until="commit")
    expect(late.locator("nav")).not_to_be_visible()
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
    assert find("details.family:visible").count() == 3
    p.set_viewport_size({"width": 1280, "height": 720})
    assert find("h1").evaluate("el=>parseFloat(getComputedStyle(el).fontSize)<=56")
    p.set_viewport_size({"width": 390, "height": 844})
    expect(find("#menu")).to_be_visible()
    assert find("h1").evaluate("el=>parseFloat(getComputedStyle(el).fontSize)<=36")
    for w, h in [(390, 844), (1440, 900)]:
        p.set_viewport_size({"width": w, "height": h})
        p.evaluate("scrollTo(0, 0)")
        assert p.evaluate("document.documentElement.scrollWidth<=innerWidth"), (w, h)
        for sel in [".explore", "#line"]:
            box = find(sel).bounding_box()
            assert box and box["y"] >= 0 and box["y"] + box["height"] <= h, (sel, w, h, box)
        how_p = find("#how p").bounding_box()
        graph = find(".graph").bounding_box()
        assert how_p["y"] + how_p["height"] <= graph["y"], (w, h, how_p, graph)
    p.set_viewport_size({"width": 320, "height": 800})
    assert p.evaluate("document.documentElement.scrollWidth<=innerWidth"), 320
    for w in [320, 360, 390, 430, 600, 768, 800, 801, 900, 1024, 1280, 1440, 1920, 3440]:
        p.set_viewport_size({"width": w, "height": 800})
        assert p.evaluate("document.documentElement.scrollWidth<=innerWidth"), w
        assert find("h1").evaluate("el=>Math.round(el.offsetHeight/parseFloat(getComputedStyle(el).lineHeight))") == 2, w
        assert find("#start").evaluate("el=>el.offsetHeight>=44")
        for section in ["#how", "#skills"]:
            assert find(section).evaluate("el=>el.offsetHeight>=innerHeight"), (section, w)
        assert find("#how").evaluate("el=>el.offsetTop>=innerHeight-2"), w
        assert find(".hero").evaluate("el=>el.clientWidth-2*parseFloat(getComputedStyle(el).paddingLeft)<=1281")
    find("#more").click()
    expect(find(".family:visible")).to_have_count(11)
    find("#UIForge summary").click()
    find("#QualityForge summary").click()
    assert not find("#UIForge").evaluate("e=>e.open")
    row = find('[data-skill="security-audit"]')
    row.press("Enter")
    expect(find("dialog h2")).to_be_focused()
    p.keyboard.press("Escape")
    expect(find("dialog")).not_to_be_visible()
    expect(row).to_be_focused()
    row.press("Enter")
    assert p.url.endswith("#security-audit")
    p.evaluate("Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async t=>window.copied=t}})")
    find("dialog button.copy").click()
    assert p.evaluate("window.copied").endswith("use its security-audit skill.")
    p.go_back()
    expect(row).to_be_focused()
    p.go_forward()
    expect(find("dialog")).to_be_visible()
    find("#close").click()
    expect(find("dialog")).not_to_be_visible()
    find("#start").click()
    assert p.evaluate("window.copied").endswith("start with AutoForge.")
    p.evaluate("Object.defineProperty(navigator,'clipboard',{value:null})")
    find("#start").click()
    assert p.evaluate("getSelection().toString()") == find("#line").inner_text()
    search = find("input")
    search.fill("xyz" * 300)
    expect(find("#empty")).to_be_visible()
    find("#empty button").click()
    search.fill("QualityForge")
    expect(find("[data-skill]:visible")).to_have_count(9)
    search.fill("comprehensive security guidance")
    expect(row).to_be_visible()
    search.fill("animation performance")
    find("form button[type=button] + button").click()
    expect(find("[data-skill]:focus")).to_have_count(1)
    find("#clear").click()
    expect(find(".family[open]")).to_have_count(0)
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
        expect(g.locator("dialog h2")).to_have_text("blader-rewrite")
        g.locator("#close").click()
        expect(g.locator("#pick")).to_be_focused()
        g.close()
    p.set_viewport_size({"width": 390, "height": 844})
    p.emulate_media(reduced_motion="reduce")
    p.goto(url + "#unknown")
    expect(find("dialog")).not_to_be_visible()
    find("#menu").tap()
    find("nav a").first.tap()
    expect(find("#menu")).to_have_attribute("aria-expanded", "false")
    find("#QualityForge summary").tap()
    row.scroll_into_view_if_needed()
    y = p.evaluate("scrollY")
    row.tap()
    expect(find("dialog")).to_be_visible()
    assert p.evaluate("document.getAnimations().length===0")
    expect(find("#play")).to_be_hidden()
    assert find(".node.on").count() == 5
    find("#close").tap()
    expect(row).to_be_focused()
    p.wait_for_function("y=>Math.abs(scrollY-y)<2", arg=y)
    for width in [320, 1280]:
        p.set_viewport_size({"width": width, "height": 720})
        assert p.evaluate("""() => {
          for (const a of document.querySelectorAll('[data-skill]')) {
            a.click()
            const d=document.querySelector('dialog')
            if (!d.open || d.scrollWidth>d.clientWidth ||
                d.querySelector('h2').textContent!==a.textContent) return false
          }
          return true
        }"""), width
    for width, height in [(1280, 720), (390, 844), (320, 640)]:
        page = browser.new_page(viewport={"width": width, "height": height})
        page.goto(url + "#mobile-native")
        page.evaluate("document.fonts.ready")
        assert "`" not in page.locator("#description").inner_text()
        assert ".agent/skills/AnimForge/SKILL.md" in page.locator("#description").inner_text()
        box = page.locator("dialog .copy").bounding_box()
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
    expect(direct.locator("dialog h2")).to_have_text("security-audit")
    direct.locator("#close").click()
    expect(direct.locator("dialog")).not_to_be_visible()
    plain = browser.new_page(java_script_enabled=False)
    plain.goto(url)
    plain.locator(".family").evaluate_all("els=>els.forEach(el=>el.open=true)")
    expect(plain.locator('a[data-skill][href^="https://github.com/"]:visible')).to_have_count(110)
    assert not errors, errors
    print("Catalogue browser checks passed")
