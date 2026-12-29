"""Original music and sound effects, mixed under the narration: python sound.py mix.wav"""
import json, math, pathlib, sys
import numpy as np, soundfile as sf
from scipy.signal import fftconvolve, resample_poly
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "31-never-say-sorry"))
from make_mix import SR, boom, flt, pluck, put, t_
from cuts import cuts, pace, END

rng = np.random.default_rng(4)
noise = lambda d: rng.normal(size=int(d * SR))
hz = lambda n: 440 * 2 ** ((n - 69) / 12)
swell = lambda d: np.sin(np.pi * t_(d) / d)


def clank(k=1):  # copper on a reed mat: dull, uneven partials
    t = t_(.5); return sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t / d) for f, a, d in ((212, 1, .09), (547, .5, .06), (913, .35, .05), (1490, .2, .03))) * .5 + flt(noise(.5), 700) * np.exp(-t / .03)


def press(): t = t_(.13); return flt(flt(noise(.13), 1500), 220, "high") * np.sin(np.pi * t / .13) ** 2 * .9
def scrape(d): return flt(flt(noise(d), 1700), 350, "high") * swell(d) * (1 + .5 * np.sin(2 * np.pi * 23 * t_(d))) * .5
def wind(d): t = t_(d); return flt(flt(noise(d), 620), 160, "high") * swell(d) ** .6 * (1 + .45 * np.sin(2 * np.pi * .7 * t + 1)) * .7
def sand(d): return flt(flt(noise(d), 5200), 1100, "high") * swell(d) ** .7 * .32
def water(d): t = t_(d); return flt(noise(d), 480) * (.5 + .5 * np.sin(2 * np.pi * .8 * t)) ** 2 * swell(d) ** .5 * .5
def ring(f=1900, d=1.4): t = t_(d); return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * r / (d * .3)) for r, a in ((1, 1), (2.76, .4), (5.4, .15))) * .2 * np.minimum(t / .004, 1)
def rise(d): t = t_(d); return sum(np.sin(2 * np.pi * f * t) for f in (73.4, 74.1, 110.2, 146.8)) * (t / d) ** 2.2 * np.minimum((d - t) / .06, 1) * .22
def steps(d, gap): o = np.zeros(int(d * SR)); [put(o, flt(noise(.12), 900) * np.exp(-t_(.12) / .025), i * gap + .1, .5) for i in range(int(d / gap))]; return o


def drum(low=True): f, d = (68, .32) if low else (175, .10); t = t_(.6); return np.sin(2 * np.pi * (f * t + 5 * (1 - np.exp(-t / .03)))) * np.exp(-t / d) * .8 + flt(noise(.6), 1100) * np.exp(-t / .012) * .5


def room(x, d=1.9, wet=.28):
    ir = noise(d) * np.exp(-t_(d) / (d * .22)); ir = flt(ir, 3400); ir /= np.sqrt((ir ** 2).sum()); return x + wet * fftconvolve(x, ir)[:len(x)]


def score(D, at):
    """A lyre in D with a flat second and a raised third over a low drone. at gives the seconds of the story's turns."""
    b = np.zeros(int((D + 2) * SR)); beat = 60 / 76; t = t_(D + 2)[:len(b)]
    dr = sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in ((hz(38), .5, 0), (hz(38) * 1.004, .4, 1), (hz(45), .28, 2), (hz(50), .14, 0))) * (.8 + .2 * np.sin(2 * np.pi * .11 * t)); b += flt(dr, 420) * .20
    A, B = [62, 0, 69, 70, 69, 0, 66, 63], [62, 0, 66, 67, 69, 0, 63, 62]; C = [74, 0, 72, 70, 69, 0, 66, 0]
    for i in range(int(D / (beat / 2))):
        s = i * beat / 2; bar, k = divmod(i, 8)
        quiet = at["dig"] - .2 < s < at["alone"] or at["silver"] - .3 < s < at["maybe"] or s > at["last"] - .4
        if quiet:
            if k == 0 and s < at["last"] - .4: put(b, pluck(hz(62 if s < at["alone"] else 50), 1.6), s, .30)
            continue
        n = (A, B, A, C)[bar % 4][k]
        if n: put(b, pluck(hz(n), 1.1), s + rng.uniform(-.008, .008), .34 * (1.15 if k == 0 else rng.uniform(.75, 1)))
        if k in (0, 4): put(b, pluck(hz(50 if k == 0 else 45), 1.3), s, .30)
        if s > at["his"]:
            if k in (0, 3): put(b, drum(), s, .42 if k == 0 else .25)
            if k in (2, 6, 7) and s > at["bad"]: put(b, drum(False), s, .13)
    return b


if __name__ == "__main__":
    T = json.loads((HERE / "timing.json").read_text()); P = {s: (a / 30, b / 30) for s, a, b in cuts()}; D = END / 30; v, sr = sf.read(HERE / "voice.wav")
    v = resample_poly(v, SR, sr); v = np.pad(v, (0, max(0, int(D * SR) - len(v))))[:int(D * SR)]; fx = np.zeros_like(v); on = lambda s: P[s][0]; ln = lambda s: P[s][1] - P[s][0]
    put(fx, boom(), 0, .55); put(fx, boom(), on("01b"), .35); put(fx, water(ln("02b") + ln("02c")), on("02b"), .8)
    for t, k in ((.12, 1), (.48, .92), (.86, 1.08), (1.30, .97)): put(fx, clank(k), on("04a") + t, .8)
    put(fx, boom(), on("05c"), .5); put(fx, wind(ln("06a") + ln("06b") + ln("06c") + .5), on("06a"), .8); put(fx, steps(ln("06a"), .54 * pace["06a"]), on("06a"), .35); put(fx, steps(ln("06c"), .54 * pace["06c"]), on("06c"), .4)
    for t in np.arange(.35, ln("07") / pace["07"] - .05, .52): put(fx, press(), on("07") + (t - .03) * pace["07"], 1.0)
    for i in range(int(ln("08a") / pace["08a"] / .20)): put(fx, press(), on("08a") + (.05 + .2 * i) * pace["08a"], .75)
    put(fx, scrape(.75), on("09b") + .3, .9); put(fx, wind(ln("11a") + .6), on("11a"), .9); put(fx, sand(ln("11b") * .9), on("11b"), 1.0); put(fx, rise(ln("11b")), on("11b"), .5)
    for s, f in (("12b", 1500), ("13a", 1700), ("13b", 1420)): put(fx, ring(f), on(s) + .1, .30)
    put(fx, rise(ln("14")), on("14"), .7); put(fx, ring(2350, 2.2), on("15") + .05, .55); put(fx, rise(ln("16a") + ln("16b") * .6), on("16a"), .5); put(fx, wind(ln("17b") + ln("17c")), on("17b"), .8)
    put(fx, boom(), P["18"][1], .7); put(fx, ring(990, 2.0), P["18"][1] + .45, .25)
    at = {"his": on("02a"), "bad": on("04a"), "dig": on("11a"), "alone": on("12b"), "silver": on("15"), "maybe": on("16a"), "last": on("18")}
    loud = np.sqrt(np.convolve(v ** 2, np.ones(4800) / 4800, "same")); duck = np.convolve(1 - .5 * np.clip(loud / .05, 0, 1), np.ones(4800) / 4800, "same")
    mu = room(score(D, at), 2.4, .5)[:len(v)]; mu *= .25 / np.abs(mu).max() * duck; q = int(P["18"][1] * SR); mu[q:] *= np.exp(-t_(D + 1)[:len(mu) - q] / .25)
    fx = room(fx, 1.8, .22) * (.55 + .45 * duck); x = np.tanh((room(v, .5, .05) * 2.1 + fx * .46 + mu) * 1.05); x[-int(.25 * SR):] *= np.linspace(1, 0, int(.25 * SR)); x *= .74 / np.abs(x).max()
    sf.write(sys.argv[1], np.stack([x, x], 1), SR); r = lambda q: round(20 * math.log10(np.sqrt((q ** 2).mean()) + 1e-9), 1); print("seconds", round(D, 2), "dB voice", r(v * 2.1), "music", r(mu), "effects", r(fx * .46))
