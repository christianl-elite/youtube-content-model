// Original characters and sets for the lantern duel, drawn as SVG. Every function takes time in seconds.
const INK = '#140d18';
const wob = (t, f, a, p = 0) => Math.sin(t * f * 6.283 + p) * a;
const g = (s, x, y, k = 1, r = 0, extra = '') => `<g transform="translate(${x} ${y}) rotate(${r}) scale(${k})" ${extra}>${s}</g>`;
const flip = (s, x, y, k) => `<g transform="translate(${x} ${y}) scale(${-k} ${k})">${s}</g>`;
const p = (d, fill, sw = 0, extra = '') => `<path d="${d}" fill="${fill}" ${sw ? `stroke="${INK}" stroke-width="${sw}" stroke-linejoin="round" stroke-linecap="round"` : ''} ${extra}/>`;
const line = (d, sw, c = INK, extra = '') => `<path d="${d}" fill="none" stroke="${c}" stroke-width="${sw}" stroke-linecap="round" stroke-linejoin="round" ${extra}/>`;
const rnd = n => { const v = Math.sin(n * 127.1) * 43758.5453; return v - Math.floor(v); };

const defs = t => `<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1b1838"/><stop offset=".55" stop-color="#7a3558"/><stop offset="1" stop-color="#f0925a"/></linearGradient>
<linearGradient id="sea" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4fc4bd"/><stop offset=".18" stop-color="#1c7f8c"/><stop offset=".6" stop-color="#0d4760"/><stop offset="1" stop-color="#0a2a45"/></linearGradient>
<linearGradient id="mud" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5b4a63"/><stop offset="1" stop-color="#1d1830"/></linearGradient>
<radialGradient id="glow"><stop offset="0" stop-color="#fff3c4"/><stop offset=".18" stop-color="#ffc24f" stop-opacity=".85"/><stop offset=".5" stop-color="#ff8a2a" stop-opacity=".28"/><stop offset="1" stop-color="#ff7a1a" stop-opacity="0"/></radialGradient>
<filter id="b6"><feGaussianBlur stdDeviation="6"/></filter><filter id="b20"><feGaussianBlur stdDeviation="20"/></filter>
<filter id="fast" x="-50%" width="200%"><feGaussianBlur stdDeviation="26 3"/></filter>
<filter id="caust" x="0" y="0" width="100%" height="100%"><feTurbulence type="turbulence" baseFrequency=".0035 .013" numOctaves="3" seed="4"/><feOffset dy="0"/><feColorMatrix values="0 0 0 0 .62  0 0 0 0 .95  0 0 0 0 .9  -7 0 0 0 1.15"/></filter>
</defs>`;

const lampGlow = (x, y, r, t) => `<circle cx="${x}" cy="${y}" r="${r * (1 + wob(t, 1.7, .03) + wob(t, 4.3, .02))}" fill="url(#glow)" style="mix-blend-mode:screen"/>`;

// Lantern on a boat-hook pole; origin is the hand
const pole = (t, lit = 1) => line('M0,330 L0,-250', 15) + line('M0,330 L0,-250', 8, '#6b4a35') + line('M0,-250 C0,-310 62,-310 62,-262', 13) + line('M0,-250 C0,-310 62,-310 62,-262', 6, '#8d95a5') +
  g(p('M-24,0 L24,0 L30,14 L-30,14Z', '#39414f', 4) + p('M-25,14 L25,14 L31,78 L-31,78Z', lit ? '#ffd66b' : '#26303e', 4) + (lit ? p('M0,24 C16,44 14,68 0,70 C-14,68 -16,44 0,24Z', '#fffbe6') : '') + line('M-9,14 L-11,78 M9,14 L11,78', 4) + p('M-35,78 L35,78 L28,92 L-28,92Z', '#39414f', 4), 62, -262, 1, wob(t, .5, 4));

// Ansa Quill, keeper: dark skin, cropped white hair swept left, rope braid, ochre oilskin
function ansaFace(t, { blink = 0, look = 0, mouth = 0 } = {}) {
  const S = '#9a5f44', D = '#5f3140', L = '#f0a05c';
  const face = 'M-206,-110 C-214,20 -200,112 -164,182 C-126,246 -52,306 0,312 C52,306 126,246 164,182 C200,112 214,20 206,-110 C200,-300 -200,-300 -206,-110Z';
  const eye = s => { const o = 1 - blink, h = 30 * o;
    return g(`<clipPath id="e${s}"><path d="M-60,4 C-40,${-h} 26,${-h - 6} 62,${-10 * o} C46,${20 * o + 4} -30,${26 * o + 4} -60,4Z"/></clipPath>` +
      `<g clip-path="url(#e${s})"><rect x="-70" y="-50" width="140" height="100" fill="#f3e9e2"/><rect x="-70" y="-50" width="140" height="${36 + 10}" fill="#b99aa5"/><ellipse cx="${2 + look * s}" cy="-6" rx="23" ry="28" fill="#1c6f78"/><ellipse cx="${2 + look * s}" cy="2" rx="17" ry="17" fill="#5fd6c6"/><circle cx="${2 + look * s}" cy="-6" r="10" fill="#08131c"/><circle cx="${10 + look * s}" cy="-14" r="6" fill="#fff"/></g>` +
      p(`M-64,6 C-42,${-h - 6} 26,${-h - 14} 72,${-14 * o} L62,${-6 * o} C28,${-h} -36,${-h + 6} -64,6Z`, INK) + line(`M-34,${22 * o + 5} C-10,${27 * o + 4} 20,${22 * o + 4} 42,${10 * o + 3}`, 3) + line(`M-40,${-h - 14} C-16,${-h - 25} 18,${-h - 28} 48,${-h - 18}`, 3, D), 96 * s, 14, 1, 0, '') ; };
  const mirror = e => `<g transform="scale(-1 1)">${e}</g>`;
  const sway = wob(t, .35, 5);
  const back = p(`M-222,-60 C-260,-300 -110,-412 40,-402 C210,-392 262,-240 228,-40 L206,60 L-206,50Z`, '#8f93b8', 6);
  const tuft = (a, b, c, d, e, f, fill = '#eef0f7') => p(`M${a},${b} Q${c + sway},${d} ${e + sway * 1.6},${f} Q${(c + 40)},${d - 50} ${a + 100},${b - 26}Z`, fill, 5);
  const hair = p('M-224,-40 C-262,-260 -140,-412 30,-406 C206,-400 262,-236 226,-60 C214,-110 206,-150 186,-186 C120,-240 40,-262 -20,-250 C-110,-236 -190,-150 -224,-40Z', '#eef0f7', 6) +
    tuft(60, -262, -30, -190, -84, -72) + tuft(-20, -262, -120, -190, -168, -44) + tuft(-90, -240, -200, -160, -238, 26) + tuft(110, -250, 70, -190, 28, -118) +
    p('M150,-250 Q214,-150 208,-20 Q240,-130 224,-214Z', '#c3c6dd', 5) + line('M-140,-300 C-60,-366 40,-376 120,-340 M-60,-330 C0,-352 60,-350 110,-318', 4, '#a9adc9') + p('M40,-386 C130,-380 196,-316 214,-236 C176,-306 120,-344 40,-386Z', '#c3c6dd');
  const neck = p('M-96,220 L-110,420 L110,420 L96,220Z', D, 6) + p('M60,268 C76,256 88,240 95,226 L107,417 L70,417 C78,360 74,310 60,268Z', '#9a5f44');
  const coat = p('M-560,640 C-520,440 -330,390 -196,330 L-120,300 C-90,390 90,390 120,300 L196,330 C330,390 520,440 560,640Z', '#c4832a', 7) + p('M-560,640 C-520,440 -330,390 -196,330 L-150,312 C-190,420 -170,540 -120,640Z', '#7a4330') +
    p('M-196,334 L-142,236 C-150,330 -80,402 0,430 L-34,520 C-120,480 -190,420 -196,334Z', '#8f5128', 6) + p('M196,334 L142,236 C150,330 80,402 0,430 L34,520 C120,480 190,420 196,334Z', '#e0a13c', 6) + line('M0,430 L0,640', 5) + [500, 580].map(y => `<circle cx="34" cy="${y}" r="13" fill="#d9dbe6" stroke="${INK}" stroke-width="4"/>`).join('');
  const braid = [0, 1, 2, 3, 4].map(i => p(`M-34,0 C-40,34 -6,56 8,60 C34,44 38,20 26,-6Z`, i % 2 ? '#c3c6dd' : '#eef0f7', 5, `transform="translate(${-214 - i * 5 + sway * i * .3} ${96 + i * 50})"`)).join('');
  return coat + back + neck + p(face, S, 6) + `<clipPath id="af"><path d="${face}"/></clipPath><g clip-path="url(#af)">` +
    p('M-230,-320 L-60,-320 C-96,-150 -150,-60 -128,40 C-120,110 -92,130 -104,190 C-90,250 -40,290 0,330 L-240,330Z', D) + p('M-220,-240 L220,-240 L220,-120 C120,-176 20,-150 -30,-96 C-90,-150 -180,-120 -220,-60Z', D) +
    p('M220,-90 L190,-90 C196,40 176,130 146,180 C110,240 50,280 0,300 L0,330 L240,330Z', L, 0, 'opacity=".85"') + '</g>' +
    p('M-14,92 L-32,128 L4,134Z', D) + line('M6,30 C12,70 22,104 24,120 C20,132 8,136 -4,134', 4) +
    line(`M-52,206 C-20,${200 + mouth * -4} 20,${200 - mouth * 4} 52,198`, 6) + (mouth > .1 ? p(`M-44,206 C-16,200 16,200 44,199 C30,${206 + 36 * mouth} -26,${208 + 36 * mouth} -44,206Z`, '#4b1826', 4) : '') + line('M-20,232 C-4,238 14,238 28,230', 4, D) +
    eye(1) + mirror(eye(1).replace(/e1/g, 'e2')) +
    p('M36,-52 C78,-76 128,-76 170,-52 L166,-42 C126,-60 82,-58 42,-38Z', '#dfe2ee', 3) + p('M-36,-52 C-78,-76 -128,-76 -170,-52 L-166,-42 C-126,-60 -82,-58 -42,-38Z', '#a4a6c4', 3) +
    hair + braid;
}

// Dray Holloway, salvage diver: heavy jaw, shaved head, braided rust beard, copper diving collar, one clouded eye
function drayFace(t, { rage = 0 } = {}) {
  const S = '#c98f78', D = '#7d4257', B = '#8c3b26';
  const head = 'M-220,-120 C-240,40 -236,150 -190,230 C-140,320 -60,350 0,352 C60,350 140,320 190,230 C236,150 240,40 220,-120 C206,-330 -206,-330 -220,-120Z';
  const open = 18 + rage * 46;
  const eye = (s, iris, pup) => g(`<clipPath id="d${s}"><path d="M-56,-6 C-30,${-20 - rage * 14} 30,${-16 - rage * 12} 54,8 C30,24 -26,26 -56,-6Z"/></clipPath><g clip-path="url(#d${s})"><rect x="-70" y="-50" width="140" height="100" fill="#efe6dd"/><rect x="-70" y="-50" width="140" height="42" fill="#b88f97"/><circle cx="0" cy="0" r="${17 - rage * 4}" fill="${iris}" stroke="${INK}" stroke-width="3"/><circle cx="0" cy="0" r="${pup}" fill="${INK}"/></g>` + p(`M-62,-8 C-32,${-28 - rage * 14} 32,${-24 - rage * 12} 62,12 L52,8 C30,${-14 - rage * 12} -28,${-18 - rage * 14} -62,-8Z`, INK) + line('M-36,24 C-14,34 16,34 36,24', 4, D), 0, 0);
  const strands = [-150, -100, -52, 0, 52, 100, 150].map((x, i) => p(`M${x - 34},${250} C${x - 40},${340} ${x - 12 + wob(t, .4, 6, i)},${420 - Math.abs(x) * .5} ${x * .8 + wob(t, .4, 9, i)},${486 - Math.abs(x) * .7} C${x + 16},${400 - Math.abs(x) * .4} ${x + 40},${340} ${x + 34},${250}Z`, i % 2 ? '#a34a2c' : B, 5)).join('');
  const suit = p('M-700,700 C-640,440 -420,390 -300,360 L300,360 C420,390 640,440 700,700Z', '#3c4458', 7) + p('M-700,700 C-640,440 -420,390 -300,360 L-120,360 C-260,460 -300,580 -300,700Z', '#232842');
  const collar = p('M-330,330 C-330,450 330,450 330,330 L372,430 C372,580 -372,580 -372,430Z', '#b8683a', 7) + p('M-330,330 C-330,450 -120,436 -60,424 L-60,548 C-240,540 -372,510 -372,430Z', '#6b3440') + p('M250,404 C300,384 326,360 330,330 L372,430 C370,470 330,506 270,524Z', '#f0b070') + [-280, -170, -50, 70, 190, 290].map(x => `<circle cx="${x}" cy="${500 - Math.abs(x) * .16}" r="15" fill="#e8b27a" stroke="${INK}" stroke-width="4"/>`).join('');
  return suit + p('M-150,240 L-190,440 L190,440 L150,240Z', D, 6) + collar +
    p('M-218,-30 C-262,-60 -276,20 -250,70 C-240,96 -222,96 -214,80Z M218,-30 C262,-60 276,20 250,70 C240,96 222,96 214,80Z', S, 6) + p(head, S, 7) + `<clipPath id="df"><path d="${head}"/></clipPath><g clip-path="url(#df)">` +
    p('M-250,-340 L-40,-340 C-130,-200 -170,-90 -150,20 C-160,120 -120,180 -130,360 L-250,360Z', D) + p('M-210,-44 C-120,-90 -60,-30 0,0 C60,-30 120,-90 210,-44 L190,30 C120,10 60,30 34,60 L-34,60 C-60,30 -130,10 -190,30Z', D, 0, 'opacity=".75"') + p('M226,-200 L204,-160 C214,0 214,120 180,220 L240,220Z', '#f3b98a') +
    `</g>` + strands + p('M-206,120 C-150,130 -110,190 -60,178 C-30,166 30,166 60,178 C110,190 150,130 206,120 C212,230 150,340 0,360 C-150,340 -212,230 -206,120Z', B, 6) + p('M206,120 C212,230 150,340 20,359 C120,300 150,230 140,166 C166,146 186,124 206,120Z', '#bf5f35') +
    p(`M-92,214 C-40,${200} 40,${200} 92,210 C70,${226 + open} -66,${230 + open} -92,214Z`, '#3a1020', 5) + p(`M-78,214 C-36,204 36,204 78,211 L70,${226 + rage * 6} C34,${222 + rage * 6} -34,${222 + rage * 6} -70,${229 + rage * 6}Z`, '#f2ead8', 3) + line('M-46,210 L-44,226 M-16,207 L-16,223 M16,207 L16,223 M46,209 L44,225', 3) +
    line('M-40,20 C-34,60 -52,98 -58,118 C-40,142 40,142 58,118 C52,98 34,60 40,20', 5) + p('M-58,118 C-40,142 40,142 58,118 C30,128 -30,128 -58,118Z', D) +
    g(eye(1, '#e0a83a', 6), 104, 10) + `<g transform="translate(-104 10) scale(-1 1)">${eye(2, '#c9cfd8', 0)}</g>` +
    p('M28,-6 C80,-52 150,-72 196,-46 L190,-22 C142,-40 88,-20 36,16Z', B, 5) + p('M-28,-6 C-80,-52 -150,-72 -196,-46 L-190,-22 C-142,-40 -88,-20 -36,16Z', '#5f2533', 5) +
    line('M-150,-92 L-112,-22 M-96,48 L-74,92', 8, '#e8b8a4') + line('M-70,-160 C-30,-172 30,-172 74,-158 M-56,-116 C-20,-126 24,-126 60,-114 M-10,-40 L-14,-70 M12,-40 L16,-70', 5, D);
}

// Full figures. Origin is between the feet, about 620 tall.
function ansaFull(t, { lit = 1, wind = 1 } = {}) {
  const w = a => wob(t, .6, 16, a) * wind;
  return p('M-34,-60 L-40,0 L4,0 L-4,-70Z M20,-70 L22,0 L64,0 L48,-60Z', '#2b2436', 5) +
    p(`M-62,-440 C-90,-300 -120,-160 ${-160 + w(0)},-36 C-110,-20 -70,-44 -30,-24 C10,-42 50,-20 ${116 + w(1)},-40 C96,-180 84,-300 64,-440 C30,-470 -30,-470 -62,-440Z`, '#c4832a', 6) +
    p(`M-62,-440 C-90,-300 -120,-160 ${-160 + w(0)},-36 C-120,-20 -90,-40 -52,-32 C-40,-200 -44,-330 -10,-450Z`, '#74402f') + line('M12,-444 C16,-300 8,-160 10,-34 M-40,-270 C0,-256 50,-258 76,-270', 5) + p('M-84,-286 L84,-286 L88,-262 L-90,-262Z', '#3a2a38', 4) +
    p('M-58,-440 C-96,-420 -104,-330 -88,-250 L-52,-256 C-50,-330 -40,-390 -34,-430Z', '#8f5128', 5) +
    g(pole(t, lit), 128, -318, 1.02) + p('M50,-440 C92,-428 116,-380 142,-326 L118,-300 C84,-340 60,-380 44,-410Z', '#e0a13c', 5) + `<circle cx="130" cy="-314" r="19" fill="#9a5f44" stroke="${INK}" stroke-width="5"/>` +
    p('M-26,-480 L-28,-446 L28,-446 L24,-480Z', '#5f3140', 4) + p('M-50,-446 C-46,-476 -30,-484 -20,-470 C0,-452 20,-456 30,-474 C48,-476 54,-460 56,-442 C20,-424 -20,-424 -50,-446Z', '#e0a13c', 5) +
    p('M-40,-530 C-42,-486 -16,-466 2,-464 C24,-466 42,-490 40,-532Z', '#9a5f44', 5) + p('M-40,-530 C-42,-486 -16,-466 0,-464 C-12,-490 -14,-510 -8,-534Z', '#5f3140') + line('M8,-512 L28,-514 M-24,-512 L-6,-511', 4) +
    p(`M-46,-510 C-56,-574 -10,-598 16,-590 C50,-582 54,-540 44,-512 C40,-530 34,-540 22,-548 C4,-540 -14,-536 ${-58 + w(2) * .4},-506 C-50,-520 -40,-534 -34,-546Z`, '#eef0f7', 5) + p(`M-46,-516 C-60,-480 ${-70 + w(2) * .5},-440 ${-62 + w(2) * .7},-396 L-48,-398 C-50,-440 -38,-480 -34,-510Z`, '#c3c6dd', 4);
}
const anchor = line('M0,0 L0,190', 34) + line('M-60,34 L60,34', 28) + line('M-120,110 C-104,214 104,214 120,110', 38) + line('M0,0 L0,190', 22, '#59637a') + line('M-60,34 L60,34', 16, '#59637a') + line('M-120,110 C-104,214 104,214 120,110', 25, '#59637a') + p('M-150,128 L-116,70 L-92,134Z M150,128 L116,70 L92,134Z', '#59637a', 6) + line('M8,20 L8,180 M20,192 C70,186 104,160 112,120', 6, '#f3a35e') + `<circle cx="0" cy="-20" r="22" fill="none" stroke="${INK}" stroke-width="18"/><circle cx="0" cy="-20" r="22" fill="none" stroke="#59637a" stroke-width="8"/>`;
// arm: swing angle of the anchor arm, 0 pointing right
function drayFull(t, { arm = -40, lean = 8 } = {}) {
  const chain = Array.from({ length: 6 }, (_, i) => `<ellipse cx="${196 + i * 26}" cy="0" rx="17" ry="${i % 2 ? 5 : 11}" fill="none" stroke="${INK}" stroke-width="11"/><ellipse cx="${196 + i * 26}" cy="0" rx="17" ry="${i % 2 ? 5 : 11}" fill="none" stroke="#7a8296" stroke-width="5"/>`).join('');
  const armG = g(p('M0,-46 C70,-58 140,-40 190,-26 L190,26 C140,40 60,56 0,46Z', '#4b556e', 6) + p('M0,46 C60,56 140,40 190,26 L190,6 C130,14 60,20 0,10Z', '#262b46') + p('M170,-32 L214,-28 L214,28 L170,32Z', '#b8683a', 5) + chain + g(anchor, 372, 0, 1, -90), 74, -452, 1, arm);
  return p('M-70,-250 C-130,-160 -170,-90 -210,-20 L-240,0 L-130,0 C-90,-80 -40,-150 10,-220Z', '#2a2f4a', 6) + p('M10,-250 C90,-200 130,-140 120,-20 L170,0 L50,0 C44,-90 10,-150 -40,-200Z', '#3c4458', 6) +
    g(p('M-120,-250 C-150,-90 -190,20 -150,110 L-104,112 C-90,30 -40,-90 -20,-190Z', '#2f3651', 6), 0, -260, 1, 34) +
    p('M-104,-220 C-150,-330 -160,-440 -100,-486 C-30,-520 70,-516 112,-476 C150,-420 110,-310 84,-220 C20,-190 -50,-190 -104,-220Z', '#3c4458', 6) + p('M-104,-220 C-150,-330 -160,-440 -100,-486 C-80,-498 -60,-502 -40,-506 C-80,-400 -60,-290 -20,-198 C-50,-198 -80,-206 -104,-220Z', '#232842') + p('M-110,-262 L98,-262 L90,-226 L-106,-226Z', '#6b3f30', 5) +
    g(p('M-52,-70 C-58,-10 -30,30 6,32 C44,28 60,-10 54,-70 C44,-124 -42,-124 -52,-70Z', '#c98f78', 5) + p('M-52,-70 C-58,-10 -30,30 0,32 C-20,-10 -26,-60 -8,-110 C-34,-108 -48,-92 -52,-70Z', '#7d4257') + p('M-48,-30 C-20,-22 30,-22 56,-34 C58,10 44,60 10,84 C-26,60 -46,10 -48,-30Z', '#8c3b26', 5) + p('M-6,-16 C12,-22 30,-20 40,-18 C34,2 6,4 -6,-16Z', '#f2ead8', 3) + line('M0,-52 L20,-44 M50,-52 L32,-44', 6) + `<circle cx="16" cy="-38" r="4" fill="#e0a83a"/><circle cx="38" cy="-38" r="4" fill="#e0a83a"/>`, 10, -528) +
    p('M-92,-486 C-60,-440 80,-440 108,-480 L118,-446 C80,-402 -70,-402 -104,-450Z', '#b8683a', 5) + armG;
}

// Drained seabed at dusk: the sea stands as a wall behind, held back by the lamp
function seabed(t, { horizon = 640, wall = 60, ships = 1, whale = 1, blur = 0 } = {}) {
  const top = Array.from({ length: 25 }, (_, i) => `${i * 90 - 60},${wall + wob(t, .25, 13, i * .9) + wob(t, .6, 5, i * 2.1)}`);
  const foam = `M${top.join(' L')}`;
  const ship = (x, y, k, r) => g(p('M-260,0 L-200,-96 L190,-120 L300,-170 L250,0 C100,26 -140,26 -260,0Z', '#171a33') + p('M-90,-104 L-90,-190 L30,-196 L30,-112Z', '#171a33') + line('M-140,-100 L-150,-330 M60,-116 L70,-380 M-150,-300 L70,-350 M70,-370 L230,-150', 7, '#171a33') + line('M-196,-94 L188,-118 L296,-168', 5, '#e98a5c'), x, y, k, r);
  const wh = g(p('M-330,0 C-240,-96 60,-120 250,-30 C310,-10 350,-60 410,-84 C400,-30 392,0 420,50 C350,40 310,20 250,24 C100,90 -220,90 -330,0Z M-90,56 C-70,120 -20,160 30,168 C20,120 0,80 -10,60Z', '#07304a'), 1330 - t * 22, 330 + wob(t, .12, 14), 1.05, -5, 'opacity=".62"');
  return `<g ${blur ? 'filter="url(#b6)" transform="translate(-60 -34) scale(1.0625)"' : ''}><rect width="1920" height="1080" fill="url(#sky)"/>` + p(`${foam} L2100,${horizon + 30} L-60,${horizon + 30}Z`, 'url(#sea)') +
    `<clipPath id="wl"><path d="${foam} L2100,${horizon + 30} L-60,${horizon + 30}Z"/></clipPath><g clip-path="url(#wl)">${whale ? wh : ''}<g transform="translate(${-200 + wob(t, .1, 40)} ${(t * 26) % 60 - 80})"><rect width="2400" height="1100" filter="url(#caust)" opacity=".34"/></g></g>` + line(foam, 20, '#d8fff4') + line(foam, 7, '#ffd9b0', 'transform="translate(0 -9)"') +
    `<rect y="${horizon - 34}" width="1920" height="70" fill="#d9f2ea" opacity=".5" filter="url(#b20)"/>` + (ships ? ship(330, horizon + 26, .62, -7) + ship(1610, horizon + 14, .42, 6) : '') + p(`M0,${horizon} C500,${horizon - 12} 1300,${horizon + 14} 1920,${horizon - 4} L1920,1080 L0,1080Z`, 'url(#mud)') +
    [...Array(16)].map((_, i) => { const y = horizon + 26 + rnd(i) ** 1.6 * (1050 - horizon), k = (y - horizon) / 440; return `<ellipse cx="${rnd(i + 50) * 1920}" cy="${y}" rx="${60 + 230 * k}" ry="${3 + 20 * k}" fill="${i % 3 ? '#e98a5c' : '#3f9fa3'}" opacity="${.18 + .22 * rnd(i + 9)}"/>`; }).join('') + '</g>';
}
const sparks = (x, y, u, n = 26, k = 1) => [...Array(n)].map((_, i) => { const a = rnd(i) * 6.283, v = (120 + 520 * rnd(i + 30)) * k, r0 = v * Math.sqrt(u), r1 = r0 + 60 * k * (1 - u); return line(`M${x + Math.cos(a) * r0},${y + Math.sin(a) * r0 + 200 * u * u} L${x + Math.cos(a) * r1},${y + Math.sin(a) * r1 + 200 * u * u}`, 8 * (1 - u) * k, i % 3 ? '#ffd27a' : '#fff'); }).join('');
const sub = (s) => `<text x="960" y="1000" text-anchor="middle" font-family="DejaVu Sans" font-weight="bold" font-size="46" fill="#fff" stroke="#000" stroke-width="9" paint-order="stroke">${s}</text>`;
const wrap = (t, s) => `<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">${defs(t)}${s}</svg>`;

const ease = u => u * u * (3 - 2 * u);
// Look-test shots: [length in seconds, draw(local time)]
const SHOTS = [
  [2.2, t => { const k = 1.5 + t * .03; return seabed(t, { blur: 1, wall: -40, horizon: 760 }) + lampGlow(1560, 420, 900, t) + g(ansaFace(t, { blink: Math.max(0, 1 - Math.abs(t - 1) / .1) }), 880 - t * 8, 560, k) + lampGlow(1720, 520, 420, t); }],
  [2.4, t => g(seabed(t) + g(ansaFull(t), 1180, 850, .36) + lampGlow(1250, 715, 330, t) + g(drayFull(t, { arm: 62 + wob(t, .4, 2) }), 560, 960, .5), 0, 0, 1 + t * .012)],
  [2.2, t => seabed(t + 3, { blur: 1, wall: -40, horizon: 800, whale: 0 }) + lampGlow(1700, 500, 900, t) + g(drayFace(t, { rage: ease(Math.min(1, t / 1.4)) }), 930 + t * 8, 470, 1.36 + t * .04) + sub('Put the lamp out.')],
  [2.6, t => { const hit = .75, u = Math.min(1, t / hit), after = Math.max(0, t - hit), sh = after ? Math.exp(-after * 6) * 26 : 0, x = 240 + 385 * ease(u), arm = -150 + 160 * u ** 3 - (after ? Math.min(14, after * 60) : 0);
    return g(seabed(t + 6, { wall: 20, horizon: 700 }) + g(drayFull(t, { arm }), x, 1000, 1.12, u * 9, u > .55 && u < 1 ? 'filter="url(#fast)"' : '') + flip(ansaFull(t, { wind: 1 + after }), 1520, 1000, 1.12) + lampGlow(1306, 400, 620 + sh * 14, t) + (after ? sparks(1372, 640, Math.min(1, after / .8)) + (after < .07 ? '<rect width="1920" height="1080" fill="#fff" opacity=".8"/>' : '') : ''), wob(t, 17, sh), wob(t, 13, sh)); }],
];
const TOTAL = SHOTS.reduce((a, s) => a + s[0], 0);
function frame(t) { for (const [d, f] of SHOTS) { if (t < d) return wrap(t, f(t)); t -= d; } return frame(TOTAL - .01); }
if (typeof module !== 'undefined') module.exports = { TOTAL, frame, wrap, g, flip, p, line, anchor, pole, lampGlow, ansaFace, drayFace, ansaFull, drayFull, seabed, sparks };
