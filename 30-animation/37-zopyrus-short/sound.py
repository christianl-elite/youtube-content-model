"""Music and sound effects under the narration: python sound.py mix.wav. The instruments come from 35-ea-nasir-short/sound.py."""
import importlib.util, json, math, pathlib, sys
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
from cuts import cuts, END

HERE = pathlib.Path(__file__).parent
_s = importlib.util.spec_from_file_location("ea_nasir_sound", HERE.parent / "35-ea-nasir-short/sound.py"); K = importlib.util.module_from_spec(_s); _s.loader.exec_module(K)
from make_mix import SR, boom, flt, put, t_

noise, ring, rise, wind, steps, drum, scrape, clank, room = K.noise, K.ring, K.rise, K.wind, K.steps, K.drum, K.scrape, K.clank, K.room


def horn(d=1.4, f=98): t = t_(d); return flt(sum(np.sin(2 * np.pi * f * k * t + .3 * np.sin(2 * np.pi * 4.6 * t)) / k for k in range(1, 9)), 900) * np.minimum(t / .12, 1) * np.minimum((d - t) / .35, 1) * .35
def snip(): t = t_(.22); return flt(flt(noise(.22), 6500), 2400, "high") * np.sin(np.pi * t / .22) ** 3 * .8
def tick(k=1): t = t_(.12); return (np.sin(2 * np.pi * 830 * k * t) + .5 * np.sin(2 * np.pi * 1610 * k * t)) * np.exp(-t / .016) * .45
def thud(): t = t_(.5); return np.sin(2 * np.pi * (52 * t + 3 * (1 - np.exp(-t / .03)))) * np.exp(-t / .14) + flt(noise(.5), 500) * np.exp(-t / .05) * .6
def groan(d): t = t_(d); f = 62 + 16 * np.sin(2 * np.pi * .43 * t) + 7 * np.sin(2 * np.pi * 1.7 * t); p = 2 * np.pi * np.cumsum(f) / SR; return flt(np.sign(np.sin(p)) * (.6 + .4 * np.sin(2 * np.pi * 21 * t)) + .4 * noise(d), 700) * np.sin(np.pi * t / d) ** .5 * .4
def army(d, pace): o = np.zeros(int(d * SR)); r = np.random.default_rng(1); [put(o, flt(noise(.14), 700) * np.exp(-t_(.14) / .035), t, r.uniform(.25, .6)) for i in range(int(d / pace)) for t in np.clip(i * pace + r.normal(0, .03, 7), 0, d - .2)]; return o
def fire(d): o = np.zeros(int(d * SR)); r = np.random.default_rng(2); [put(o, flt(noise(.03), 4000) * np.exp(-t_(.03) / .004), t, r.uniform(.1, .5)) for t in r.uniform(0, d - .05, int(d * 14))]; return o + flt(noise(d), 260) * .08


if __name__ == "__main__":
    P = {s: (a / 30, b / 30) for s, a, b in cuts()}; D = END / 30; v, sr = sf.read(HERE / "voice.wav")
    v = resample_poly(v, SR, sr); v = np.pad(v, (0, max(0, int(D * SR) - len(v))))[:int(D * SR)]; fx = np.zeros_like(v); on = lambda s: P[s][0]; ln = lambda s: P[s][1] - P[s][0]
    def add(x, shot, gain, late=0): put(fx, x, on(shot) + late, gain)
    add(boom(), "01a", .55); add(boom(), "01b", .35); add(wind(ln("02c") + ln("03a") + ln("03b")), "02c", .8); add(horn(), "02c", .5, .3); add(thud(), "03a", .5)
    add(wind(ln("04b")), "04b", .5); add(fire(ln("05a") + ln("05b")), "05a", .6); add(ring(1500), "05b", .35, .3); add(fire(ln("06a") + ln("06b") + ln("06c") + ln("06d")), "06a", .7)
    add(ring(2900, 1.8), "06b", .45, .15); add(rise(ln("06a")), "06a", .5); [add(snip(), "06c", .6, q) for q in (.05, .42, .80)]; add(thud(), "06d", .7, .05); add(scrape(.5), "06d", .5, .1)
    add(boom(), "07a", .45, .45); add(steps(.7), "07a", .6, .7); add(boom(), "08", .4); add(wind(ln("09a") + ln("09b") + ln("09c")), "09a", .8); add(steps(ln("09a")), "09a", .5)
    add(horn(1.6, 82), "10", .5); add(army(ln("10") + ln("11a"), .54), "10", .8); [add(boom(), s, g, .05) for s, g in (("11b", .4), ("11c", .55), ("11d", .75))]; add(wind(ln("11b") + ln("11c") + ln("11d")), "11b", 1.0)
    add(horn(1.8, 110), "12a", .45, .1); add(wind(ln("12b")), "12b", .7); add(rise(ln("13a") + ln("13b") * .6), "13a", .6)
    for i in range(28): add(tick(.85 + .3 * ((i * 7) % 5) / 5), "13b", .5, ln("13b") * .62 + i * .035 + .02 * ((i * 3) % 5) + .2)
    for i in range(4): add(ring(2300 + 180 * i, .9), "14a", .13, .2 + i * .38)
    add(fire(ln("14b")), "14b", .6); add(wind(ln("15a")), "15a", 1.0); add(boom(), "15a", .4); add(thud(), "15b", .6, .1); add(army(ln("16a") + ln("16b"), .20), "16a", 1.3); add(horn(1.6, 98), "16a", .7, .1); add(rise(ln("16a") + ln("16b")), "16a", .8)
    add(thud(), "17", .9, .05); add(groan(ln("17") * .9), "17", .7, .12); add(boom(), "17", .7, .85); add(wind(ln("17")), "17", .6)
    add(fire(ln("19a")), "19a", .5); add(ring(1700), "19b", .3, 1.9); add(rise(ln("20")), "20", .5); add(wind(ln("21a") + ln("21b") + 1), "21a", 1.0); add(ring(990, 2.0), "21b", .4); add(boom(), "21b", .5)
    put(fx, boom(), P["21b"][1], .7); put(fx, ring(990, 2.0), P["21b"][1] + .45, .25)
    at = {"his": on("02a"), "bad": on("07a"), "dig": on("13a"), "alone": on("14a"), "silver": on("17"), "maybe": on("18a"), "last": on("21b")}
    loud = np.sqrt(np.convolve(v ** 2, np.ones(4800) / 4800, "same")); duck = np.convolve(1 - .5 * np.clip(loud / .05, 0, 1), np.ones(4800) / 4800, "same")
    mu = room(K.score(D, at), 2.4, .5)[:len(v)]; mu *= .25 / np.abs(mu).max() * duck; q = int(P["21b"][1] * SR); mu[q:] *= np.exp(-t_(D + 1)[:len(mu) - q] / .25)
    fx = room(fx, 1.8, .22) * (.55 + .45 * duck); x = np.tanh((room(v, .5, .05) * 2.1 + fx * .46 + mu) * 1.05); x[-int(.25 * SR):] *= np.linspace(1, 0, int(.25 * SR)); x *= .74 / np.abs(x).max()
    sf.write(sys.argv[1], np.stack([x, x], 1), SR); r = lambda q: round(20 * math.log10(np.sqrt((q ** 2).mean()) + 1e-9), 1); print("seconds", round(D, 2), "dB voice", r(v * 2.1), "music", r(mu), "effects", r(fx * .46))
