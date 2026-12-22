"""Run after npm run build. Chromium is a QA tool only."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

url = Path('dist/index.html').resolve().as_uri()
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
    page = browser.new_page()
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.set_default_timeout(3000)
    page.goto(url)
    page.evaluate('document.fonts.ready')
    for width in [320, 360, 390, 768, 850, 851, 1024, 1140, 1141, 1259, 1260, 1280, 1440, 1512, 1920]:
        page.set_viewport_size({'width': width, 'height': 720})
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'), width
        assert page.evaluate("document.querySelector('.cover').scrollWidth<=document.querySelector('.cover').clientWidth"), width

    search = page.locator('input')
    search.fill('xyz' * 300)
    expect(page.locator('#empty')).to_be_visible()
    page.locator('#empty button').click()
    search.fill('QualityForge')
    expect(page.locator('[role=status]')).to_have_text('9 matching skills')
    search.fill('comprehensive security guidance')
    expect(page.locator('[data-skill=security-audit]')).to_be_visible()
    page.locator('#clear').click()
    expect(page.locator('[data-skill]:visible')).to_have_count(101)
    page.locator('[data-skill=security-audit]').press('Enter')
    expect(page.locator('h1')).to_be_focused()
    assert page.url.endswith('#security-audit')
    page.evaluate("Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async t=>window.copied=t}})")
    page.locator('#copy').click()
    assert page.evaluate('window.copied').endswith('use its security-audit skill.')
    page.evaluate("Object.defineProperty(navigator,'clipboard',{value:null})")
    page.locator('#copy').click()
    assert page.evaluate('getSelection().toString()') == page.locator('#line').inner_text()
    page.go_back()
    expect(page.locator('#back')).to_be_hidden()
    page.goto(url+'#unknown')
    expect(page.locator('h1')).to_contain_text('101')
    page.emulate_media(reduced_motion='reduce')
    page.set_viewport_size({'width': 390, 'height': 844})
    page.locator('[data-tab=QualityForge]').click()
    expect(page.locator('[data-group]:visible')).to_have_count(1)
    row = page.locator('[data-skill=security-audit]')
    row.scroll_into_view_if_needed()
    y = page.evaluate('scrollY')
    row.click()
    expect(page.locator('h1')).to_have_text('security-audit')
    assert page.evaluate('document.getAnimations().length===0')
    page.locator('#back').click()
    expect(row).to_be_visible()
    page.wait_for_function('y=>Math.abs(scrollY-y)<2', arg=y)
    for width in (320,1280):
        page.set_viewport_size({'width':width,'height':720})
        assert page.evaluate("""() => {
          for (const a of document.querySelectorAll('[data-skill]')) {
            a.click()
            const cover=document.querySelector('.cover')
            if (cover.scrollWidth>cover.clientWidth || document.documentElement.scrollWidth>innerWidth ||
                document.querySelector('h1').textContent!==a.textContent) return false
          }
          return true
        }"""), width
    plain = browser.new_page(java_script_enabled=False)
    plain.goto(url)
    expect(plain.locator('a[data-skill][href^="https://github.com/"]:visible')).to_have_count(101)
    assert not errors, errors
    print('Catalogue browser checks passed')
