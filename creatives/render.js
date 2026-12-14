// Renderiza todos los creativos a PNG: node creatives/render.js
const { chromium } = require("playwright");
const path = require("path");
const ids = { f1: "feed-01-cabina-en-casa", f2: "feed-02-ritual-10-min", f3: "feed-03-comparativa", f4: "feed-04-garantia-30-dias", f5: "feed-05-tres-luces",
  s1: "story-01-cabina-en-casa", s2: "story-02-precio", s3: "story-03-garantia" };
(async () => {
  const browser = await chromium.launch();
  for (const [id, name] of Object.entries(ids)) {
    const h = id.startsWith("s") ? 1920 : 1350;
    const page = await browser.newPage({ viewport: { width: 1080, height: h } });
    await page.goto("file://" + path.join(__dirname, "src/ads.html") + "#" + id);
    await page.waitForLoadState("networkidle");
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({ path: path.join(__dirname, "export", name + ".png") });
    await page.close();
    console.log("✓", name);
  }
  await browser.close();
})();
