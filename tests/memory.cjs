'use strict';

// Browser to local agent and back. Uses real file downloads in an isolated profile.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { execFileSync } = require('node:child_process');
const { fileURLToPath, pathToFileURL } = require('node:url');
const { chromium } = require('playwright');

const root = path.resolve(__dirname, '..');
const base = pathToFileURL(path.join(root, 'docs', 'atlas.html')).href + '#memory';
const build = path.join(root, 'build');
fs.mkdirSync(build, { recursive: true });
const scratch = fs.mkdtempSync(path.join(build, 'memory-ui-'));
const profile = path.join(scratch, 'profile');
function cli(...args) {
  const result = execFileSync(process.env.FIGURE_PYTHON || 'python', [
    path.join(root, 'skills/iris/scripts/memory.py'), ...args,
  ], { env: { ...process.env, IRIS_MEMORY_DIR: profile }, encoding: 'utf8' });
  return JSON.parse(result);
}

async function checkShowcase(browser) {
  const landing = path.join(root, 'Start-here.html');
  const bundled = fs.existsSync(landing);
  const folder = bundled ? path.join(root, 'memory') : path.join(scratch, 'demo');
  if (!bundled) {
    execFileSync(process.env.FIGURE_PYTHON || 'python', [
      '-B', path.join(root, 'examples/memory/demo.py'), '--out', folder,
    ], { env: { ...process.env, IRIS_MEMORY_DIR: profile } });
  }
  const url = pathToFileURL(path.join(folder, 'index.html')).href;
  for (const width of [1280, 320]) {
    const page = await browser.newPage({ offline: true, viewport: { width, height: 860 } });
    const problems = [];
    page.on('pageerror', e => problems.push(e.message));
    page.on('request', req => { if (/^https?:/.test(req.url())) problems.push(req.url()); });
    if (bundled) {
      await page.goto(pathToFileURL(landing).href);
      await page.getByRole('link', { name: /Try Iris Memory/ }).click();
      assert.equal(page.url(), url);
    } else {
      await page.goto(url);
    }
    await page.evaluate(async () => {
      await document.fonts.ready;
      await Promise.all([...document.images].map(img => img.decode()));
    });
    const links = await page.locator('a').evaluateAll(nodes => nodes.map(a => a.href));
    for (const link of links) assert(fs.existsSync(fileURLToPath(link)), link);
    for (const id of ['baseline', 'remembered', 'restored', 'replay']) {
      await page.locator('[aria-controls="' + id + '"]').press('Enter');
      assert(await page.locator('#' + id).isVisible());
      assert.equal(await page.locator('#proofs figure:visible').count(), 1);
    }
    assert.deepEqual(await page.locator('#ranking tbody td:last-child').allTextContents(),
      ['15', '17', '13', '15']);
    await page.locator('summary').press('Enter');
    assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    await page.addScriptTag({ path: require.resolve('axe-core/axe.min.js') });
    const violations = await page.evaluate(async () => (await axe.run({
      runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21aa', 'wcag22aa'] },
    })).violations.map(v => [v.id, v.nodes[0].target]));
    assert.deepEqual(violations, []);
    assert.deepEqual(problems, []);
    await page.close();
  }
  const basic = await browser.newPage({ offline: true, javaScriptEnabled: false });
  await basic.goto(url);
  assert.equal(await basic.locator('figure:visible').count(), 6);
  await basic.close();
  console.log('Offline showcase passed with and without JavaScript.');
}

async function run() {
  const browser = await chromium.launch({ headless: true, downloadsPath: scratch });
  try {
    for (const width of [1280, 680, 390, 320]) {
      const page = await browser.newPage({
        viewport: { width, height: 900 }, reducedMotion: 'reduce', offline: true,
      });
      const errors = [];
      page.on('pageerror', (error) => errors.push(error.message));
      page.on('request', (r) => { if (/^https?:/.test(r.url())) errors.push(r.url()); });
      await page.goto(base);
      await page.evaluate(async () => {
        await document.fonts.ready;
        await Promise.all([...document.querySelectorAll('#memory img')].map((i) => {
          i.loading = 'eager';
          return i.decode();
        }));
      });
      const radio = page.getByRole('radio', { name: 'Shared key' });
      const direct = page.getByRole('radio', { name: 'Direct labels' });
      const action = (value) => page.locator('[data-decision="' + value + '"]');
      const save = page.locator('#mem-download');
      const download = async (name) => {
        const file = path.join(scratch, name + '-' + width + '.json');
        const started = page.waitForEvent('download');
        await save.click();
        await (await started).saveAs(file);
        return file;
      };
      assert.equal(await action('prefer').isEnabled(), false);
      await radio.press('Space');
      assert(await radio.isChecked());
      const before = await page.locator('.mem-card').first().locator('img').boundingBox();
      await radio.press('ArrowRight');
      assert(await direct.isChecked());
      const after = await page.locator('.mem-card').last().locator('img').boundingBox();
      assert(Math.abs(before.width - after.width) < 1);
      if (width <= 680) {
        assert.equal(before.x, after.x);
        assert.equal(await page.locator('.mem-card figure:visible').count(), 1);
      }
      await page.locator('.mem-card').last().locator('.enlarge').press('Enter');
      await page.locator('[data-size=large]').press('Enter');
      assert(await page.locator('#viewer .scroll.zoom').isVisible());
      await page.keyboard.press('Escape');
      assert(!await page.locator('#viewer').isVisible());
      await page.selectOption('#mem-scope', 'lab');
      await page.selectOption('#mem-reason', 'fewer-lookups');
      await action('prefer').press('Enter');
      assert.match(await page.locator('#mem-summary').textContent(), /direct labels.*lab/);
      await action('avoid').click();
      assert.match(await page.locator('#mem-summary').textContent(), /shared key/);
      await page.click('#mem-undo');
      assert.equal(await action('prefer').getAttribute('aria-pressed'), 'true');
      const file = await download('decision');
      const lab = 'trial-' + width;
      const command = ['import', file, '--scope', 'lab:' + lab];
      const preview = cli(...command);
      assert.equal(preview.changes[0].proposed.reason, 'fewer-lookups');
      assert.equal(preview.changes[0].action, 'add');
      const saved = cli(...command, '--apply', preview.review);
      assert.deepEqual(cli('explain', 'paired', '--lab', lab).choices, { labels: 'direct' });
      assert.deepEqual(cli('explain', 'paired').choices, {});
      await action('once').click();
      assert.equal(cli('import', await download('once')).once, '--prefer labels=direct');
      for (const value of ['both', 'skip']) {
        await action(value).click();
        assert(!await save.isVisible());
      }
      await page.click('#mem-transfer summary');
      const guide = path.join(scratch, 'guide-' + width + '.json');
      cli('export', ...Object.keys(saved), '--out', guide);
      const upload = page.locator('#mem-upload');
      await radio.check();
      await upload.setInputFiles(guide);
      await page.waitForFunction(() => document.querySelector('#mem-upload-status').textContent.includes('Previewing'));
      assert(await direct.isChecked());
      const repeatedKey = fs.readFileSync(guide, 'utf8').replace('"value": "direct"', '"value" : "direct", "value": "key"');
      await upload.setInputFiles({ name: 'duplicate.json', mimeType: 'application/json',
                                   buffer: Buffer.from(repeatedKey) });
      await page.waitForFunction(() => document.querySelector('#mem-upload-status').textContent.includes('No changes made'));
      assert(await direct.isChecked());
      await upload.setInputFiles(guide);
      await page.waitForFunction(() => document.querySelector('#mem-upload-status').textContent.includes('Previewing'));
      const malicious = JSON.parse(fs.readFileSync(guide));
      malicious.rules[0].script = '<script>alert(1)</script>';
      await upload.setInputFiles({ name: 'unsafe.json', mimeType: 'application/json',
                                   buffer: Buffer.from(JSON.stringify(malicious)) });
      await page.waitForFunction(() => document.querySelector('#mem-upload-status').textContent.includes('No changes made'));
      assert(!await save.isVisible());
      await page.click('[aria-controls=maize-baseline]');
      assert(await page.locator('#maize-baseline').isVisible());
      await page.click('[aria-controls=maize-remembered]');
      assert(!await page.locator('#maize-baseline').isVisible());
      assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
      if (width === 1280 || width === 320) {
        await page.addScriptTag({ path: require.resolve('axe-core/axe.min.js') });
        const violations = await page.evaluate(async () => {
          const results = await axe.run('#memory', {
            runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21aa', 'wcag22aa'] },
          });
          return results.violations.map(v => [v.id, v.nodes[0].target, v.nodes[0].failureSummary]);
        });
        assert.deepEqual(violations, []);
      }
      await page.reload();
      assert(!await direct.isChecked());
      assert(!await save.isVisible());
      assert.deepEqual(errors, []);
      await page.close();
      console.log(width, 'px · local choice, zoom, undo, reviewed import, scope, export and reset passed.');
    }
    const basic = await browser.newPage({ offline: true, javaScriptEnabled: false,
                                         viewport: { width: 320, height: 860 } });
    await basic.goto(base);
    assert.equal(await basic.locator('#memory figure:visible').count(), 4);
    assert.equal(await basic.locator('#memory a[download]').count(), 4);
    assert(!await basic.locator('.mem-tools').isVisible());
    await basic.close();
    await checkShowcase(browser);
  } finally {
    await browser.close();
    fs.rmSync(scratch, { recursive: true, force: true });
  }
}
run().catch(error => { console.error(error); process.exitCode = 1; });
