// node covers.js OUTDIR   draws the 1280x720 thumbnail options for the lantern duel
const { chromium } = require('playwright'), A = require('./art.js'), { g, flip, p, line } = A;
const dark = o => `<rect width="1920" height="1080" fill="#050a18" opacity="${o}"/>`;
const C = {
  'anchor-stopped': A.seabed(2, { blur: 1, wall: -40, horizon: 860, whale: 0, ships: 0 }) + A.lampGlow(1500, 300, 1000, 0) + g(A.ansaFace(0), 1130, 560, 1.5) + g(A.anchor, 60, 560, 2.3, -90),
  'sea-wall': A.seabed(1, { wall: 40, horizon: 900, ships: 0 }) + A.lampGlow(960, 560, 900, 0) + g(A.ansaFull(0), 930, 1050, 1.45),
  'last-flame': A.seabed(4, { blur: 1, wall: -40, horizon: 1000, whale: 0, ships: 0 }) + dark(.45) + A.lampGlow(960, 560, 1000, 0) + g(A.pole(0), 670, 1430, 4.7) + A.lampGlow(960, 420, 420, 0),
  'two-faces': `<clipPath id="L"><path d="M0,0 L1010,0 L910,1080 L0,1080Z"/></clipPath><clipPath id="R"><path d="M1010,0 L1920,0 L1920,1080 L910,1080Z"/></clipPath><g clip-path="url(#L)">` + '<rect width="1920" height="1080" fill="#0d4760"/>' + g(A.drayFace(0, { rage: 1 }), 470, 480, 1.4) + '</g><g clip-path="url(#R)"><rect width="1920" height="1080" fill="#e98a5c"/>' + g(A.ansaFace(0), 1440, 530, 1.4) + '</g>' + line('M1010,0 L910,1080', 16, '#fff3c4'),
  'sinking': '<rect width="1920" height="1080" fill="url(#sea)"/>' + dark(.35) + '<rect width="1920" height="1080" filter="url(#caust)" opacity=".18"/>' + g(A.drayFull(0, { arm: 30 }), 1230, 130, 1.45, 152) + [...Array(14)].map((_, i) => `<circle cx="${820 + (i * 137) % 420}" cy="${40 + (i * 71) % 420}" r="${8 + (i * 5) % 20}" fill="none" stroke="#a9f0e6" stroke-width="5"/>`).join(''),
  // improved versions of the two leaders
  'sinking-lamp': '<rect width="1920" height="1080" fill="url(#sea)"/>' + dark(.62) + '<rect width="1920" height="1080" filter="url(#caust)" opacity=".1"/>' + g(A.drayFace(0, { rage: 1 }), 760, 520, 1.45, -14) + g(A.pole(0), 1180, 1250, 3) + A.lampGlow(1366, 580, 900, 0) + [...Array(9)].map((_, i) => `<circle cx="${620 + (i * 97) % 330}" cy="${30 + (i * 61) % 210}" r="${10 + (i * 7) % 22}" fill="none" stroke="#a9f0e6" stroke-width="6"/>`).join(''),
  'anchor-close': A.seabed(2, { blur: 1, wall: -40, horizon: 1000, whale: 0, ships: 0 }) + A.lampGlow(1560, 300, 900, 0) + g(A.ansaFace(0, { look: -14 }), 1060, 580, 1.75) + g(A.anchor, 10, 590, 2.5, -90),
};
(async () => {
  const b = await chromium.launch(), pg = await b.newPage({ viewport: { width: 1280, height: 720 } });
  for (const [id, s] of Object.entries(C)) { await pg.setContent(`<body style="margin:0">${A.wrap(0, s).replace('width="1920" height="1080" viewBox', 'width="1280" height="720" viewBox')}</body>`); await pg.screenshot({ path: `${process.argv[2]}/${id}.png` }); }
  await b.close();
})();
