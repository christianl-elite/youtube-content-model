"""Music and sound effects under the narration: python mix.py mix.wav. Instruments and most sounds come from the Ea-nasir short."""
from sound import *  # that folder's tools, with this folder's cuts and timing

HERE = pathlib.Path(__file__).parent


def crack():  # the lash, then the bronze it hits
    t = t_(.7); return flt(noise(.7), 2500, "high") * np.exp(-t / .012) * .8 + bell(310, .7) * .8
def bell(f, d): t = t_(d); return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * (1 + r) / d) for r, a in ((1, 1), (1.51, .6), (2.32, .45), (3.9, .25), (5.3, .15))) * .3
def swish(d=.3): t = t_(d); return flt(flt(noise(d), 3000), 700, "high") * (t / d) ** 2 * np.minimum((d - t) / .03, 1) * .9
def creak(d, f=62): t = t_(d); ph = 2 * np.pi * np.cumsum(f * (1 + .35 * np.sin(2 * np.pi * 1.7 * t) + .2 * t / d)) / SR; return flt(flt(np.sign(np.sin(ph)) * (np.abs(np.sin(ph)) > .93), 1500), 180, "high") * swell(d) * .8
def crowd(d): t = t_(d); return sum(flt(flt(noise(d), f * 1.5), f, "high") * (1 + .6 * np.sin(2 * np.pi * r * t + r * 7)) for f, r in ((260, 3.1), (480, 4.3), (800, 5.7))) * swell(d) ** .5 * .4
def crackle(d): o = np.zeros(int(d * SR)); [put(o, flt(noise(.03), 1800, "high") * np.exp(-t_(.03) / .004), t, rng.uniform(.1, .7)) for t in np.sort(rng.uniform(0, max(d - .05, .01), int(d * 14)))]; return o + flt(noise(d), 260) * swell(d) ** .4 * .5
def splash(d=1.3): t = t_(d); return flt(flt(noise(d), 4200), 250, "high") * np.minimum(t / .02, 1) * np.exp(-t / (d * .28)) + flt(noise(d), 300) * np.exp(-t / .2)
def bubbles(d): o = np.zeros(int(d * SR)); [put(o, np.sin(2 * np.pi * (f := rng.uniform(260, 800)) * (1 + 4 * t_(.09)) * t_(.09)) * np.sin(np.pi * t_(.09) / .09), t, rng.uniform(.08, .3)) for t in rng.uniform(0, d - .1, int(d * 13))]; return o
def under(d): return flt(noise(d), 190) * swell(d) ** .4 * 1.3


if __name__ == "__main__":
    P = {s: (a / 30, b / 30) for s, a, b in cuts()}; D = END / 30; v, sr = sf.read(HERE / "voice.wav"); v = resample_poly(v, SR, sr); v = np.pad(v, (0, max(0, int(D * SR) - len(v))))[:int(D * SR)]; fx = np.zeros_like(v)
    on = lambda s: P[s][0]; ln = lambda a, b=None: P[b or a][1] - P[a][0]; add = lambda x, s, t=0, k=1: put(fx, x, on(s) + t, k)
    hit = lambda x, s, t, k=1: add(x, s, t * pace[s], k)  # sounds tied to something seen follow the stretched picture
    add(boom(), "01a", 0, .5); add(under(ln("01a")), "01a"); add(bubbles(ln("01a")), "01a", 0, .5); add(boom(), "01b", 0, .5)
    add(crowd(ln("02a", "02b") + .3), "02a", 0, .7); [hit(drum(), "02b", t, 1) for t in (.42, 1.0)]; [hit(swish(.16), "02b", t, .6) for t in (.27, .85)]; add(ring(1500), "02c", .05, .3); add(crowd(ln("03")), "03", 0, .2)
    add(rise(ln("04a")), "04a", 0, .4); add(sand(ln("04b")), "04b", 0, .8); add(steps(ln("05a"), .54 * pace["05a"]), "05a", 0, .5); hit(swish(), "05b", .27); hit(crack(), "05b", .60)
    add(creak(ln("06a") * .62), "06a", .1, .9); add(rise(ln("06a")), "06a", 0, .8); add(swish(.5), "06a", ln("06a") - .5, .9); add(boom(), "06b", 0, 1.1); add(bell(96, 2.4), "06b", 0, 1.3); hit(clank(.8), "06b", .16, .5)
    add(crowd(ln("07a")), "07a", 0, .35); add(boom(), "07b", 0, .55); [add(clank(3.1), "08a", t, .35) for t in np.arange(.2, ln("08a") - .2, .42)]; [add(drum(), "08b", t, .5) for t in (.1, .55, 1.0)]
    add(creak(ln("08c") * .9, 80), "08c", .2, .8); add(scrape(ln("08c") * .6), "08c", ln("08c") * .38, .7); add(water(ln("09a")), "09a", 0, .9); add(creak(ln("09a"), 45), "09a", 0, .3); add(splash(), "09b", 0, 1); add(under(ln("09b")), "09b"); add(bubbles(ln("09b")), "09b", .2, .8)
    add(wind(ln("10", "11a") + .3), "10", 0, .9); add(crackle(ln("11b", "11c")), "11b", 0, .6); add(water(ln("12a")), "12a", 0, .8); add(steps(ln("12b"), .54 * pace["12b"]), "12b", 0, .45); add(wind(ln("13")), "13", 0, 1); add(steps(ln("14a"), .54 * pace["14a"]), "14a", 0, .45); add(crackle(ln("14b", "15a")), "14b", 0, .6)
    add(rise(ln("15a")), "15a", 0, .9); add(boom(), "15b", 0, .8); add(under(ln("15b")), "15b", 0, 1.2); add(bubbles(ln("15b")), "15b", 0, .5); add(water(ln("16")), "16", 0, .8); add(wind(ln("16")), "16", 0, .5)
    add(creak(ln("17a"), 55), "17a", 0, .7); add(water(ln("17a", "17b")), "17a", 0, .8); add(splash(), "17b", 0, .7); add(bell(196, 2), "17b", .15, .6); add(creak(ln("18a") * .85, 70), "18a", 0, .7); add(boom(), "18a", ln("18a") * .86, .6); add(crackle(ln("18b")), "18b", 0, .9)
    [add(scrape(.22), "19a", t, .5) for t in np.arange(.1, ln("19a") - .2, .31)]; add(wind(ln("19b", "19c")), "19b", 0, .5); add(boom(), "19c", 0, .3); add(wind(ln("20a", "20c")), "20a", 0, .5)
    for i in range(4): add(ring(3100 + 170 * i, .7), "21a", .45 + i * (ln("21a") - .5) / 4, .5)
    hit(ring(2900, 1.8), "21b", 1.55, .9); add(boom(), "21b", ln("21b"), .7); add(ring(990, 2.0), "21b", ln("21b") + .45, .25)
    at = {"his": on("02a"), "bad": on("04a"), "dig": on("06b"), "alone": on("07a"), "silver": on("15a"), "maybe": on("16"), "last": on("21b")}
    loud = np.sqrt(np.convolve(v ** 2, np.ones(4800) / 4800, "same")); duck = np.convolve(1 - .5 * np.clip(loud / .05, 0, 1), np.ones(4800) / 4800, "same")
    mu = room(score(D, at), 2.4, .5)[:len(v)]; mu *= .25 / np.abs(mu).max() * duck; q = int(P["21b"][1] * SR); mu[q:] *= np.exp(-t_(D + 1)[:len(mu) - q] / .25)
    fx = room(fx, 1.8, .22) * (.55 + .45 * duck); x = np.tanh((room(v, .5, .05) * 2.1 + fx * .46 + mu) * 1.05); x[-int(.25 * SR):] *= np.linspace(1, 0, int(.25 * SR)); x *= .74 / np.abs(x).max()
    sf.write(sys.argv[1], np.stack([x, x], 1), SR); r = lambda q: round(20 * math.log10(np.sqrt((q ** 2).mean()) + 1e-9), 1); print("seconds", round(D, 2), "dB voice", r(v * 2.1), "music", r(mu), "effects", r(fx * .46))
