// node render.js OUTDIR [seconds...]   renders stills at those times, or all 24 fps frames; existing frames are skipped
const { chromium } = require('playwright'), fs = require('fs'), path = require('path'), { TOTAL, frame } = require('./art.js');
(async () => {
  const [out, ...at] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch(), pg = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  const jobs = at.length ? at.map(s => [+s, `still-${s}.png`]) : Array.from({ length: Math.round(TOTAL * 24) }, (_, i) => [i / 24, String(i).padStart(5, '0') + '.png']);
  for (const [t, name] of jobs) { const f = path.join(out, name); if (!at.length && fs.existsSync(f)) continue; await pg.setContent(`<body style="margin:0">${frame(t)}</body>`); await pg.screenshot({ path: f }); }
  await b.close();
})();
