"""Smoke tests against the actual build; use installed Chromium locally or Playwright's browser in CI."""
import os
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
server = ThreadingHTTPServer(('127.0.0.1', 0), partial(SimpleHTTPRequestHandler, directory=str(ROOT / 'dist')))
threading.Thread(target=server.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{server.server_port}/'
SCREENSHOTS = os.environ.get('SCREENSHOTS')
STATIC_RENDER = os.environ.get('STATIC_RENDER') == '1'
def load(page):
    if STATIC_RENDER:
        page.set_content((ROOT / 'dist' / 'index.html').read_text())
    else:
        page.goto(URL)
with sync_playwright() as p:
    opts = {'headless': True}
    if os.environ.get('CHROMIUM_PATH'):
        opts['executable_path'] = os.environ['CHROMIUM_PATH']
    browser = p.chromium.launch(**opts)
    for width, height in [(1440, 900), (1024, 768), (768, 1024), (390, 844), (320, 720)]:
        page = browser.new_page(viewport={'width': width, 'height': height}, reduced_motion='reduce')
        errors = []
        requests = []
        page.on('pageerror', lambda err: errors.append(str(err)))
        page.on('console', lambda msg: errors.append(msg.text) if msg.type == 'error' else None)
        page.on('request', lambda req: requests.append(req.url) if req.url.startswith(('http:', 'https:')) and not req.url.startswith(URL) else None)
        load(page)
        page.evaluate('document.fonts.ready')
        if page.evaluate("matchMedia('(pointer: fine)').matches && CSS.supports('scrollbar-color', 'auto')"):
            assert page.evaluate('getComputedStyle(document.documentElement).scrollbarColor') == 'rgb(166, 59, 9) rgb(237, 242, 246)'
        assert page.locator('h1').is_visible()
        fonts = page.evaluate("""() => ({
            loaded: Array.from(document.fonts).filter(f => f.status === 'loaded').map(f => f.family.replace(/"/g, '')).sort(),
            heading: getComputedStyle(document.querySelector('h1')).fontFamily,
            body: getComputedStyle(document.body).fontFamily,
            diagram: getComputedStyle(document.querySelector('.diagram svg text')).fontFamily,
            accent: getComputedStyle(document.querySelector('h1 em')).fontFamily,
            button: getComputedStyle(document.querySelector('.task-buttons button')).fontFamily
        })""")
        assert fonts['loaded'] == ['DM Sans', 'Space Grotesk'], fonts
        assert all('Space Grotesk' in fonts[k] for k in ['heading', 'accent']), fonts
        assert all('DM Sans' in fonts[k] for k in ['body', 'diagram', 'button']), fonts
        for image in page.locator('.brand img').all():
            assert image.evaluate('el => el.complete && el.naturalWidth > 0'), 'Brand image did not load'
        for brand in page.locator('a.brand').all():
            assert brand.bounding_box()['height'] >= 44, 'Brand hit target too small'
        assert page.locator('link[rel=icon]').get_attribute('href').startswith('data:image/svg+xml;base64,')
        assert page.locator('dt').count() == 11
        assert 'Free skillset' in page.locator('.release').inner_text()
        free = page.get_by_text('Will DevForge be free?', exact=True)
        free.click()
        assert page.get_by_text('Yes. DevForge is planned as a free, non-commercial skillset.', exact=False).is_visible()
        free.click()
        assert page.locator('.diagram-compact').is_visible() == (width <= 560)
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), f'Overflow at {width}'
        for route, family in [('motion', 'AnimForge'), ('quality', 'QualityForge'), ('ui', 'UIForge')]:
            button = page.locator(f'button[data-route="{route}"]')
            button.click()
            assert button.get_attribute('aria-pressed') == 'true'
            assert page.locator('button[aria-pressed="true"]').count() == 1
            assert page.locator('#route-' + route).evaluate("el => el.classList.contains('active')")
            assert page.locator('.atlas').get_attribute('data-selected') == route
            assert family in page.locator('#route-caption').inner_text()
        first = page.locator('details').first
        first.locator('summary').focus()
        page.keyboard.press('Enter')
        assert first.get_attribute('open') is not None
        page.keyboard.press('Enter')
        assert first.get_attribute('open') is None
        page.locator('a.primary').click()
        assert page.evaluate('location.hash') == '#skillset'
        page.evaluate('window.scrollTo(0, 0)')
        assert not errors, errors
        assert not requests, requests
        if SCREENSHOTS:
            out = Path(SCREENSHOTS)
            out.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=str(out / f'{width}.png'), full_page=True)
            if width in (1440, 390):
                page.screenshot(path=str(out / ('hero.png' if width == 1440 else 'mobile-hero.png')))
        page.close()
        print(f'PASS: {width}x{height} layout, route controls, FAQ keyboard, anchors, no errors or external requests')
    page = browser.new_page(java_script_enabled=False, viewport={'width': 390, 'height': 844})
    load(page)
    assert page.locator('dt').count() == 11
    assert page.locator('#route-caption').is_visible()
    assert page.locator('.route-controls').is_hidden()
    page.locator('details summary').first.click()
    assert page.locator('details').first.get_attribute('open') is not None
    page.close()
    print('PASS: no-JavaScript content and FAQ fallback')
    for name, options in [
        ('touch', {'viewport': {'width': 390, 'height': 844}, 'has_touch': True, 'is_mobile': True}),
        ('forced colors', {'viewport': {'width': 1440, 'height': 900}, 'forced_colors': 'active'}),
    ]:
        page = browser.new_page(reduced_motion='reduce', **options)
        load(page)
        assert page.evaluate('getComputedStyle(document.documentElement).scrollbarColor') == 'auto', name
        page.evaluate('window.scrollTo(0, 500)')
        assert page.evaluate('window.scrollY') == 500, name
        page.close()
        print('PASS: native scrollbar and scrolling preserved for ' + name)
    browser.close()
