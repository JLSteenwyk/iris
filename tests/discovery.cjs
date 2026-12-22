// Check the reader-facing page before client scripts run.
'use strict';
const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const base = process.argv[2] || pathToFileURL(path.resolve(__dirname, '../docs') + path.sep).href;

async function inspect(page, width) {
  for (const [file, expected] of [
    ['flowers.html', '150 of 150 complete pairs'],
    ['joint.html', '123 distinct length pairs'],
    ['vision/index.html', 'L2 and L3 both reach 14 mm'],
  ]) {
    await page.goto(base + file);
    const text = await page.locator('body').innerText();
    assert(text.includes(expected), file);
    assert((await page.locator('h1').innerText()).trim(), file);
    assert.equal(await page.locator('select:visible,button:visible').count(), 0, file);
    const visible = page.locator('img:visible');
    const images = await visible.evaluateAll(async (list) => {
      const charts = list.filter((img) => !img.closest('header'));
      await Promise.all(charts.map((img) => img.decode()));
      return charts.map((img) => img.currentSrc);
    });
    if (file === 'vision/index.html') {
      assert.equal(images.length, 2);
    } else {
      assert.equal(images.length, 1);
      assert.equal(images[0].includes('89-figure-') || images[0].includes('flowers-89-'), width < 650);
      assert.equal(await page.locator('a[href="iris.csv"]').count(), 1);
    }
    assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), file);
  }
  for (const [panel, count] of [['cell', 5], ['nature', 6], ['science', 11]]) {
    await page.goto(base + 'cns.html#' + panel + '-data');
    const table = page.locator('#' + panel + '-data table');
    await table.waitFor({ state: 'visible' });
    assert.equal(await table.locator('tbody tr').count(), count);
    assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), panel);
  }
}

(async () => {
  const browser = await chromium.launch({ headless: true });
  try {
    for (const width of [320, 390, 1280]) {
      const context = await browser.newContext({
        javaScriptEnabled: false,
        offline: base.startsWith('file:'),
        viewport: { width, height: 890 },
      });
      const page = await context.newPage();
      page.setDefaultTimeout(12000);
      await inspect(page, width);
      await context.close();
      console.log(width + ' px, all three readers and three linked tables visible without JavaScript.');
    }
  } finally {
    await browser.close();
  }
})().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
