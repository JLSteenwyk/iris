// Render the social preview directly from the same SVG and self-hosted type as the site.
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
      .top, .actions, .plate-tools, .plate-key, .skip, #skills, .spotlight, #install, footer {display:none;}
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
    await page.screenshot({ path: path.join(docs, 'images', 'cover.png') });
    await context.close();
  } finally {
    await browser.close();
  }
}
cover().catch((err) => {
  console.error(err);
  process.exitCode = 1;
});
