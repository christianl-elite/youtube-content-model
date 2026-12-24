// Draws the ancient history covers as lit relief shapes. Run: node render_covers.js [name ...]
const fs = require('fs'), path = require('path'), { chromium } = require('playwright');
const OUT = path.join(__dirname, '../../40-data/41-packages/covers');
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const el = (cx, cy, rx, ry, f, rot = 0) => `<ellipse cx="${cx}" cy="${cy}" rx="${rx}" ry="${ry}" fill="${f}" transform="rotate(${rot} ${cx} ${cy})"/>`;
const P = (d, f, x = '') => `<path d="${d}" fill="${f}" ${x}/>`;
const R = (x, y, w, h, f, r = 0, x2 = '') => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${f}" ${x2}/>`;
const G = (s, t = '', f = '') => `<g ${t ? `transform="${t}"` : ''} ${f ? `filter="url(#${f})"` : ''}>${s}</g>`;
const line = (d, c, w, x = '') => `<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" ${x}/>`;
// tapered limb between two round joints
const L = (x1, y1, r1, x2, y2, r2, f) => {
  const a = Math.atan2(y2 - y1, x2 - x1), s = Math.sin(a), c = Math.cos(a);
  return el(x1, y1, r1, r1, f) + el(x2, y2, r2, r2, f) +
    P(`M${x1 + s * r1} ${y1 - c * r1}L${x2 + s * r2} ${y2 - c * r2}L${x2 - s * r2} ${y2 + c * r2}L${x1 - s * r1} ${y1 + c * r1}Z`, f);
};
const chain = (pts, f) => pts.slice(1).map((p, i) => L(...pts[i], ...p, f)).join('');
const relief = (id, blur, scale, spec) => `<filter id="${id}" x="-20%" y="-20%" width="140%" height="140%">
 <feGaussianBlur in="SourceAlpha" stdDeviation="${blur}" result="b"/>
 <feDiffuseLighting in="b" surfaceScale="${scale}" diffuseConstant="1.25" lighting-color="#fff" result="d"><feDistantLight azimuth="225" elevation="48"/></feDiffuseLighting>
 <feComposite in="SourceGraphic" in2="d" operator="arithmetic" k1="1.05" k2="0.08" result="m"/>
 <feSpecularLighting in="b" surfaceScale="${scale}" specularConstant="${spec}" specularExponent="70" lighting-color="#fff1d0" result="s"><feDistantLight azimuth="225" elevation="48"/></feSpecularLighting>
 <feComposite in="m" in2="s" operator="arithmetic" k2="1" k3="1" result="x"/><feComposite in="x" in2="SourceAlpha" operator="in"/></filter>`;
const defs = `<defs>${relief('big', 26, 26, .55)}${relief('mid', 12, 13, .4)}${relief('small', 5, 6, .3)}
 <filter id="soft" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="28"/></filter><filter id="soft2"><feGaussianBlur stdDeviation="9"/></filter>
 <filter id="grain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".55" numOctaves="3" seed="4"/><feColorMatrix values="0 0 0 0 .5 0 0 0 0 .5 0 0 0 0 .5 .9 0 0 0 -.33"/></filter>
 <radialGradient id="vig" cx=".5" cy=".45" r=".78"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".6"/></radialGradient></defs>`;
const bg = (a, b, c = b) => `<linearGradient id="bg" x2="0" y2="1"><stop stop-color="${a}"/><stop offset=".6" stop-color="${b}"/><stop offset="1" stop-color="${c}"/></linearGradient>${R(0, 0, 1080, 1920, 'url(#bg)')}`;
const glow = (x, y, rx, ry, c, o = .8) => `<g opacity="${o}" filter="url(#soft)">${el(x, y, rx, ry, c)}</g>`;

function tablet(w, h, clay, ink, cracked) {
  let s = P(`M${w * .06} ${h * .03}Q${w / 2} ${-h * .025} ${w * .94} ${h * .03}Q${w * 1.03} ${h / 2} ${w * .95} ${h * .97}Q${w / 2} ${h * 1.025} ${w * .05} ${h * .97}Q${-w * .03} ${h / 2} ${w * .06} ${h * .03}Z`, clay);
  s = G(s, '', 'big'); let m = '';
  const u = w / 11;
  for (let y = h * .09; y < h * .9; y += u * 1.35) {
    m += line(`M${w * .08} ${y + u * 1.02}H${w * .92}`, ink, u * .05, 'opacity=".45"');
    for (let x = w * .1; x < w * .86; x += u * (.62 + rnd() * .4)) {
      const k = u * (.42 + rnd() * .3), t = [0, 90, 45, 0][Math.floor(rnd() * 4)];
      m += P(`M0 ${-k * .32}L${k * .34} 0L${k * 1.35} ${k * .05}L${k * .34} ${k * .12}L0 ${k * .4}Z`, ink, `transform="translate(${x} ${y + (t ? 0 : u * .4)}) rotate(${t})"`);
    }
  }
  if (cracked) m += line(`M${w * .97} ${h * .2}L${w * .8} ${h * .27}L${w * .83} ${h * .34}L${w * .62} ${h * .42}`, ink, u * .14);
  return s + m;
}
// nude athlete, about 1000 tall, feet at y=1000, centre x=0
const athlete = (f, arms = 'fists') => {
  const A = arms === 'fists'
    ? chain([[-128, 235, 50], [-190, 375, 40], [-105, 285, 30], [-92, 262, 42]], f) + chain([[128, 235, 50], [205, 370, 40], [150, 220, 30], [146, 190, 42]], f)
    : chain([[-128, 235, 50], [-172, 400, 37], [-165, 545, 26], [-165, 580, 32]], f) + chain([[128, 235, 50], [172, 400, 37], [165, 545, 26], [165, 580, 32]], f);
  return chain([[-62, 540, 74], [-78, 745, 47], [-84, 800, 50], [-86, 950, 27]], f) + chain([[62, 540, 74], [82, 745, 47], [90, 800, 50], [92, 950, 27]], f) +
    el(-100, 978, 52, 24, f) + el(106, 978, 52, 24, f) + chain([[0, 280, 118], [0, 400, 92], [0, 500, 104]], f) + chain([[-85, 225, 66], [85, 225, 66]], f) +
    L(0, 90, 44, 0, 190, 52, f) + el(0, 62, 62, 80, f) + A;
};
const muscles = (d, o = .35) => `<g opacity="${o}">` + line('M0 235V500M-92 318Q-45 350 0 318Q45 350 92 318M-58 395H58M-52 445H52M-90 505Q-30 560 0 590Q30 560 90 505', d, 9) + '</g>';
const statue = (t, f, d, arms, b = 'mid') => G(G(athlete(f, arms), '', b) + muscles(d) + G(P('M-112 470Q0 520 112 470L130 700Q60 730 20 690Q-50 740 -132 700Z', '#a8702c') + line('M-60 520L-80 690M0 530L-10 690M60 520L78 690', d, 7, 'opacity=".5"'), '', 'small') + G(P('M-66 45Q-70 -28 0 -32Q70 -28 66 45Q40 12 0 14Q-40 12 -66 45Z', d), '', 'small') + line('M-34 62H-14M14 62H34M0 62V88M-16 108H16', d, 8), t);
// robed figure, 1000 tall, centre x=0
const robe = (f, hair, skin, extra = '') => G(P('M-70 170Q-190 190 -210 420L-245 1000H245L210 420Q190 190 70 170Z', f), '', 'mid') + G(L(0, 100, 40, 0, 175, 46, skin) + el(0, 78, 64, 82, skin), '', 'small') + G(P('M-74 80Q-84 -22 0 -24Q84 -22 74 80Q60 20 0 22Q-60 20 -74 80Z', hair) + (extra.includes('beard') ? P('M-64 92Q-60 215 0 235Q60 215 64 92Q30 118 0 112Q-30 118 -64 92Z', hair) : ''), '', 'small');
const backRobe = (f, hair) => G(P('M-70 160Q-200 180 -215 420L-250 1000H250L215 420Q200 180 70 160Z', f), '', 'mid') + G(el(0, 78, 72, 92, hair), '', 'small') + line('M-60 260Q-100 600 -120 980M40 240Q70 600 90 980', '#000', 10, 'opacity=".28"');
function wall(y, h, f, d, o = .4) {
  let s = R(0, y, 1080, h, f), m = '';
  for (let x = -20; x < 1080; x += 150) s += R(x, y - 90, 90, 95, f, 6);
  for (let r = 0, yy = y + 60; yy < y + h; yy += 74, r++) m += line(`M0 ${yy}H1080`, d, 4);
  return G(s, '', 'small') + `<g opacity="${o}">${m}</g>`;
}
const gold = '#d9a441', bronze = '#c98a3c', dkbr = '#4a2a10';
const lion = (x, y, s, flip) => G(P('M0 60Q10 20 50 26L150 30Q190 0 220 30Q232 58 206 74L190 78L196 140H172L164 96L70 94L62 140H38L36 88Q14 92 0 60Z', gold) + line('M4 58Q-40 40 -30 0', gold, 9), `translate(${x} ${y}) scale(${flip ? -s : s} ${s})`);

function bandaged(eye, wrap, skin) {
  const base = G(P('M-330 1150Q-330 860 -120 800H120Q330 860 330 1150V1500H-330Z', '#5b1f1a') + '', '', 'big') +
    G(L(0, 600, 150, 0, 850, 165, skin), '', 'big') + G(P('M-250 260Q-250 -70 0 -80Q250 -70 250 260Q250 520 130 640Q60 700 0 700Q-60 700 -130 640Q-250 520 -250 260Z', skin), '', 'big');
  const beard = G(P('M-215 500Q-190 860 0 900Q190 860 215 500Q120 610 0 590Q-120 610 -215 500Z', '#17100c'), '', 'mid') + line('M-70 622Q0 600 70 622', '#7a3a2a', 22);
  const eyes = [-1, 1].map(s => G(el(s * 105, 232, 58, 27, '#f3e9d8') + el(s * 105 - 2, 232, 26, 27, eye) + el(s * 105 - 2, 232, 11, 12, '#000') + el(s * 105 + 8, 223, 6, 6, '#fff')) + line(`M${s * 168} 212Q${s * 105} 186 ${s * 46} 226`, '#140c08', 13) + line(`M${s * 190} 168Q${s * 110} 128 ${s * 36} 188`, '#140c08', 28)).join('');
  // cloth across the missing nose and ears, and around the shaved head
  const W = (d) => G(P(d, wrap), '', 'small');
  const cloth = W('M-272 300Q0 268 272 300L262 398Q0 372 -262 398Z') + W('M-262 372Q0 352 262 378L240 476Q0 452 -244 470Z') +
    W('M-262 160Q-268 -100 0 -106Q268 -100 262 160Q150 70 0 72Q-150 70 -262 160Z') + W('M-282 120L-222 100L-216 470L-256 440Q-292 300 -282 120Z') + W('M282 120L222 100L216 470L256 440Q292 300 282 120Z') +
    line('M-250 60Q0 -40 250 70M-246 10Q0 -84 246 20', '#7d6a50', 7, 'opacity=".55"') +
    `<g filter="url(#soft2)" opacity=".85">${el(4, 372, 46, 20, '#7c1a14')}${el(-8, 396, 16, 34, '#7c1a14')}</g>`;
  return base + beard + eyes + cloth;
}
const S = {
  // Ea-nasir
  'copper-monolith': () => bg('#1c0f0a', '#8a3b17', '#2a130a') + glow(540, 760, 430, 700, '#ff9b3d', .75) + R(0, 1560, 1080, 360, '#1b0d07') + G(tablet(640, 1130, '#c08a55', '#4a2812', '#8a3b17'), 'translate(220 330)') + G(backRobe('#14222e', '#0b0f14'), 'translate(540 1290) scale(.5)'),
  'copper-doorway': () => bg('#0e1518', '#1b2a30', '#0a0f11') + R(250, 270, 580, 1450, '#e8a04a') + glow(540, 800, 260, 520, '#ffe0a0', .9) + G(robe('#7a2318', '#120b08', '#a8683d', 'beard'), 'translate(540 560) scale(1.12)') + G(chain([[-130, 330, 46], [-120, 500, 38], [-10, 520, 34]], '#a8683d') + '', 'translate(540 560) scale(1.12)', 'small') + G(P('M-150 -40L150 -40L190 50H-190Z', '#3f6f5c'), 'translate(560 1100)', 'mid'),
  'copper-stylus': () => bg('#26343b', '#0f181c') + G(tablet(1240, 1500, '#b98352', '#4a2812'), 'translate(-120 760) rotate(-7)') + glow(560, 1010, 150, 60, '#2a1408', .9) + G(P('M520 1040L590 1010L980 120L900 80Z', '#e6cf9a'), '', 'mid') + G(chain([[1130, 210, 130], [900, 420, 120], [800, 560, 92]], '#9a5a34') + chain([[860, 380, 62], [720, 470, 52], [690, 610, 42]], '#a8653c') + chain([[930, 520, 62], [800, 640, 50], [700, 700, 40]], '#8f5230'), '', 'mid'),
  'copper-messenger': () => bg('#f0a94e', '#d8702c', '#5a2410') + glow(540, 620, 260, 260, '#fff0b8', .95) + P('M0 1250Q300 1160 620 1240T1080 1200V1920H0Z', '#7a3515') + G(backRobe('#1a2026', '#0d0f12') + chain([[190, 300, 50], [270, 450, 40], [300, 610, 32]], '#7d4526') + P('M270 600Q240 720 260 800Q300 830 345 800Q360 700 330 600Z', '#3d2a18'), 'translate(510 560) scale(1.05)'),
  'copper-tombstone': () => bg('#0f2230', '#3f6d7a', '#c79a5c') + glow(780, 380, 130, 130, '#fff3d0', .9) + G(R(40, 1080, 120, 420, '#2f4a52') + R(890, 1000, 130, 500, '#2f4a52') + R(760, 1200, 110, 300, '#35525a'), '', 'small') + G(tablet(560, 1100, '#d09a62', '#55301a', false), 'translate(290 470) rotate(-6)') + G(P('M0 1430Q280 1340 560 1420T1080 1390V1920H0Z', '#b98648'), '', 'mid'),
  'copper-monolith-close': () => bg('#1c0f0a', '#9a4318', '#2a130a') + glow(540, 760, 460, 760, '#ff9b3d', .7) + G(tablet(900, 1500, '#c08a55', '#4a2812', true), 'translate(90 150)') + glow(540, 1500, 330, 420, '#140805', .85) + G(robe('#b3271c', '#120b08', '#b97548', 'beard'), 'translate(540 1010) scale(.98)'),
  'copper-stylus-close': () => bg('#26343b', '#0f181c') + G(tablet(1700, 1900, '#b98352', '#3c1e0c', true), 'translate(-330 620) rotate(-7)') + line('M500 1130L380 1080L300 1130L180 1090M500 1130L560 1260L520 1360L600 1480M500 1130L640 1200L760 1180L900 1260', '#2a1408', 16) + glow(500, 1130, 130, 60, '#2a1408', .9) + G(G(P('M520 1040L590 1010L980 120L900 80Z', '#f2dda6'), '', 'mid') + G(chain([[1130, 210, 130], [900, 420, 120], [800, 560, 92]], '#9a5a34') + chain([[860, 380, 62], [720, 470, 52], [690, 610, 42]], '#a8653c') + chain([[930, 520, 62], [800, 640, 50], [700, 700, 40]], '#8f5230'), '', 'mid'), 'translate(-200 -160) scale(1.25)'),
  // the statue
  'statue-seabed': () => bg('#0fa3a8', '#075463', '#02202b') + `<g opacity=".28" filter="url(#soft)">${P('M380 -40L700 -40L960 1500H160Z', '#d8fff0')}</g>` + statue('translate(540 330) scale(1.28)', bronze, dkbr, 'down', 'big') + G(P('M0 1560Q260 1450 540 1520T1080 1480V1920H0Z', '#0b3d42'), '', 'mid'),
  'statue-face-seabed': () => bg('#12b3b0', '#075868', '#021f2a') + `<g opacity=".3" filter="url(#soft)">${P('M330 -40L720 -40L1000 1500H80Z', '#e0fff2')}</g>` + G(face(), 'translate(540 480) scale(1.12)') + G(P('M0 1520Q260 1400 540 1480T1080 1430V1920H0Z', '#0c454a'), '', 'mid') + [[200, 520, 16], [250, 400, 10], [880, 640, 20], [850, 520, 11], [170, 900, 12]].map(b => `<circle cx="${b[0]}" cy="${b[1]}" r="${b[2]}" fill="none" stroke="#c9fff6" stroke-width="5" opacity=".6"/>`).join(''),
  'statue-toppling': () => bg('#120d1f', '#3b2347', '#0c0814') + glow(760, 420, 200, 200, '#e9e2ff', .8) + R(0, 1610, 1080, 310, '#1a1024') + R(90, 1420, 330, 200, '#5d566b', 8) + G(statue('scale(1.3)', bronze, dkbr, 'fists', 'big'), 'translate(270 1440) rotate(34) translate(0 -1300)') + G(chain([[0, 60, 62], [0, 60, 60]], '#0a0710') + chain([[0, 170, 78], [30, 380, 66], [-60, 560, 44], [-20, 760, 28]], '#0a0710') + chain([[30, 380, 60], [140, 560, 42], [170, 760, 28]], '#0a0710') + chain([[-40, 170, 40], [-150, 60, 30], [-160, -60, 24]], '#0a0710') + chain([[50, 170, 40], [180, 90, 28], [210, -40, 22]], '#0a0710') + line('M210 -40Q330 -60 300 90Q280 190 360 220', '#8a5a34', 12), 'translate(840 1010) scale(.85)'),
  'statue-defendant': () => bg('#2a0f0d', '#6b1a16', '#160706') + `<g opacity=".5" filter="url(#soft)">${P('M430 -40L650 -40L900 1640H180Z', '#ffcf8a')}</g>` + R(290, 1590, 500, 130, '#a89b86', 6) + statue('translate(540 330) scale(1.27)', bronze, dkbr, 'down', 'big') + G(line('M318 700Q540 790 762 700M306 800Q540 890 774 800M304 900Q540 980 776 900', '#e9d6a6', 26), '', 'small'),
  'statue-toppling-close': () => bg('#1a1330', '#5b3a72', '#0c0814') + glow(300, 420, 330, 330, '#efe8ff', .85) + G(statue('scale(1.75)', bronze, dkbr, 'fists', 'big'), 'translate(-60 1690) rotate(30) translate(0 -1750)') + G(chain([[0, 60, 66], [0, 60, 64]], '#d8a07a') + chain([[0, 170, 84], [30, 380, 72], [-60, 560, 48], [-20, 760, 30]], '#7c1f2a') + chain([[30, 380, 64], [140, 560, 46], [170, 760, 30]], '#7c1f2a') + chain([[-40, 170, 42], [-160, 60, 32], [-190, -60, 28]], '#d8a07a') + chain([[60, 170, 42], [150, 60, 30], [120, -70, 26]], '#d8a07a') + line('M120 -70Q240 -110 250 40Q260 200 330 300', '#e8c08a', 14), 'translate(770 1080) scale(.95)', 'mid'),
  'statue-empty-base': () => bg('#c9b27a', '#a5793c', '#3d2510') + glow(540, 480, 260, 260, '#fff3c4', .8) + P('M0 1240H1080V1920H0Z', '#7a4f28') + line('M60 1500L260 1420L420 1530L600 1700M260 1420L200 1290M1020 1460L860 1560L900 1760M860 1560L700 1650M80 1780L300 1700L420 1530', '#3d2510', 13) + G(R(270, 800, 540, 620, '#d8cdb8', 8) + R(220, 740, 640, 100, '#e6dcc8', 8) + R(220, 1380, 640, 100, '#e6dcc8', 8), '', 'mid') + G(el(440, 728, 78, 26, bronze) + el(640, 728, 78, 26, bronze) + chain([[455, 700, 38], [450, 610, 34]], bronze) + chain([[625, 700, 38], [632, 560, 36]], bronze), '', 'mid'),
  'statue-net': () => { let n = ''; for (let i = -14; i < 26; i++) n += line(`M${i * 75} 560L${i * 75 + 900} 1500M${i * 75} 560L${i * 75 - 900} 1500`, '#f0e4c0', 6); n = `<clipPath id="net"><path d="M0 760Q200 1010 430 1000Q540 980 650 1000Q880 1010 1080 760V1500H0Z"/></clipPath><g clip-path="url(#net)">${n}</g>` + line('M0 760Q200 1010 430 1000Q540 980 650 1000Q880 1010 1080 760', '#f7ecca', 16); return bg('#e58b4a', '#8a3d3a', '#0a2a3a') + glow(540, 420, 300, 200, '#ffe9b0', .9) + G(chain([[540, 1650, 170], [530, 1080, 112], [520, 900, 78]], bronze) + chain([[520, 800, 118], [500, 740, 100]], bronze) + chain([[425, 720, 38], [380, 560, 32], [365, 450, 27]], bronze) + chain([[490, 690, 40], [475, 490, 34], [470, 350, 28]], bronze) + chain([[560, 690, 40], [575, 500, 34], [585, 365, 28]], bronze) + chain([[620, 730, 38], [665, 590, 31], [690, 480, 25]], bronze) + chain([[425, 850, 46], [310, 790, 36], [250, 690, 29]], bronze), '', 'big') + n + G(P('M0 1370Q135 1310 270 1370T540 1370T810 1370T1080 1370V1920H0Z', '#0d4257'), '', 'mid'); },
  // Zopyrus
  'nose-bandaged': () => bg('#0a1a33', '#17457a', '#081326') + glow(540, 700, 380, 520, '#5fa8e0', .55) + G(bandaged('#5b3414', '#e8dcc2', '#b97a4c'), 'translate(540 440) scale(1.22)'),
  'nose-bandaged-gate': () => bg('#e9a24c', '#b85a26', '#2c1009') + glow(540, 520, 420, 300, '#fff0bb', .85) + G(bandaged('#5b3414', '#f1e7d0', '#a5683f'), 'translate(540 470) scale(1.24)'),
  'nose-seven-thousand': () => { let s = ''; for (let r = 0; r < 3; r++) for (let i = 0; i < 5 + r; i++) { const sc = 1 + r * .35, x = 540 + (i - (4 + r) / 2) * 190 * sc, y = 1250 + r * 190; s += G(el(0, 0, 56, 66, '#0d0f16') + P('M-110 90Q0 30 110 90V420H-110Z', '#0d0f16'), `translate(${x} ${y}) scale(${sc})`); } return bg('#f2b45c', '#c8662c', '#3a140b') + wall(500, 900, '#1d5a8c', '#0b2c4a') + P('M330 1400V760Q330 540 540 540Q750 540 750 760V1400Z', '#ffe3a0') + G(backRobe('#8c1f1a', '#d9c9a8'), 'translate(540 640) scale(.72)') + s; },
  'nose-seven-thousand-close': () => { let s = ''; for (let i = 0; i < 4; i++) s += G(el(0, 0, 80, 92, '#0d0f16') + P('M-160 130Q0 40 160 130V520H-160Z', '#0d0f16'), `translate(${105 + i * 290} ${1500 + (i % 2) * 40})`); return bg('#f2b45c', '#c8662c', '#3a140b') + wall(300, 1300, '#1d5a8c', '#0b2c4a') + P('M170 1650V700Q170 400 540 400Q910 400 910 700V1650Z', '#ffe3a0') + G(robe('#a3211a', '#120b08', '#b97548', 'beard') + G(P('M-68 82Q0 74 68 82L62 122Q0 114 -62 122Z', '#f3ead4') + P('M-70 70Q-78 -28 0 -30Q78 -28 70 70Q40 34 0 34Q-40 34 -70 70Z', '#f3ead4'), '', 'small') + line('M-42 62H-18M18 62H42', '#140c08', 10), 'translate(540 560) scale(1.2)') + s; },
  'nose-gate-ajar': () => bg('#0b1730', '#1b2f55', '#070d1b') + wall(330, 1300, '#1f6aa5', '#0d3357') + G([640, 980].map(y => lion(30, y, 1, 0) + lion(1050, y, 1, 1)).join(''), '', 'small') + P('M290 1630V800Q290 530 540 530Q790 530 790 800V1630Z', '#140b06') + P('M440 1630V600Q540 520 640 600V1630Z', '#ffcf78') + glow(540, 1200, 90, 420, '#fff2c8', .9) + G(P('M290 1630V800Q300 590 440 548V1630Z', '#6a3a1c') + P('M790 1630V800Q780 590 640 548V1630Z', '#6a3a1c'), '', 'mid') + G(backRobe('#0c0a10', '#0c0a10'), 'translate(540 1080) scale(.55)') + R(0, 1630, 1080, 290, '#0c1222'),
  'nose-mule': () => bg('#f4c069', '#d9853c', '#6b3216') + glow(760, 420, 150, 150, '#fff6cf', .95) + wall(980, 420, '#2a6c9c', '#123c5e', .3) + P('M0 1390H1080V1920H0Z', '#8a4a20') + G(mule('#3a2a22'), 'translate(130 640) scale(1.5)', 'big') + G(mule('#7a5a44'), 'translate(560 1180) scale(.72)', 'mid'),
  'nose-king': () => bg('#1b0b2b', '#54205c', '#12061d') + glow(540, 650, 380, 480, '#e08a3c', .6) + G(R(190, 330, 700, 1400, '#a8742a', 40), '', 'big') + G(P('M-300 900Q-320 420 -110 360H110Q320 420 300 900L340 1400H-340Z', '#2b3f86') + '', 'translate(540 380)', 'big') + G(L(0, 230, 80, 0, 390, 90, '#a8683d') + el(0, 170, 130, 165, '#a8683d'), 'translate(540 400)', 'mid') + G(P('M-128 190Q-120 520 0 560Q120 520 128 190Q60 260 0 250Q-60 260 -128 190Z', '#140d0a'), 'translate(540 400)', 'mid') + G(P('M-150 70V-130L-90 -60L-45 -150L0 -60L45 -150L90 -60L150 -130V70Z', gold), 'translate(540 400)', 'mid') + G(chain([[250, 560, 80], [300, 800, 68], [120, 420, 46]], '#2b3f86') + chain([[110, 400, 48], [50, 230, 58]], '#b57648') + chain([[60, 240, 26], [-90, 130, 22]], '#b57648') + chain([[60, 260, 26], [-100, 175, 22]], '#b57648') + chain([[50, 280, 26], [-90, 222, 21]], '#b57648'), 'translate(540 400)', 'mid'),
};
function mule(f) { return chain([[120, 170, 82], [380, 165, 92]], f) + chain([[400, 150, 70], [490, 20, 44]], f) + chain([[495, 5, 48], [590, 70, 30]], f) + chain([[480, -20, 17], [462, -120, 9]], f) + chain([[505, -20, 17], [505, -122, 9]], f) + chain([[90, 210, 48], [70, 340, 24], [80, 480, 18]], f) + chain([[150, 210, 40], [160, 350, 22], [150, 480, 18]], f) + chain([[370, 220, 44], [365, 350, 22], [370, 480, 18]], f) + chain([[430, 210, 40], [440, 350, 22], [435, 480, 18]], f) + line('M50 140Q10 220 30 320', f, 18); }
function face() {
  const f = bronze, d = '#7a4c1c', g = '#4f9b86';
  let curls = ''; for (let r = 0; r < 3; r++) for (let i = 0; i < 9 + r; i++) { const a = Math.PI * (1.08 + .84 * i / (8 + r)); curls += el(Math.cos(a) * (238 + r * 34), 190 + Math.sin(a) * (225 + r * 42), 44, 44, d); }
  return G(L(0, 600, 170, 0, 900, 190, f) + L(-330, 1010, 170, 330, 1010, 170, f), '', 'big') + G(P('M-245 200Q-245 -60 0 -66Q245 -60 245 200Q245 470 130 620Q60 690 0 690Q-60 690 -130 620Q-245 470 -245 200Z', f), '', 'big') + G(curls, '', 'mid') +
    G(el(-108, 258, 72, 38, '#5a3413') + el(108, 258, 72, 38, '#5a3413')) + G(el(-108, 266, 60, 28, '#8fd0bd') + el(108, 266, 60, 28, '#8fd0bd'), '', 'small') +
    G(P('M-205 222Q-120 160 -34 214L-30 420Q-62 452 0 462Q62 452 30 420L34 214Q120 160 205 222Q120 196 48 236L30 250H-30L-48 236Q-120 196 -205 222Z', '#dba04e'), '', 'small') + G(P('M-92 540Q-40 512 0 526Q40 512 92 540Q0 552 -92 540Z', '#a86a2a') + P('M-84 548Q0 562 84 548Q40 600 0 600Q-40 600 -84 548Z', '#b97834'), '', 'small') +
    `<g opacity=".55" filter="url(#soft2)">${el(170, 430, 46, 120, g, 15) + el(-190, 120, 50, 60, g) + el(-60, 860, 120, 60, g) + el(60, 640, 60, 30, g)}</g>` + line('M-150 330Q-160 420 -140 500M150 330Q156 380 150 440', g, 12, 'opacity=".5"');
}
module.exports = S;
if (require.main === module) (async () => {
  const names = process.argv.slice(2), b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  for (const n of names.length ? names : Object.keys(S)) {
    seed = 7;
    await p.setContent(`<body style="margin:0"><svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920">${defs}${S[n]()}<rect width="1080" height="1920" fill="url(#vig)"/><rect width="1080" height="1920" filter="url(#grain)" opacity=".22"/></svg>`);
    await p.screenshot({ path: path.join(OUT, n + '.jpg'), type: 'jpeg', quality: 86 });
  }
  await b.close();
})();
