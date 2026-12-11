// Builds ub/og-image.png (the 1200x630 link-preview card) from tools/og-ub.html.
const { chromium } = require('playwright');
const path = require('path');
const { pathToFileURL } = require('url');
(async () => {
  const b = await chromium.launch(process.env.PW_CHANNEL ? { channel: process.env.PW_CHANNEL } : {});
  const p = await b.newPage({ viewport: { width: 1200, height: 630 } });
  await p.goto(pathToFileURL(path.resolve(__dirname, 'og-ub.html')).href);
  await p.waitForTimeout(1500);
  const out = path.resolve(__dirname, '../ub/og-image.png');
  await p.screenshot({ path: out });
  await b.close();
  console.log('wrote', out);
})();
