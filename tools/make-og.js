// Builds columbia/og-image.png (the 1200x630 link-preview card) from tools/og.html.
const { chromium } = require('playwright');
const path = require('path');
const { pathToFileURL } = require('url');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1200, height: 630 } });
  await p.goto(pathToFileURL(path.resolve(__dirname, 'og.html')).href);
  await p.waitForTimeout(1500);
  const out = path.resolve(__dirname, '../columbia/og-image.png');
  await p.screenshot({ path: out });
  await b.close();
  console.log('wrote', out);
})();
