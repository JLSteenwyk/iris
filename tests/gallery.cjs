// Run from an extracted kit or checkout with Playwright and axe-core available.
'use strict';
const { chromium } = require('playwright');
const path = require('node:path');
const fs = require('node:fs');
const { pathToFileURL, fileURLToPath } = require('node:url');
const assert = require('node:assert/strict');
const project = path.resolve(__dirname, '..');
const base = process.argv[2] || pathToFileURL(path.join(project, 'docs') + path.sep).href;
if (!base.endsWith('/')) throw Error('Include the final slash in the gallery URL.');
const offline = base.startsWith('file:');
const slugs = fs
  .readdirSync(path.join(project, 'skills'))
  .filter((name) => fs.existsSync(path.join(project, 'skills', name, 'SKILL.md')))
  .sort();

async function settle(page) {
  await page.evaluate(async () => {
    await document.fonts.ready;
    const img = document.querySelector('.view:not([hidden]) img');
    if (img) {
      img.loading = 'eager';
      await img.decode();
      if (img.naturalWidth < 1) throw Error('Missing figure');
    }
    await new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(done)));
  });
}

async function layout(page, audit) {
  const fits = await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth);
  assert(fits, 'Horizontal overflow in ' + page.url());
  if (offline) {
    const urls = await page.locator('[data-local]').evaluateAll((nodes) => nodes.map((a) => a.href));
    for (const url of urls) assert(fs.existsSync(fileURLToPath(url)), url);
  }
  if (audit) {
    await page.addScriptTag({ path: require.resolve('axe-core/axe.min.js') });
    const problems = await page.evaluate(async () => {
      const result = await axe.run({
        runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21aa', 'wcag22aa'] },
      });
      return result.violations.map((v) => [v.id, v.nodes[0].target, v.nodes[0].failureSummary]);
    });
    assert.deepEqual(problems, [], page.url() + ' ' + JSON.stringify(problems));
  }
}

async function catalog(page) {
  await page.goto(base + 'index.html');
  await settle(page);
  const links = await page.locator('a.case-link').evaluateAll((els) => els.map((a) => a.href));
  assert.deepEqual(links.slice().sort(), slugs.map((s) => base + s + '.html').sort());
  await page.locator('[data-filter=Check]').click();
  await page.locator('#search').fill('shoreline');
  assert.equal(await page.locator('li[data-section]:visible').count(), 1);
  await page.locator('#search').fill('xx_no_hit_xx');
  await page.locator('[data-reset]').click();
  assert.equal(await page.locator('li[data-section]:visible').count(), slugs.length);
  await page.locator('#search').fill('Adelie');
  assert(await page.locator('a[href="graphical-abstract.html"].case-link').isVisible());
  await page.locator('#search').fill('');
  await page.locator('.feature [data-view="2"]').press('ArrowRight');
  assert.equal(await page.locator('.feature .view:visible').getAttribute('id'), 'view-0');
  await page.locator('.feature [data-view="2"]').click();
  await page.locator('summary').click();
  await page.locator('#install .copy').first().click();
  if (!offline)
    assert.match(
      await page.evaluate(() => navigator.clipboard.readText()),
      /^npx skills@latest add JLSteenwyk/,
    );
}

async function visibleTogether(page) {
  await page.locator('#lens svg').waitFor();
  await settle(page);
  const visible = await page.evaluate(() => {
    const nodes = document.querySelectorAll('#sample, .pin');
    return (
      nodes.length === 3 &&
      Array.from(nodes).every((item) => {
        const box = item.getBoundingClientRect();
        return box.top >= 0 && box.bottom <= innerHeight;
      })
    );
  });
  assert(visible, 'Show the selected record and both crosshairs on arrival');
}

// Recover coordinates from the page independently using the axes of the fixed proof.
// Check every selector option, including both excluded rows, at desktop and phone widths.
async function explorer(page) {
  await page.locator('#trace-link').click();
  await visibleTogether(page);
  const raw = fs.readFileSync(
    path.join(project, 'skills/scientific-plotting/templates/bills/measurements.csv'),
    'utf8',
  );
  const rows = raw
    .trim()
    .split(/\r?\n/)
    .slice(1)
    .map((line) => line.split(','));
  assert.equal(rows.length, 344);
  const counts = await page.evaluate((rows) => {
    const get = (id) => document.getElementById(id);
    const choose = (id, value) => {
      const selector = get(id);
      selector.value = value;
      selector.dispatchEvent(new Event('change'));
    };
    const proof = document.querySelector('.view:not([hidden]) img');
    const box = proof.getBoundingClientRect();
    const ratio = proof.naturalWidth / proof.naturalHeight;
    const width = Math.min(box.width, box.height * ratio);
    const height = width / ratio;
    const left = box.left + (box.width - width) / 2;
    let missing = 0,
      tied = 0,
      seen = 0;
    for (const [season, sp, , id, length, depth] of rows) {
      if (get('species').value !== sp) choose('species', sp);
      choose('sample', id);
      const text = get('sample-name').textContent;
      const expected = (sp === 'Adelie' ? 'Adélie' : sp) + ' ' + id + ' · ' + season;
      if (text !== expected) throw Error(text + ' vs ' + expected);
      const markers = Array.from(document.querySelectorAll('.pin'));
      if (length === 'NA' || depth === 'NA') {
        if (
          markers.length ||
          get('lens').childElementCount ||
          !get('sample-note').textContent.includes('excluded')
        )
          throw Error('Missing row ' + text);
        missing++;
        continue;
      }
      if (get('sample-note').querySelector('button')) tied++;
      const values = get('sample-values').textContent;
      if (
        !values.includes(Number(length).toFixed(1) + ' mm') ||
        !values.includes(Number(depth).toFixed(1) + ' mm')
      )
        throw Error('Measurements ' + text);
      if (markers.length !== 2) throw Error('Expected two markers ' + text);
      const top = proof.getBoundingClientRect().top + (box.height - height) / 2;
      for (let j = 0; j < 2; j++) {
        const pin = markers[j].getBoundingClientRect();
        const x = left + (width * ((j ? 88 : 17) + ((length - 31) * 63) / 30)) / 218;
        const y = top + (height * (78 - (depth - 12.5) * 5.1)) / 104;
        if (
          Math.abs(x - pin.left - pin.width / 2) > 0.25 ||
          Math.abs(y - pin.top - pin.height / 2) > 0.25
        )
          throw Error('Misplaced selection ' + text);
      }
      seen++;
    }
    return [seen, tied, missing];
  }, rows);
  assert.deepEqual(counts, [342, 8, 2]);
  await page.locator('[data-example="Gentoo-22"]').click();
  await page.locator('#sample-note button').click();
  assert.equal(await page.locator('#sample').inputValue(), '33');
  await page.locator('#lens g[data-sample="53"]').click();
  assert.equal(await page.locator('#sample').inputValue(), '53');
  await page.locator('[data-view="0"]').click();
  assert.equal(await page.locator('.pin').count(), 1);
  await page.locator('[data-view="0"]').press('ArrowRight');
  await page.locator('#view-1 .pin').first().waitFor();
  assert.equal(await page.locator('.pin').count(), 2);
  await page.locator('[data-view="2"]').click();
}

async function casePage(page, slug, audit) {
  await page.goto(base + slug + '.html');
  await settle(page);
  const buttons = page.locator('[data-view]');
  const n = await buttons.count();
  assert(n > 1);
  for (let k = 0; k < n; k++) {
    await buttons.nth(k).click();
    await settle(page);
    assert.equal(await page.locator('.view:visible').count(), 1);
    assert.equal(await page.locator('.view:visible').getAttribute('id'), 'view-' + k);
  }
  if (slug === 'graphical-abstract') await explorer(page);
  await layout(page, audit);
  await page.locator('.view:visible .enlarge').click();
  await page.locator('[data-size=large]').click();
  assert(await page.locator('.scroll.zoom').evaluate((el) => el.scrollWidth > el.clientWidth));
  await page.locator('[data-size=fit]').click();
  assert(await page.locator('.scroll').evaluate((el) => el.scrollWidth <= el.clientWidth + 1));
  await page.keyboard.press('Escape');
  await page.locator('#viewer').waitFor({ state: 'hidden' });
  await page.locator('[data-mode=claude]').click();
  const code = page.locator('.prompt code');
  assert((await code.textContent()).startsWith('/sciviz:' + slug + ' '));
  await page.locator('.prompt .copy').click();
  if (!offline)
    assert.equal(await code.textContent(), await page.evaluate(() => navigator.clipboard.readText()));
  await page.locator('[data-mode=plain]').click();
  assert(!(await code.textContent()).startsWith('/sciviz:'));
  await page.locator('[data-mode=codex]').click();
  assert((await code.textContent()).startsWith('Use $' + slug));
  return n;
}

async function run() {
  const browser = await chromium.launch({ headless: true });
  try {
    for (const width of [1440, 320, 390, 768, 1024]) {
      const context = await browser.newContext({ viewport: { width, height: 897 }, offline });
      if (!offline)
        await context.grantPermissions(['clipboard-read', 'clipboard-write'], {
          origin: new URL(base).origin,
        });
      const page = await context.newPage();
      const errors = [];
      page.setDefaultTimeout(15000);
      page.on('pageerror', (e) => errors.push(e.message));
      page.on('response', (r) => {
        if (!r.ok() && r.status() !== 304) errors.push(r.status() + ' ' + r.url());
      });
      page.on('request', (r) => {
        if (!r.url().startsWith(base) && !r.url().startsWith('data:'))
          errors.push('Outbound request ' + r.url());
      });
      const audit = width === 1440;
      await catalog(page);
      await layout(page, audit);
      let views = 0;
      for (const slug of slugs) views += await casePage(page, slug, audit);
      await page.goto(base + 'graphical-abstract.html#trace');
      await visibleTogether(page);
      await page.locator('#record-viewer summary').press('Enter');
      await page.locator('.pin').first().waitFor({ state: 'detached' });
      await page.locator('#record-viewer summary').press('Enter');
      await visibleTogether(page);
      await page.goto(base + 'iris.svg');
      assert.equal(await page.locator('[tabindex="0"]').count(), 123);
      await page.keyboard.press('Tab');
      assert(await page.evaluate(() => document.activeElement.getAttribute('tabindex') === '0'));
      assert.deepEqual(errors, []);
      console.log(
        width +
          ' px, ' +
          slugs.length +
          ' cases, ' +
          views +
          ' views, 344 penguin records and 123 iris targets.',
      );
      await context.close();
    }
  } finally {
    await browser.close();
  }
}
run().catch((err) => {
  console.error(err);
  process.exitCode = 1;
});
