// Render previews from the opening plate, visible proofs and self-hosted type.
// Run "node tools/cover.cjs" after regenerating docs/index.html.
'use strict';
const { chromium } = require('playwright');
const path = require('node:path');
const { pathToFileURL } = require('node:url');

async function cover() {
  const docs = path.resolve(__dirname, '..', 'docs');
  const browser = await chromium.launch({ headless: true });
  try {
    const context = await browser.newContext({
      viewport: { width: 1200, height: 630 },
      offline: true,
      reducedMotion: 'reduce',
    });
    const page = await context.newPage();
    await page.goto(pathToFileURL(path.join(docs, 'index.html')).href);
    await page.addStyleTag({
      content: `
      .top, .actions, .plate-tools, .plate-key, .skip, #skills, #studies, .spotlight, #install, footer {display:none;}
      .wrap {width:100%;}
      .hero {height:630px; padding:0 35px 0 68px;grid-template-columns:46fr 54fr;}
      .intro h1 {font-size:178px; margin:34px 0 0;}
      .intro p:not(.tagline) {font-size:19px; max-width:38ch;}
      .intro .kicker {font-size:14px;}
      .intro .kicker::before {display:none;}
      .botanical {width:100%;}
    `,
    });
    await page.evaluate(async () => {
      const iris = document.querySelector('.top .emblem').cloneNode();
      document.querySelector('.intro .kicker').prepend(iris);
      await iris.decode();
      await document.fonts.ready;
      if (document.fonts.status !== 'loaded' || [...document.fonts].some((f) => f.status === 'error'))
        throw new Error('Cover font failed to load');
    });
    const cnsOnly = process.argv.includes('--cns');
    if (!cnsOnly) await page.screenshot({ path: path.join(docs, 'images', 'cover.png') });
    const pages = await page.locator('.case-link, .paper-card, #about .textlink, #workbench a[href$=".html"]').evaluateAll((links) =>
      links.map((a) => a.href),
    );
    const cns = pathToFileURL(path.join(docs, 'cns.html')).href;
    for (const url of cnsOnly ? [cns] : [...pages, cns]) {
      await page.goto(url);
      const output = await page.evaluate(async () => {
        const brand = document.querySelector('.brand');
        const heading = document.querySelector('.heading h1, .paper-opening h1, .cns-opening h1');
        const atlas = document.querySelector('.atlas-grid');
        const measure = document.querySelector('.measure-example');
        const question = document.querySelector('.reason h2, .paper-opening h2') || document.createElement('h2');
        if (atlas) question.textContent = 'Compare 11 layouts at one and two columns.';
        if (measure) question.textContent = 'What happens to labels and resolution at print size?';
        const caption = document.querySelector('.reason .eyebrow, .paper-opening .eyebrow, .atlas-heading .eyebrow, .measure-heading .eyebrow, .cns-opening .eyebrow');
        const proof = document.querySelector('.view:not([hidden]) img, #figure #img, .proof-pair figure:last-child img, #cell .cns-pane:last-child img');
        if (document.querySelector('.cns-opening')) {
          question.textContent = 'Compare original figures from Cell, Nature and Science with Iris redraws.';
          caption.textContent = 'Hansen et al. · Cell 3C · CC BY 4.0';
        }
        const text = document.createElement('section');
        text.append(brand, heading, question, caption);
        document.body.replaceChildren(text, proof);
        await Promise.all([proof.decode(), document.fonts.ready]);
        return new URL(document.querySelector('[property="og:image"]').content).pathname;
      });
      await page.addStyleTag({
        content: `
          body {display:grid; grid-template-columns:44% 56%; align-items:center;
            padding:44px 42px 44px 56px; height:630px;}
          section {padding-right:35px;}
          .brand {font-size:38px; margin-bottom:48px;}
          .emblem {width:54px; height:54px;}
          h1 {font-size:65px; line-height:1; margin:0;}
          h2 {font:400 28px/1.3 var(--sans); color:var(--muted); margin:24px 0 38px;
            text-wrap:pretty; letter-spacing:-.015em;}
          .eyebrow {font-size:14px; line-height:1.5; color:var(--blue);}
          body > img {display:block; width:100%; height:auto; max-height:540px; object-fit:contain;}
        `,
      });
      const fits = await page.evaluate(async () => {
        await document.fonts.ready;
        const box = document.querySelector('section').getBoundingClientRect();
        return box.top >= 24 && box.bottom <= 606 && document.body.scrollWidth === 1200;
      });
      if (!fits) throw Error('Text exceeds preview bounds on ' + url);
      await page.screenshot({ path: path.join(docs, 'images', path.basename(output)) });
    }
    await context.close();
  } finally {
    await browser.close();
  }
}
cover().catch((err) => {
  console.error(err);
  process.exitCode = 1;
});
