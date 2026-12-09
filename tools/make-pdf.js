// Builds columbia/vision.pdf from columbia/index.html in print ("brief") mode.
// Usage: node tools/make-pdf.js [link-to-print]   (default: stevevassallo.com/columbia)
const { chromium } = require('playwright');
const path = require('path');
const { pathToFileURL } = require('url');
(async () => {
  const link = process.argv[2] || 'stevevassallo.com/columbia';
  const page = path.resolve(__dirname, '../columbia/index.html');
  const out = path.resolve(__dirname, '../columbia/vision.pdf');
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1100, height: 1400 } });
  await p.goto(pathToFileURL(page).href + '?brief&preset=' + encodeURIComponent('Compound stress') + '&url=' + encodeURIComponent(link));
  await p.waitForTimeout(1800);
  await p.pdf({ path: out, format: 'Letter', printBackground: true, scale: 0.7,
    margin: { top: '0.4in', bottom: '0.4in', left: '0.45in', right: '0.45in' } });
  await b.close();
  console.log('wrote', out);
})();
