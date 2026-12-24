// node fighters.js OUT.png   two original faceless fighters facing off, drawn as SVG
const { chromium } = require('playwright');
const INK = '#1a1216';
let n = 0;
const line = (d, w = 4, c = INK, x = '') => `<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" ${x}/>`;
// Cel-shaded shape: dark fill, then the lit color clipped and pushed towards the sun
const cel = (d, lit, dark, sx = 12, sy = -8, w = 5) => { const id = 'c' + n++; return `<clipPath id="${id}"><path d="${d}"/></clipPath><path d="${d}" fill="${dark}"/><g clip-path="url(#${id})"><path d="${d}" fill="${lit}" transform="translate(${sx} ${sy})"/></g>${line(d, w)}`; };
// Tapered limb through [x, y, radius] joints, one continuous outline
const limb = pts => { let d = ''; for (let i = 0; i < pts.length - 1; i++) { const [x1, y1, a] = pts[i], [x2, y2, b] = pts[i + 1], t = Math.atan2(y2 - y1, x2 - x1), s = Math.sin(t), c = Math.cos(t);
  d += `M${x1 + s * a},${y1 - c * a} L${x2 + s * b},${y2 - c * b} A${b},${b} 0 0 1 ${x2 - s * b},${y2 + c * b} L${x1 - s * a},${y1 + c * a} A${a},${a} 0 0 1 ${x1 + s * a},${y1 - c * a}Z `; } return d; };
const limbs = (pts, lit, dark, sx = 7, sy = -6) => { const d = limb(pts), id = 'l' + n++; return line(d, 10) + `<path d="${d}" fill="${dark}"/><clipPath id="${id}"><path d="${d}"/></clipPath><g clip-path="url(#${id})"><path d="${d}" fill="${lit}" transform="translate(${sx} ${sy})"/></g>`; };
const wraps = (x1, y1, x2, y2, w, k = 5) => [...Array(k)].map((_, i) => { const u = (i + .5) / k, x = x1 + (x2 - x1) * u, y = y1 + (y2 - y1) * u, t = Math.atan2(y2 - y1, x2 - x1) + 1.25; return line(`M${x - Math.cos(t) * w},${y - Math.sin(t) * w} L${x + Math.cos(t) * w},${y + Math.sin(t) * w}`, 3); }).join('');

const SK = ['#f0c6a2', '#cf9478'], SK2 = ['#b9795a', '#87503f'];

// Sable Renn: calm. Long plum hair in a high tail, bone half-cape, crimson sash, a single very long blade
function renn() {
  const cloth = ['#4a4f7c', '#30335a'], cape = ['#f2e8d8', '#c9b5ab'], hair = ['#6c3560', '#451f42'], red = ['#c8313d', '#8c1f35'];
  return cel('M34,-508 C-30,-560 -110,-520 -170,-450 C-210,-404 -250,-396 -300,-404 C-262,-370 -214,-360 -170,-384 C-196,-350 -214,-340 -240,-330 C-180,-322 -130,-360 -100,-410 C-70,-452 -20,-476 30,-474Z', ...hair) +
    limbs([[70, -396, 25], [128, -330, 21], [92, -268, 17]], '#3c4069', '#282b4c') +
    line('M-330,-150 L70,-272', 30) + line('M-330,-150 L70,-272', 20, '#8c1f35') + line('M-326,-157 L68,-278', 6, '#d8505a') + line('M-200,-190 L-190,-196 M-60,-232 L-50,-238', 22, '#e8c46a') +
    cel('M-6,-270 C-60,-220 -120,-150 -190,-52 L-116,-34 C-70,-90 -10,-130 30,-190Z', '#3c4069', '#282b4c') +
    cel('M-20,-272 C-40,-200 10,-120 44,-54 L160,-50 C176,-130 130,-230 66,-276Z', ...cloth) + line('M40,-240 C70,-180 90,-120 96,-60 M20,-220 C30,-170 56,-110 70,-60', 3) +
    limbs([[-150, -44, 16], [-160, -18, 13]], '#f2e8d8', '#c9b5ab') + cel('M-186,-20 L-138,-22 L-108,-4 C-108,2 -186,2 -188,0Z', '#5a3a34', '#3a2428', 4, -4) +
    limbs([[106, -46, 17], [112, -18, 14]], '#f2e8d8', '#c9b5ab') + cel('M88,-22 L134,-24 L172,-6 C174,2 88,2 86,0Z', '#5a3a34', '#3a2428', 4, -4) +
    cel('M-32,-262 C-50,-330 -40,-410 14,-440 L72,-436 C104,-400 98,-330 72,-262Z', ...cloth) + line('M52,-436 C66,-400 50,-350 26,-320', 4) + cel('M40,-440 L74,-436 C78,-410 70,-390 60,-376Z', ...SK, 4, -4, 3) +
    cel('M-38,-286 L78,-290 L80,-248 L-36,-244Z', ...red, 4, -8) + cel('M-30,-262 C-60,-220 -100,-200 -130,-206 C-104,-180 -60,-180 -20,-240Z', ...red, 4, -6, 4) +
    cel('M24,-476 L22,-430 L62,-428 L64,-466Z', ...SK, 6, 8, 4) +
    cel('M-14,-508 C-22,-566 24,-590 62,-580 C100,-570 108,-530 104,-496 C102,-466 88,-446 70,-440 C40,-440 -4,-466 -14,-508Z', ...SK, 14, -4) +
    cel('M-22,-486 C-40,-560 0,-608 56,-602 C96,-598 112,-572 110,-544 C90,-566 70,-566 54,-560 C62,-548 60,-530 54,-516 C44,-536 34,-544 22,-546 C24,-520 16,-496 6,-480 C4,-468 0,-460 -4,-456 C-14,-464 -20,-474 -22,-486Z', ...hair, 8, -6) + cel('M-26,-546 L-8,-560 L4,-530 L-14,-518Z', ...red, 3, -3, 4) +
    cel('M0,-446 C-60,-436 -96,-380 -112,-300 C-130,-250 -150,-226 -176,-206 C-120,-206 -70,-236 -46,-280 C-20,-320 30,-340 56,-420 C50,-440 30,-450 0,-446Z', ...cape, 14, -8) + line('M-10,-420 C-50,-370 -70,-310 -92,-260 M20,-412 C-10,-370 -30,-330 -50,-290', 3) +
    limbs([[18, -390, 26], [-6, -314, 21], [74, -282, 15]], ...cloth) + wraps(24, -302, 66, -286, 15, 4) +
    line('M78,-274 L172,-303', 20) + line('M78,-274 L172,-303', 12, '#f2e8d8') + [0, 1, 2, 3, 4].map(i => line(`M${92 + i * 17},${-284 - i * 5} l8,12`, 4)).join('') + line('M68,-290 L78,-256', 13) + line('M68,-290 L78,-256', 6, '#e8c46a') +
    cel('M80,-296 C100,-304 118,-296 118,-280 C116,-262 94,-254 82,-262 C74,-272 74,-288 80,-296Z', ...SK, 4, -4, 4) + line('M92,-296 L98,-260 M104,-298 L109,-264', 3);
}

// Korr Vash: feral. Huge copper mane, teal fur mantle, snapped shackles, stone-plated fists
function korr() {
  const pants = ['#8a6a48', '#5c4236'], fur = ['#2f8f88', '#1c5a62'], hair = ['#d9772f', '#9c4426'], stone = ['#9aa0ab', '#656a7c'];
  const fist = (x, y, r) => `<g transform="translate(${x} ${y}) rotate(${r})">` + cel('M-46,-34 L-10,-50 L36,-42 L52,-8 L44,34 L4,46 L-40,36Z', ...stone, 8, -9) + line('M36,-42 L18,-8 L44,34 M18,-8 L52,-8 M-10,-50 L-14,-12 L18,-8 M-14,-12 L-40,36', 4) + '</g>';
  const links = (x, y, a) => [0, 1, 2, 3].map(i => `<ellipse cx="${x + Math.cos(a) * i * 19}" cy="${y + Math.sin(a) * i * 19 + i * i * 2}" rx="13" ry="${i % 2 ? 4 : 8}" fill="none" stroke="${INK}" stroke-width="7" transform="rotate(${a * 57} ${x + Math.cos(a) * i * 19} ${y + Math.sin(a) * i * 19 + i * i * 2})"/>`).join('');
  return limbs([[10, -330, 40], [-92, -388, 32], [-128, -468, 27]], '#a0644a', '#73402f') + links(-160, -450, 2.6) + limbs([[-112, -436, 32], [-122, -458, 32]], '#59606e', '#3b4050') + fist(-134, -510, -70) +
    cel('M-90,-250 C-150,-220 -190,-160 -206,-84 L-140,-66 C-120,-120 -70,-150 -20,-180Z', '#74563e', '#4a342e') + limbs([[-172, -78, 23], [-206, -22, 16]], '#a0644a', '#73402f') + cel('M-236,-24 L-190,-30 L-160,-6 C-160,2 -240,2 -242,0Z', '#a0644a', '#73402f', 4, -4) +
    cel('M-96,-262 C-60,-310 30,-380 100,-366 C146,-350 150,-290 110,-250 C70,-214 -10,-190 -80,-196 C-106,-216 -108,-240 -96,-262Z', ...SK2, 8, -14) + line('M74,-250 C56,-262 44,-280 42,-300 M34,-230 C18,-240 8,-256 6,-272 M-4,-214 C-18,-224 -26,-236 -28,-250', 4) + line('M60,-318 L20,-284 M74,-300 L40,-268', 4, '#e6b196') +
    cel('M-100,-256 C-60,-250 -30,-220 -20,-190 C30,-200 90,-170 104,-120 C96,-90 70,-70 40,-58 L-26,-74 C-10,-100 -10,-120 -30,-130 C-80,-140 -120,-190 -100,-256Z', ...pants) + line('M-70,-220 C-30,-180 20,-160 60,-150 M10,-120 C24,-116 40,-120 50,-126', 3) + cel('M-104,-262 C-76,-262 -30,-226 -14,-186 L-38,-176 C-56,-212 -84,-234 -110,-236Z', '#e0c68c', '#a88a5e', 4, -5) +
    limbs([[14, -66, 25], [-6, -22, 17]], ...SK2) + cel('M-34,-26 L16,-28 L56,-6 C58,2 -36,2 -38,0Z', ...SK2, 4, -4) + line('M36,-8 L38,-2 M46,-7 L48,-2', 3) +
    cel('M96,-420 C40,-480 -30,-470 -76,-420 L-40,-424 C-90,-396 -110,-356 -112,-316 L-76,-350 C-86,-316 -80,-290 -66,-270 L-44,-312 C-30,-290 0,-290 24,-300 C60,-290 120,-300 150,-330Z', ...hair, 6, -14) + line('M40,-440 C0,-430 -30,-400 -44,-360 M50,-410 C20,-400 0,-370 -6,-340', 4, '#9c4426') +
    cel('M66,-360 C62,-420 104,-452 150,-440 C190,-428 200,-390 190,-350 C184,-322 166,-300 140,-298 C100,-300 70,-324 66,-360Z', ...SK2, 12, -6) +
    cel('M60,-340 C40,-410 70,-476 134,-478 L118,-462 C150,-478 186,-466 204,-440 L180,-442 C196,-432 202,-416 202,-402 C180,-424 160,-428 144,-420 C150,-406 146,-394 138,-384 C126,-402 114,-404 104,-400 C108,-376 100,-350 84,-326Z', ...hair, 5, -8) +
    cel('M-44,-352 C-20,-396 40,-412 92,-392 C122,-376 134,-346 130,-316 L116,-296 L108,-262 L90,-284 L74,-240 L56,-276 L34,-236 L20,-274 L-6,-246 L-12,-286 L-42,-272 L-36,-312 L-62,-318Z', ...fur, 8, -12) + line('M14,-346 l14,16 M50,-348 l8,20 M34,-312 l12,14 M74,-318 l8,14', 4) +
    limbs([[70, -306, 40], [172, -212, 32], [184, -104, 27]], ...SK2) + line('M120,-262 L150,-232 M108,-244 L132,-222', 4, '#e6b196') + limbs([[182, -122, 32], [184, -98, 32]], ...stone.map((_, i) => ['#737a8a', '#4b5062'][i])) + links(212, -104, .5) + fist(188, -44, 88);
}

const rand = i => { const v = Math.sin(i * 91.7) * 9173.13; return v - Math.floor(v); };
function salt() {
  const mesa = (x, w, h, a, b) => cel(`M${x},640 L${x + w * .1},${640 - h * .5} L${x + w * .18},${640 - h * .56} L${x + w * .22},${640 - h} L${x + w * .7},${640 - h * .97} L${x + w * .76},${640 - h * .5} L${x + w * .9},${640 - h * .42} L${x + w},640Z`, a, b, -w * .16, 0, 0);
  const cracks = [...Array(60)].map((_, i) => { const v = rand(i) ** 1.5, y = 668 + v * 400, x = rand(i + 99) * 1960 - 40, s = 40 + 190 * v, k = 6 + 26 * v; return line(`M${x},${y} l${s * .5},${k * (rand(i + 7) - .3)} l${s * .4},${-k * .6} m${-s * .4},${k * .6} l${s * .2},${k}`, 1.2 + 2.6 * v, '#a8848c'); }).join('');
  const stones = [...Array(18)].map((_, i) => { const v = rand(i + 300), y = 690 + v * 370, x = rand(i + 400) * 1920, s = 6 + 16 * v; return cel(`M${x - s},${y} l${s * .5},${-s * .9} l${s * .9},${s * .1} l${s * .6},${s * .8}Z`, '#c9a5a2', '#8d6a76', -3, -2, 2.5); }).join('');
  return `<rect width="1920" height="1080" fill="url(#sky)"/><circle cx="960" cy="400" r="120" fill="#fff6dc"/><circle cx="960" cy="400" r="420" fill="url(#sun)"/>` +
    [[120, 170, 420], [1300, 130, 520], [700, 230, 300]].map(([x, y, w]) => `<path d="M${x},${y} q${w * .3},-34 ${w * .5},-8 q${w * .3},-26 ${w * .5},8 q${-w * .5},16 ${-w},0Z" fill="#fff" opacity=".7"/>`).join('') +
    mesa(-160, 620, 250, '#d98a72', '#a85f63') + mesa(1420, 640, 300, '#d98a72', '#a85f63') + mesa(360, 300, 110, '#e8ac92', '#cb8a83') + mesa(1200, 320, 130, '#e8ac92', '#cb8a83') +
    `<rect x="-100" y="600" width="2120" height="60" fill="#fbe6d2" opacity=".75" filter="url(#soft)"/><rect y="636" width="1920" height="444" fill="url(#ground)"/>` + cracks + stones;
}
const defs = `<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3f9fb0"/><stop offset=".6" stop-color="#ffe2b8"/></linearGradient><linearGradient id="ground" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fbeadb"/><stop offset="1" stop-color="#dcb9b0"/></linearGradient><radialGradient id="sun"><stop offset="0" stop-color="#fff3cf" stop-opacity=".9"/><stop offset="1" stop-color="#fff3cf" stop-opacity="0"/></radialGradient><filter id="soft"><feGaussianBlur stdDeviation="16"/></filter></defs>`;
const shadow = (x, y, w) => `<ellipse cx="${x}" cy="${y}" rx="${w}" ry="20" fill="#7a5568" opacity=".6"/>`;
const scene = `<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">${defs}${salt()}${shadow(440, 924, 250)}${shadow(1480, 924, 270)}<g transform="translate(450 920) scale(1.02)">${renn()}</g><g transform="translate(1470 920) scale(-1.12 1.12)">${korr()}</g></svg>`;
(async () => {
  const b = await chromium.launch(), pg = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 2 });
  await pg.setContent(`<body style="margin:0">${scene}</body>`); await pg.screenshot({ path: process.argv[2] }); await b.close();
})();
