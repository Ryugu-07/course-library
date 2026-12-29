/* Serve the repository on localhost:8765 after tools/build_public_site.py. */
'use strict';
const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const base = process.env.COURSE_URL || 'http://127.0.0.1:8765/';
const root = path.resolve(__dirname, '..', 'public');
const read = p => fs.readFileSync(p, 'utf8');
const pages = new Set();
let wired = 0;

// Check the asset URL from each document, including deeply nested project pages.
for (const name of fs.readdirSync(root, { recursive: true })) {
  if (!name.endsWith('.html')) continue;
  const source = read(path.join(root, name));
  if (!source.includes('id="theme-toggle"')) continue;
  const scripts = Array.from(source.matchAll(/<script[^>]+src="([^"?]+)/g), m => m[1]);
  let script = scripts.find(url => /\/(?:course|site|eclipse)\.js$/.test(url));
  assert.ok(script, name);
  script = path.resolve(root, path.dirname(name), script);
  if (name !== 'index.html') {
    const bundle = read(script).match(/new URL\("([^"]*eclipse\.js)"/);
    assert.ok(bundle, name);
    script = path.resolve(path.dirname(script), bundle[1]);
  }
  assert.equal(script, path.join(root, 'course-shared/eclipse.js'), name);
  if (name.endsWith('index.html') && name.split(path.sep).length <= 3) pages.add(name);
  wired++;
}
for (const asset of ['eclipse.css','eclipse.js']) {
  assert.equal(read(path.join(root,'course-shared',asset)),read(path.resolve(root,'../course-shared',asset)));
}
pages.add('agent-lab/site/course/index.html');
pages.add('physics-course/site/em-02-maxwell.html');
pages.add('cs-course/site/projects/P04-compiler-backend/DESIGN.html');
assert.ok(pages.size >= 24);

(async () => {
  const opts = {headless:true};
  if (process.env.BROWSER_EXECUTABLE) opts.executablePath = process.env.BROWSER_EXECUTABLE;
  else if (process.platform === 'darwin') opts.executablePath = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
  const browser = await chromium.launch(opts);
  const errors = [];
  try {
    const page = await browser.newPage({colorScheme:'light', reducedMotion:'reduce'});
    page.on('pageerror', error => errors.push(error.message));
    page.on('response', r => { if (r.status() >= 400 && r.url().includes('eclipse.')) errors.push(r.url()); });
    const control = page.locator('#theme-toggle.eclipse');
    const current = () => page.evaluate(() => document.documentElement.dataset.theme);
    const open = async name => {
      await page.goto(new URL('public/' + name, base).href);
      await control.waitFor();
      await page.waitForFunction(() => document.querySelector('#theme-toggle canvas')?.style.width);
    };
    for (const name of pages) {
      const agent = name.startsWith('agent-lab/');
      await page.setViewportSize({width:1280,height:850});
      await open(name);
      assert.equal(await control.getAttribute('aria-label'), '夜间模式', name);
      const initial = await current();
      await control.click();
      const toggled = initial === 'dark' ? 'light' : 'dark';
      assert.equal(await current(), toggled, name);
      assert.equal(await control.getAttribute('aria-checked'), String(toggled === 'dark'), name);
      assert.equal(await page.evaluate(key => localStorage.getItem(key),agent?'agentCourseTheme':'theme'),toggled,name);
      assert.equal(await page.locator('.eclipse-changing').count(),0,name);
      await control.press('Space');
      assert.equal(await current(),initial,name);
      for (const width of [1280,320]) {
        await page.setViewportSize({width,height:750});
        if (width === 320 && name !== 'index.html') await page.locator('#sidebar-toggle').click();
        const valid = await control.evaluate(b => {
          const sb = document.querySelector('#sidebar') || document.documentElement;
          const r = b.getBoundingClientRect();
          return sb.scrollWidth <= sb.clientWidth && r.height >= 44 && b.offsetTop < 190;
        });
        assert.ok(valid, name + ' ' + width);
      }
    }
    await page.setViewportSize({width:1080,height:700});
    await page.emulateMedia({reducedMotion:'no-preference'});
    await open('index.html');
    await control.click();
    await page.waitForFunction(() => document.documentElement.dataset.theme === 'dark');
    await page.reload();
    await control.waitFor();
    assert.equal(await current(),'dark');
    await control.dblclick({delay:40});
    await page.waitForFunction(() => !document.documentElement.classList.contains('eclipse-changing'));
    assert.equal(await current(),'dark');
    const box = await control.boundingBox();
    await page.mouse.move(box.x+box.width*.78,box.y+box.height/2);
    await page.mouse.down();
    await page.mouse.move(box.x+box.width*.22,box.y+box.height/2,{steps:10});
    await page.mouse.up();
    await page.waitForFunction(() => !document.documentElement.classList.contains('eclipse-changing'));
    assert.equal(await current(),'light');
    await page.goto(pathToFileURL(path.join(root,'physics-course/site/index.html')).href);
    await control.waitFor();
    await page.emulateMedia({reducedMotion:'reduce'});
    await control.press('Enter');
    assert.equal(await current(),'dark');
    await page.goto(new URL('design-previews/eclipse/', base).href);
    await control.waitFor();
    await control.click();
    assert.equal(await current(),'dark');
    await page.setViewportSize({width:390,height:844});
    await page.waitForFunction(() => document.querySelector('#theme-toggle canvas')?.style.width === '390px');
    assert.deepEqual(errors,[]);
    console.log('PASS:', wired, 'switches,', pages.size, 'browser samples at 1280 and 320, keyboard, reduced motion, persistence, rapid reversal, drag, file:// and large preview.');
  } finally {
    await browser.close();
  }
})().catch(e => { console.error(e); process.exitCode=1; });
