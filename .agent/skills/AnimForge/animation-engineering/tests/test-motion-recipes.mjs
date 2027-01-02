
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { test } from 'node:test';

const { chromium } = createRequire(import.meta.url)('playwright');
const refs = new URL('../references/', import.meta.url);

function snippet(file, language, section = '') {
  const text = readFileSync(new URL(file, refs), 'utf8');
  const start = section ? text.indexOf('## ' + section) : 0;
  assert.ok(start >= 0, section);
  const block = text.slice(start).match(new RegExp('^' + '\\x60{3}' + language + '\\r?\\n([\\s\\S]*?)^\\x60{3}$', 'm'));
  assert.ok(block, file + ' ' + section);
  return block[1];
}

test('decorative stagger and visible-first reveal settle visibly with and without JavaScript', async () => {
  const css = snippet('recipes-web.md', 'css', 'Stagger a group entrance');
  const reveal = readFileSync(new URL('../../scroll-animations/references/patterns/reveals.md', import.meta.url), 'utf8')
    .match(/^\x60{3}js\r?\n([\s\S]*?)^\x60{3}$/m)[1];
  const browser = await chromium.launch();
  try {
    for (const javaScriptEnabled of [true, false]) {
      for (const reducedMotion of ['reduce', 'no-preference']) {
        const page = await browser.newPage({ javaScriptEnabled, reducedMotion });
        try {
          await page.setContent(
            '<style>' + css + '</style><div><span class="item">a</span><span class="item">b</span>'
            + '<span class="item">c</span><span class="item">d</span></div><div data-reveal>Visible text</div>'
            + '<script>' + reveal + '\nenhanceReveals(document);</script>'
          );
          const items = page.locator('.item, [data-reveal]');
          await items.evaluateAll(elements => Promise.all(elements.flatMap(element =>
            element.getAnimations().map(animation => animation.finished)
          )));
          for (const item of await items.all()) {
            assert.equal(await item.evaluate(element => getComputedStyle(element).opacity), '1');
          }
          if (reducedMotion === 'reduce') {
            assert.equal(await page.locator('.item').first().evaluate(el => getComputedStyle(el).animationName), 'none');
          }
        } finally {
          await page.close();
        }
      }
    }
  } finally {
    await browser.close();
  }
});

test('platform motion preserves the resting view with and without native support', async () => {
  const css = snippet('platform-motion.md', 'css');
  const changeView = snippet('platform-motion.md', 'js');
  const browser = await chromium.launch();
  try {
    for (const fallback of ['native', 'unsupported', 'reduced', 'no-script']) {
      const page = await browser.newPage({
        javaScriptEnabled: fallback !== 'no-script',
        reducedMotion: fallback === 'reduced' ? 'reduce' : 'no-preference',
      });
      try {
        const style = fallback === 'unsupported'
          ? css.replace('animation-timeline: view())', 'unsupported-property: view())')
          : css;
        await page.setContent('<style>' + style + '</style><p class="scroll-accent">Accent</p><main>Initial view</main>');
        assert.equal(await page.locator('main').textContent(), 'Initial view');
        assert.equal(await page.locator('.scroll-accent').evaluate(el => getComputedStyle(el).opacity), '1');
        if (fallback === 'no-script') continue;
        const usesTransition = await page.evaluate(async ({ changeView, fallback }) => {
          if (fallback === 'unsupported') document.startViewTransition = undefined;
          const start = document.startViewTransition;
          let called = false;
          if (start) document.startViewTransition = (render) => {
            called = true;
            return start.call(document, render);
          };
          const update = new Function(changeView + '\nreturn changeView')();
          await update(() => { document.querySelector('main').textContent = 'Updated view'; });
          return called;
        }, { changeView, fallback });
        assert.equal(usesTransition, fallback === 'native');
        assert.equal(await page.locator('main').textContent(), 'Updated view');
      } finally {
        await page.close();
      }
    }
  } finally {
    await browser.close();
  }
});

test('hold to confirm fires only after a full hold, by pointer, touch and keyboard', async () => {
  const section = 'Hold to confirm';
  const markup = snippet('recipes-web.md', 'html', section);
  const css = snippet('recipes-web.md', 'css', section);
  const script = snippet('recipes-web.md', 'js', section);
  const browser = await chromium.launch();
  try {
    for (const reducedMotion of ['no-preference', 'reduce']) {
      const context = await browser.newContext({ reducedMotion, hasTouch: true });
      const page = await context.newPage();
      await page.clock.install();
      await page.setContent('<style>:root{--ease-out:ease-out}' + css + '</style>' + markup
        + '<button id="other">Other</button><script>window.fired = 0; window.asked = 0;'
        + 'window.confirm = () => { window.asked++; return false; };'
        + 'function deleteProject() { window.fired++; }\n' + script + '</script>');
      const button = page.getByRole('button', { name: 'Delete project', exact: true });
      const fired = () => page.evaluate(() => window.fired);
      const holding = () => button.evaluate(el => 'holding' in el.dataset);
      const wait = ms => page.clock.runFor(ms);
      const box = await button.boundingBox();
      const centre = [box.x + box.width / 2, box.y + box.height / 2];
      assert.equal(await button.getAttribute('aria-describedby'), 'hold-hint');

      await button.click();
      await button.tap();
      await button.press('Enter');
      await button.press('Space');
      await wait(3000);
      assert.equal(await fired(), 0, 'click, tap, quick Enter and Space');
      assert.equal(await page.evaluate(() => window.asked), 0, 'no dialog for ordinary input');

      // Early release, then a fresh hold that needs the full time again
      await page.mouse.move(...centre);
      await page.mouse.down();
      await wait(1900);
      await page.mouse.up();
      await wait(500);
      assert.equal(await fired(), 0, 'released early');
      await page.mouse.down();
      await wait(1900);
      assert.equal(await fired(), 0, 'second hold is not shortened');
      await wait(200);
      assert.equal(await fired(), 1, 'full pointer hold');
      await wait(4000);
      assert.equal(await fired(), 1, 'once per pointer hold');
      await page.mouse.up();

      await page.mouse.down();
      await page.mouse.move(box.x + box.width + 40, centre[1]);
      await wait(2500);
      await page.mouse.up();
      assert.equal(await fired(), 1, 'slid off');

      for (const key of ['Enter', ' ']) {
        const before = await fired();
        await button.focus();
        await page.keyboard.down(key);
        await wait(1000);
        await page.keyboard.up(key);
        await wait(2500);
        assert.equal(await fired(), before, 'early key release ' + key);
        await page.keyboard.down(key);
        await wait(2100);
        await page.keyboard.down(key); // auto-repeat
        await wait(4000);
        await page.keyboard.up(key);
        assert.equal(await fired(), before + 1, 'once per key hold ' + key);
      }

      await button.focus();
      await page.keyboard.down('Enter');
      await page.locator('#other').focus();
      await wait(2500);
      await page.keyboard.up('Enter');
      assert.equal(await fired(), 3, 'focus loss cancels');

      const touch = await context.newCDPSession(page);
      const point = { x: centre[0], y: centre[1] };
      await touch.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [point] });
      await wait(2100);
      await touch.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
      assert.equal(await fired(), 4, 'full touch hold');

      await touch.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [point] });
      await touch.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [{ x: box.x + box.width + 40, y: point.y }] });
      await wait(2500);
      await touch.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
      assert.equal(await fired(), 4, 'touch slid off');

      await button.focus();
      await page.keyboard.down('Enter');
      assert.equal(await holding(), true);
      const overlay = await page.locator('.overlay').evaluate(el => getComputedStyle(el).transitionProperty);
      assert.equal(overlay, reducedMotion === 'reduce' ? 'opacity' : 'clip-path');
      await page.keyboard.press('Escape');
      assert.equal(await holding(), false);
      await page.keyboard.up('Enter');

      await button.evaluate(el => el.click()); // assistive technology that only sends click
      assert.equal(await page.evaluate(() => window.asked), 1);
      assert.equal(await fired(), 4, 'a declined dialog does nothing');
      await context.close();
    }
  } finally {
    await browser.close();
  }
});

test('toast mount-flag fallback hides before mount, shows after, and drops travel for reduced motion', async () => {
  const text = readFileSync(new URL('recipes-web.md', refs), 'utf8');
  const css = [...text.matchAll(/^\x60{3}css\r?\n([\s\S]*?)^\x60{3}$/gm)].map(m => m[1])
    .filter(block => block.includes('.toast')).join('\n');
  const browser = await chromium.launch();
  try {
    for (const reducedMotion of ['no-preference', 'reduce']) {
      const page = await browser.newPage({ reducedMotion });
      await page.setContent('<style>:root{--ease-out:ease-out}' + css + '</style>'
        + '<div class="toast" data-mounted="false">Saved</div>');
      const read = () => page.locator('.toast').evaluate(el => {
        const style = getComputedStyle(el);
        return { opacity: style.opacity, transform: style.transform };
      });
      const before = await read();
      assert.equal(before.opacity, '0');
      assert.equal(before.transform === 'none', reducedMotion === 'reduce');
      await page.locator('.toast').evaluate(async el => {
        el.dataset.mounted = 'true';
        await Promise.all(el.getAnimations().map(animation => animation.finished));
      });
      assert.equal((await read()).opacity, '1');
      await page.close();
    }
  } finally {
    await browser.close();
  }
});

test('CSS scroll-linked fade follows the scroll and stays visible for reduced motion', async () => {
  const text = readFileSync(new URL('../../scroll-animations/references/patterns/reveals.md', import.meta.url), 'utf8');
  const css = text.match(/^\x60{3}css\r?\n([\s\S]*?)^\x60{3}$/m)[1];
  const browser = await chromium.launch();
  try {
    for (const reducedMotion of ['no-preference', 'reduce']) {
      const page = await browser.newPage({ reducedMotion });
      await page.setContent('<style>body{margin:0}section{height:200px}' + css + '</style>'
        + '<div style="height:150vh"></div><section class="fade-in-view">Later</section><div style="height:100vh"></div>');
      const section = page.locator('section');
      const opacity = () => section.evaluate(el => getComputedStyle(el).opacity);
      assert.equal(await opacity(), reducedMotion === 'reduce' ? '1' : '0');
      await section.evaluate(async el => {
        el.scrollIntoView({ block: 'center' });
        await new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)));
      });
      assert.equal(await opacity(), '1');
      await page.close();
    }
  } finally {
    await browser.close();
  }
});
