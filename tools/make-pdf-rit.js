// Builds rit/brief.pdf from rit/index.html in print ("brief") mode: no sliders,
// with the "Compound stress" scenario shown as a static figure.
// Usage: node tools/make-pdf-rit.js
const { chromium } = require('playwright');
const path = require('path');
const { pathToFileURL } = require('url');
(async () => {
  const page = path.resolve(__dirname, '../rit/index.html');
  const out = path.resolve(__dirname, '../rit/brief.pdf');
  const b = await chromium.launch(process.env.PW_CHANNEL ? { channel: process.env.PW_CHANNEL } : {});
  const p = await b.newPage({ viewport: { width: 1100, height: 1400 } });
  await p.goto(pathToFileURL(page).href + '?brief&preset=' + encodeURIComponent('Compound stress'));
  await p.waitForTimeout(1800);
  await p.pdf({ path: out, format: 'Letter', printBackground: true, scale: 0.7,
    margin: { top: '0.4in', bottom: '0.4in', left: '0.45in', right: '0.45in' } });
  await b.close();
  console.log('wrote', out);
})();
