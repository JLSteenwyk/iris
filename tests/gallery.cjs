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
  const marks = page.locator('header img, footer img.emblem');
  const explorer = /\/(joint|flowers)\.html$/.test(page.url());
  assert.equal(await marks.count(), explorer ? 1 : 2);
  await marks.evaluateAll(async (imgs) => {
    for (const img of imgs) {
      await img.decode();
      const { width, height } = img.getBoundingClientRect();
      if (Math.abs(width - height) > 0.01 || !width || img.width < 24)
        throw Error('Iris logo clipped or distorted');
    }
  });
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

// Reconstruct the landing plot from the labelled axis ticks and the source
// table. Exact ties should keep their IDs and share one position.
async function opening(page) {
  const table = fs
    .readFileSync(path.join(project, 'examples/scientific-plotting/iris/iris.csv'), 'utf8')
    .trim()
    .split(/\r?\n/)
    .slice(1)
    .map((line) => line.split(','));
  assert.equal(table.length, 150);
  const dots = await page.evaluate(() => {
    const positions = [...document.querySelectorAll('.flower-point')];
    const ticks = [...document.querySelectorAll('.scales text')];
    function locate(label, axis) {
      return Number(ticks.find((tick) => tick.textContent === label).getAttribute(axis));
    }
    const result = {};
    for (const dot of positions) {
      const x = dot.cx.baseVal.value,
        y = dot.cy.baseVal.value;
      const petal = 1 + (6 * (x - locate('1', 'x'))) / (locate('7', 'x') - locate('1', 'x'));
      const sepal = 4 + (4 * (y - locate('4', 'y') + 4)) / (locate('8', 'y') - locate('4', 'y'));
      for (const id of dot.dataset.ids.split(' ')) {
        if (id in result) throw Error('Duplicate flower ' + id);
        result[id] = [petal.toFixed(1), sepal.toFixed(1)];
      }
    }
    return { count: positions.length, measurements: result };
  });
  assert.equal(dots.count, 123);
  assert.equal(Object.keys(dots.measurements).length, 150);
  for (const [id, , sepal, , petal] of table)
    assert.deepEqual(dots.measurements[id], [petal, sepal], id);
  const replay = page.locator('.replay'),
    glass = page.locator('.magnify');
  if (page.viewportSize().width === 320) {
    assert.equal(await replay.isVisible(), false);
    assert.equal(await page.evaluate(() => document.getAnimations().length), 0);
  } else {
    await replay.click();
    const timings = await page.locator('.plate').evaluate((plate) => {
      const list = plate.getAnimations({ subtree: true });
      return {
        dots: list.filter((a) => a.effect.target.matches('.flower-point')).length,
        bloom: list.some((a) => a.animationName === 'bloom'),
        end: Math.max(...list.map((a) => a.effect.getComputedTiming().endTime)),
      };
    });
    assert.equal(timings.dots, 123);
    assert(timings.bloom && timings.end > 0 && timings.end < 3000);
    await page.waitForFunction(
      () => !document.querySelector('.plate').getAnimations({ subtree: true }).length,
    );
  }
  await glass.press('Enter');
  await page.locator('.glass').waitFor();
  const before = await page.locator('.glass').getAttribute('transform');
  await glass.press('ArrowLeft');
  assert.notEqual(await page.locator('.glass').getAttribute('transform'), before);
  await glass.press('Home');
  assert.match(await page.locator('#glass-help').textContent(), /073, 124 .*4\.9 cm .*6\.3 cm/);
  if (page.viewportSize().width === 390) {
    await glass.press('ArrowLeft');
    const target = await page.locator('.tie').boundingBox();
    await page.touchscreen.tap(target.x + target.width / 2, target.y + target.height / 2);
    await page.waitForFunction(() =>
      document.querySelector('#glass-help').textContent.includes('073, 124'),
    );
  }
  await glass.press('Escape');
  assert.equal(await glass.getAttribute('aria-pressed'), 'false');
  assert.equal(await page.locator('.glass').count(), 0);
}

async function catalog(page) {
  await page.goto(base + 'index.html');
  await settle(page);
  await opening(page);
  assert.equal(await page.locator('.top .brand').textContent(), 'Iris');
  assert.equal(await page.locator('.intro h1').textContent(), 'Iris');
  assert.match(await page.locator('.intro .kicker').textContent(), /77 AI clients/);
  const installs = await page.locator('#install .copybox code').allTextContents();
  assert.equal(installs[1], 'npx skills@latest add JLSteenwyk/iris');
  const prefix = "npx skills@1.12.2 add JLSteenwyk/iris -p --copy -a ";
  assert.equal(installs[0], prefix + "opencode --skill '*' -y");
  const client = page.locator('#client');
  assert.equal(await client.locator('option').count(), 78);
  for (const [key, path] of [['cursor','.agents'], ['claude-code','.claude'], ['eve','agent'], ['opencode','.agents']]) {
    await client.selectOption(key);
    assert.equal(await page.locator('#client-path').textContent(), path + '/skills/');
    assert.equal(await page.locator('.client-pip code').textContent(), 'python -m pip install -r ' + path + '/skills/iris/requirements.txt');
    assert.equal(await page.locator('#opencode .copybox code').textContent(), prefix + key + " --skill '*' -y");
  }
  assert.equal(installs[2], '/plugin marketplace add JLSteenwyk/iris\n/plugin install iris@iris');
  assert(installs.includes('python -m pip install -r .agents/skills/iris/requirements.txt'));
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
  await page.locator('#opencode .copy').click();
  await page.locator('#opencode .copy').filter({ hasText: /Copied|Selected/ }).waitFor();
  if (!offline)
    assert.equal(installs[0], await page.evaluate(() => navigator.clipboard.readText()));
  await page.locator('#install .copy').nth(1).click();
  if (!offline)
    assert.match(
      await page.evaluate(() => navigator.clipboard.readText()),
      /^npx skills@latest add JLSteenwyk\/iris$/,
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
    path.join(project, 'skills/iris/templates/bills/measurements.csv'),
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
  assert((await code.textContent()).startsWith('/' + slug + ' '));
  await page.locator('[data-mode=plugin]').click();
  assert((await code.textContent()).startsWith('/iris:' + slug + ' '));
  const copy = page.locator('.prompt .copy');
  await copy.click();
  await copy.filter({ hasText: /Copied|Selected/ }).waitFor();
  if (!offline)
    assert.equal(await code.textContent(), await page.evaluate(() => navigator.clipboard.readText()));
  await page.locator('[data-mode=plain]').click();
  assert(!(await code.textContent()).startsWith('/iris:'));
  const plain = await code.textContent();
  await page.locator('[data-mode=opencode]').click();
  assert.equal(await code.textContent(), 'Use the ' + slug + ' skill with my files. ' + plain);
  assert.equal(await page.locator('[data-mode=opencode]').getAttribute('aria-pressed'), 'true');
  await page.locator('[data-mode=codex]').click();
  assert((await code.textContent()).startsWith('Use $' + slug));
  return n;
}

async function joint(page, audit) {
  await page.goto(base + 'joint.html');
  await layout(page, audit);
  const keys = () => page.locator('tbody button').allTextContents();
  assert.deepEqual(await keys(), ['102', '115', '143']);
  await page.locator('#mode').selectOption('1');
  assert.deepEqual(await keys(), ['102', '112', '143']);
  await page.locator('tbody button').last().press('Enter');
  assert.deepEqual(await keys(), ['143']);
  await page.locator('#mode').selectOption('0');
  await page.locator('#record').selectOption('073');
  assert.deepEqual(await keys(), ['073', '124']);
  await page.locator('#focus').check();
  const coords = () =>
    page.locator('.ring').evaluateAll((rs) => rs.map((r) => [r.cx.baseVal.value, r.cy.baseVal.value]));
  const original = await coords();
  assert.equal(original.length, 3);
  await page.locator('#palette').selectOption('contrast_three');
  await page.locator('#vision').selectOption('gray');
  assert.deepEqual(await coords(), original);
  await page.locator('#next').press('Enter');
  assert(!(await keys()).includes('073'));
  if (!audit) return;
  const csv = fs
    .readFileSync(path.join(project, 'examples/scientific-plotting/iris/iris.csv'), 'utf8')
    .trim()
    .split(/\r?\n/)
    .slice(1)
    .map((r) => r.split(','));
  const result = await page.evaluate((rows) => {
    const ids = () => [...document.querySelectorAll('tbody button')].map((b) => b.textContent);
    const equal = (a, b) => JSON.stringify(a) === JSON.stringify(b);
    const table = new Map(rows.map((r) => [r[0], r]));
    for (const [id, row] of table) {
      document.querySelector('#record').value = id;
      document.querySelector('#record').dispatchEvent(new Event('change'));
      const match = rows.filter((r) => r[2] === row[2] && r[4] === row[4]).map((r) => r[0]);
      if (!equal(match, ids())) throw Error('Mismatched tie ' + id);
    }
    let clicks = 0;
    for (const node of document.querySelectorAll('[id^="bar-"] path,[id^="site-"] path')) {
      node.dispatchEvent(new MouseEvent('click', { bubbles: true }));
      const key = document.querySelector('#record').value;
      const columns = [[4, 2], [5, 3], [4], [2], [5], [3]][
        Number(document.querySelector('#mode').value)
      ];
      const match = rows
        .filter((r) => columns.every((j) => r[j] === table.get(key)[j]))
        .map((r) => r[0]);
      if (!equal(match, ids())) throw Error('Click membership ' + key);
      clicks++;
    }
    return [table.size, clicks];
  }, csv);
  assert.equal(result[0], 150);
  assert(result[1] >= 344);
}

async function colorReview(page) {
  await page.goto(base + 'vision/index.html');
  for (const mode of ['gray', 'protanomaly', 'deuteranomaly', 'tritanomaly', 'original']) {
    await page.locator('[data-mode="' + mode + '"]').click();
    const loaded = await page.locator('figure img').evaluateAll(async (images) => {
      await Promise.all(images.map((image) => image.decode()));
      return images.map((image) => image.getAttribute('src'));
    });
    assert.deepEqual(loaded, ['before-' + mode + '.png', 'after-' + mode + '.png']);
    assert.equal(await page.locator('[aria-pressed=true]').count(), 1);
    assert(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth));
  }
}

async function checkStudies(page, audit) {
  for (const [slug, count, rings, match] of [
    ['yeast-carbon-breadth', 853, 1, /standard/],
    ['godwit-migration', 9, 2, /E8/],
    ['trappist-1-transits', 7, 2, /Planet h/],
  ]) {
    await page.goto(base + slug + '.html');
    await settle(page);
    await layout(page, audit);
    const picker = page.locator('#record');
    assert.equal(await picker.locator('option').count(), count);
    assert.equal(await page.locator('#rings i').count(), rings);
    const initial = await picker.inputValue();
    await page.locator('#compare').click();
    assert.match(await page.locator('#info').innerText(), match);
    await page.locator('.zoom').click();
    assert(await page.locator('#scroll.big').isVisible());
    await page.keyboard.press('Escape');
    assert.equal(await page.locator('.zoom').getAttribute('aria-pressed'), 'false');
    await picker.selectOption('0');
    await page.locator('#prev').click();
    assert.equal(await picker.inputValue(), String(count - 1));
    await page.locator('#next').click();
    assert.equal(await picker.inputValue(), '0');
    // Select the final record via each linked mark, independently of the picker.
    for (let i = 0; i < rings; i++) {
      await picker.selectOption(initial);
      await page.evaluate((i) => {
        const img = document.querySelector('#img');
        const bounds = img.getBoundingClientRect();
        const row = JSON.parse(document.querySelector('#study-data').textContent).records.at(-1);
        const [x, y] = row.points[i];
        img.dispatchEvent(new MouseEvent('click', {
          clientX: Math.round(bounds.x + bounds.width * x / 100),
          clientY: Math.round(bounds.y + bounds.height * y / 100),
        }));
      }, i);
      assert.equal(await picker.inputValue(), String(count - 1));
    }
  }
}

async function checkTools(page, audit) {
  await page.goto(base + 'atlas.html');
  await settle(page);
  await layout(page, audit);
  const layouts = page.locator('.atlas-grid li:visible');
  assert.equal(await layouts.count(), 11);
  assert.equal(await page.locator('.atlas-grid a[download]').count(), 22);
  await page.locator('[data-filter="Images"]').click();
  assert.equal(await layouts.count(), 2);
  await page.fill('#search', 'scale bar');
  assert.equal(await layouts.count(), 1);
  await page.locator('#spatial [data-view="89"]').click();
  assert(await page.locator('#spatial-89').isVisible());
  await page.locator('#spatial [data-view="89"]').press('ArrowRight');
  assert(await page.locator('#spatial-183').isVisible());
  await page.locator('#spatial-183 .enlarge').click();
  assert(await page.locator('#viewer').isVisible());
  await page.keyboard.press('Escape');
  await page.fill('#search', 'unknownzz');
  await page.locator('[data-reset]').click();
  assert.equal(await layouts.count(), 11);
  await page.goto(base + 'figure-size.html');
  await settle(page);
  await layout(page, audit);
  const result = page.locator('#type-size .size-output strong');
  assert.equal(await result.textContent(), '3.1 pt');
  await page.fill('[name=placed]', '183');
  assert.equal(await result.textContent(), '6.4 pt');
  await page.fill('[name=original]', '0');
  assert.equal(await result.textContent(), '—');
  await page.locator('#type-size .reset').click();
  assert.equal(await result.textContent(), '3.1 pt');
  const ppi = page.locator('#resolution .size-output');
  assert((await ppi.textContent()).includes('1,052 pixels'));
  await page.fill('[name=width]', '25.4');
  await page.fill('[name=pixels]', '299');
  assert.equal(await ppi.locator('strong').textContent(), '299 ppi');
  assert((await ppi.textContent()).includes('reduce the print width'));
  await page.fill('[name=pixels]', '300');
  assert((await ppi.textContent()).includes('meets the chosen target'));
  await page.goto(base + 'colorblind-friendly.html#simulator');
  const input = page.locator('#local-figure');
  await input.setInputFiles(path.join(project, 'docs/vision/after-original.png'));
  await page.locator('#vision-preview').waitFor();
  await layout(page, audit);
  for (const mode of ['protanomaly', 'deuteranomaly', 'tritanomaly', 'gray', 'original']) {
    await page.locator('[data-model="' + mode + '"]').click();
    assert.equal(await page.locator('[data-model][aria-pressed=true]').count(), 1);
    if (audit) {
      // Compare all pixels against the independent Python rendering.
      const png = fs.readFileSync(path.join(project, 'docs/vision/after-' + mode + '.png'));
      const maxError = await page.evaluate(async (encoded) => {
        const expected = new Image();
        expected.src = 'data:image/png;base64,' + encoded;
        await expected.decode();
        const actual = document.querySelector('#vision-preview canvas');
        const ref = document.createElement('canvas');
        ref.width = expected.width;
        ref.height = expected.height;
        ref.getContext('2d').drawImage(expected, 0, 0);
        const pixels = c => c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
        const a = pixels(actual), b = pixels(ref);
        if (a.length !== b.length) throw Error('Dimensions changed');
        let max = 0;
        for (let i = 0; i < a.length; i++) max = Math.max(max, Math.abs(a[i] - b[i]));
        return max;
      }, png.toString('base64'));
      assert(maxError <= 1, mode + ' pixel error ' + maxError);
    }
  }
  await page.locator('#vision-preview .reset').click();
  assert(await page.locator('#vision-preview').isHidden());
  assert.equal(await input.inputValue(), '');
  await input.setInputFiles({ name: 'broken.png', mimeType: 'image/png', buffer: Buffer.from('invalid') });
  await page.locator('#image-state').filter({ hasText: 'Could not read' }).waitFor();
}


async function checkCNS(page, audit) {
  await page.goto(base + 'cns.html');
  await settle(page);
  await layout(page, audit);
  for (const name of ['cell', 'nature', 'science']) {
    const study = page.locator('#' + name);
    const pair = study.locator('.enlarge');
    assert.equal(await pair.count(), 2);
    assert.equal(await study.locator('a[download]').count(), 5);
    await page.locator('.cns-jump a[href="#' + name + '"]').click();
    const [a, b] = await pair.evaluateAll((links) =>
      links.map((link) => link.getBoundingClientRect().toJSON()),
    );
    if (page.viewportSize().width > 670) assert(a.right <= b.left && a.top === b.top);
    else assert(a.bottom <= b.top);
    for (const link of await pair.all()) {
      await link.click();
      assert(await page.locator('#viewer').isVisible());
      await page.locator('[data-size="large"]').click();
      const url = await page.locator('#proof-image').evaluate(async (img) => {
        await img.decode();
        return img.src;
      });
      assert.equal(url, await link.evaluate((node) => node.href));
      await page.keyboard.press('Escape');
      await page.locator('#viewer').waitFor({ state: 'hidden' });
    }
  }
  await page.locator('#flowers .textlink').click();
  await page.waitForURL(base + 'flowers.html');
  await layout(page, audit);
  assert.equal(await page.locator('#record option').count(), 150);
  const select = page.locator('#record');
  await select.selectOption({ index: 65 });
  const id = await select.inputValue();
  for (const width of ['183 mm', '89 mm']) {
    await page.getByRole('button', { name: width, exact: true }).click();
    await page.locator('#plot').evaluate((img) => img.decode());
    assert.equal(await page.locator('#follow').inputValue(), id);
    assert.equal(await select.inputValue(), id);
    assert.equal(await page.locator('#rings .ring').count(), 3);
  }
  await page.locator('#next').click();
  assert.notEqual(await select.inputValue(), id);
}


async function run() {
  const browser = await chromium.launch({ headless: true });
  try {
    for (const width of [1440, 320, 390, 768, 1024]) {
      const context = await browser.newContext({
        viewport: { width, height: 897 },
        offline,
        reducedMotion: width === 320 ? 'reduce' : 'no-preference',
        hasTouch: width === 390,
      });
      // Use only these isolated pages. A file: URL has no web origin.
      await context.grantPermissions(
        ['clipboard-read', 'clipboard-write'],
        offline ? {} : { origin: new URL(base).origin },
      );
      const page = await context.newPage();
      const errors = [];
      page.setDefaultTimeout(15000);
      page.on('pageerror', (e) => errors.push(e.message));
      page.on('response', (r) => {
        if (!r.ok() && r.status() !== 304) errors.push(r.status() + ' ' + r.url());
      });
      page.on('request', (r) => {
        if (!r.url().startsWith(base) && !r.url().startsWith('data:') && !r.url().startsWith('blob:'))
          errors.push('Outbound request ' + r.url());
      });
      const audit = width === 1440;
      await checkCNS(page, audit);
      await checkStudies(page, audit);
      await checkTools(page, audit);
      await catalog(page);
      await layout(page, audit);
      await page.locator('#opencode a[href="iris.html#opencode-prompt"]').click();
      await page.locator('[data-mode=opencode][aria-pressed=true]').waitFor();
      assert.match(await page.locator('.prompt code').textContent(), /^Use the iris skill /);
      let views = 0;
      for (const slug of slugs) {
        try {
          views += await casePage(page, slug, audit);
        } catch (error) {
          console.error(slug, width, 'px');
          throw error;
        }
      }
      await page.goto(base + 'python-r.html');
      await settle(page);
      await layout(page, audit);
      assert.equal(await page.locator('#rebuild .copybox').count(), 2);
      for (const [label, proof] of [['Python', 'rows_python'], ['R', 'rows_r']]) {
        await page.getByRole('button', {name: label, exact: true}).click();
        await settle(page);
        assert((await page.locator('.view:not([hidden]) img').getAttribute('src')).includes(proof));
      }
      await colorReview(page);
      await page.goto(base + 'graphical-abstract.html#trace');
      await visibleTogether(page);
      await page.locator('#record-viewer summary').press('Enter');
      await page.locator('.pin').first().waitFor({ state: 'detached' });
      await page.locator('#record-viewer summary').press('Enter');
      await visibleTogether(page);
      await joint(page, audit);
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
          ' views, 344 penguin records, 123 iris targets and paired plots.',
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
