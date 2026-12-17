// Rasterises SVG files to PNGs, 1280 x 720: node raster.js jobs.json ([[svg, png], ...]).
// Chromium from PW_CHROMIUM, else Playwright's own.
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const jobs = JSON.parse(fs.readFileSync(process.argv[2]));
  const opts = process.env.PW_CHROMIUM ? { executablePath: process.env.PW_CHROMIUM } : {};
  const browser = await chromium.launch(opts);
  const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
  for (const [svg, png] of jobs) {
    await page.setContent(`<html><body style="margin:0">${fs.readFileSync(svg, 'utf8')}</body></html>`);
    await page.screenshot({ path: png });
  }
  await browser.close();
})();
