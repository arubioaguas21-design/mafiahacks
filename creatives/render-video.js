// Renderiza los vídeos de anuncios a MP4 (H.264, 30 fps, sin audio).
// Uso: node creatives/render-video.js [video] [formato]   p.ej. node creatives/render-video.js reyes 9x16
// Fecha de Reyes: FECHA="21 de diciembre" node creatives/render-video.js reyes
const { chromium } = require("playwright");
const path = require("path");
const fs = require("fs");
const { execFileSync } = require("child_process");

const FPS = 30;
const videos = process.argv[2] ? [process.argv[2]] : ["ritual", "cuentas", "reyes"];
const formats = { "9x16": 1920, "4x5": 1350 };
const fmts = process.argv[3] ? [process.argv[3]] : Object.keys(formats);
const outDir = path.join(__dirname, "export", "videos");
fs.mkdirSync(outDir, { recursive: true });

(async () => {
  const browser = await chromium.launch({ args: ["--allow-file-access-from-files"] });
  for (const v of videos) for (const f of fmts) {
    const H = formats[f];
    const tmp = fs.mkdtempSync(path.join(require("os").tmpdir(), "vid-"));
    const page = await browser.newPage({ viewport: { width: 1080, height: H } });
    const q = new URLSearchParams({ v, h: H, ...(process.env.FECHA ? { fecha: process.env.FECHA } : {}) });
    await page.goto("file://" + path.join(__dirname, "src/video.html") + "?" + q);
    await page.waitForLoadState("networkidle");
    await page.evaluate(() => window.ready);
    const dur = await page.evaluate(() => window.DURATION);
    const n = Math.round(dur * FPS);
    for (let i = 0; i < n; i++) {
      await page.evaluate((t) => window.render(t), i / FPS);
      await page.screenshot({ path: path.join(tmp, String(i).padStart(4, "0") + ".jpg"), type: "jpeg", quality: 92 });
    }
    await page.close();
    const out = path.join(outDir, `video-${v}-${f}.mp4`);
    execFileSync("ffmpeg", ["-y", "-loglevel", "error", "-framerate", String(FPS), "-i", path.join(tmp, "%04d.jpg"),
      "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium", "-movflags", "+faststart", out]);
    fs.rmSync(tmp, { recursive: true });
    console.log("✓", path.relative(process.cwd(), out), `(${dur}s)`);
  }
  await browser.close();
})();
