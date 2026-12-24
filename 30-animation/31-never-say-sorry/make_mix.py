"""Original synthesized score and effects, mixed under the narration with ducking. make_mix.py <module> <out.wav>"""
import sys, importlib, json, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
SR = 48000; TAIL = 1.15; rng = np.random.default_rng(1)
def t_(d): return np.arange(int(d*SR))/SR
def flt(x, f, kind='low'): return sosfilt(butter(2, f, kind, fs=SR, output='sos'), x)
def env(t, a, d): return np.minimum(t/a, 1)*np.exp(-t/d)
def sweep(f0, f1, d, p=1): t = t_(d); f = f0*(f1/f0)**((t/d)**p); return np.sin(2*np.pi*np.cumsum(f)/SR), t
def whistle(): x, t = sweep(1900, 520, .42); return x*np.minimum(t/.03,1)*np.minimum((.42-t)/.03,1)*.16
def thud(): x, t = sweep(170, 48, .3, .5); return (x*np.exp(-t/.08)+flt(rng.normal(size=len(t)), 500)*np.exp(-t/.03)*.8)*.75
def honk(k=1): t = t_(.3); f = 233*k*(1-.12*t/.3); ph = 2*np.pi*np.cumsum(np.full(len(t), 1.)*f)/SR; x = np.sign(np.sin(ph))*.5+np.sin(ph*2.01)*.4; return flt(flt(x, 1500), 260, 'high')*np.minimum(t/.015,1)*np.minimum((.3-t)/.08,1)*.42
def gulp(): x, t = sweep(260, 620, .13); y, u = sweep(500, 140, .12); return np.r_[x*np.sin(np.pi*t/.13), y*np.sin(np.pi*u/.12)]*.45
def pop(): x, t = sweep(380, 1500, .07); return x*np.exp(-t/.03)*.5
def flip(): t = t_(.12); n = flt(rng.normal(size=len(t)), 2500, 'high'); return n*(np.exp(-t/.008)+.7*np.exp(-np.abs(t-.06)/.006))*.4
def rustle(): t = t_(.5); return flt(rng.normal(size=len(t)), 1800, 'high')*np.abs(np.sin(t*60))*np.exp(-t/.16)*.22
def whoosh(): t = t_(.45); return flt(rng.normal(size=len(t)), 1200)*np.sin(np.pi*t/.45)**2*.6
def step(): t = t_(.07); return flt(rng.normal(size=len(t)), 900)*np.exp(-t/.015)*.35
def pluck(f, d=.55, g=1):
    n = int(SR/f); b = flt(rng.uniform(-1,1,n), 3800); o = np.empty(int(d*SR)); 
    for i in range(0, len(o), n): o[i:i+n] = b[:len(o[i:i+n])]; b = .5*(b+np.roll(b,1))*.985
    return o*np.minimum((d-t_(d)[:len(o)])/.05, 1)*g
def add(buf, x, at, g=1): i = int(at*SR); j = min(i+len(x), len(buf)); 
def put(buf, x, at, g=1):
    i = int(at*SR); a = max(-i,0); i = max(i,0); j = min(i+len(x)-a, len(buf))
    if j > i: buf[i:j] += x[a:a+j-i]*g
def N(d): return rng.normal(size=int(d*SR))
def hiss(): t = t_(.6); return flt(N(.6), 3000, 'high')*np.exp(-t/.18)*.3
def squeak(): x, t = sweep(700, 1500, .16); return (x+.5*np.sign(x))*np.sin(np.pi*t/.16)*.3
def tok(): t = t_(.18); return (np.sin(2*np.pi*620*t)+.6*np.sin(2*np.pi*1480*t))*np.exp(-t/.03)*.6
def snap(): t = t_(.1); return flt(N(.1), 1500, 'high')*np.exp(-t/.01)*.8
def boing(): t = t_(.5); return np.sin(2*np.pi*(180*t+3.5*np.sin(2*np.pi*11*t)*np.exp(-t/.2)))*np.exp(-t/.18)*.5
def rumble(): t = t_(1.4); return flt(flt(N(1.4), 140), 140)*np.sin(np.pi*t/1.4)*2.2
def boom(): x, t = sweep(110, 30, 1.1, .4); return x*np.exp(-t/.35)*.9+flt(N(1.1), 300)*np.exp(-t/.12)*1.2
def honks(): o = np.zeros(int(.8*SR)); [put(o, honk(k), .012*i, .5) for i, k in enumerate((.8,.9,1,1.12,1.25,1.5))]; return o
def bellt(f, d): t = t_(d); return sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t/(d*.3/r**.5)) for r, a in ((1,1),(2.76,.5),(5.4,.25)))*.28
def bell(): o = np.zeros(int(1.1*SR)); put(o, bellt(1320,.9), 0); put(o, bellt(1320,.8), .13, .8); return o
def ding(): return bellt(1760, .9)
def coin(): return bellt(2600*rng.uniform(.85,1.25), .3)*.7
def hum(): t = t_(1.8); return (np.sin(2*np.pi*73*t)+.6*np.sin(2*np.pi*110*t)+.4*np.sin(2*np.pi*87.3*t))*np.sin(np.pi*t/1.8)*.3
def creak(): t = t_(.5); return flt(np.sign(np.sin(2*np.pi*(60*t+20*np.sin(6*t)))), 900)*np.sin(np.pi*t/.5)*.15
def scratch(): t = t_(.35); return flt(N(.35), 2200)*np.abs(np.sin(2*np.pi*5*t))*.7
def whisper(): t = t_(1.0); return flt(flt(N(1.0), 5500), 1800, 'high')*np.abs(np.sin(2*np.pi*3.1*t))*np.sin(np.pi*t)*.35
def wind(): t = t_(1.8); return flt(flt(N(1.8), 700), 200, 'high')*np.sin(np.pi*t/1.8)*(1+.4*np.sin(9*t))*.6
def crack(): o = np.zeros(int(.35*SR)); [put(o, snap(), x, g) for x, g in ((0,1),(.05,.5),(.09,.8),(.17,.4),(.22,.6))]; return o
def squish(): x, t = sweep(300, 900, .2); return flt(x+.6*rng.normal(size=len(t)), 1400)*np.sin(np.pi*t/.2)*.35
def song(d, bpm=100):
    # original waltz-like breakup tune on a tinny radio, no words
    b = np.zeros(int(d*SR)); q = 60/bpm; m = lambda n: 440*2**((n-69)/12); mel = [(76,1),(74,.5),(72,.5),(71,1.5),(69,.5),(72,1),(71,.5),(67,.5),(69,2)]; at = 0; i = 0
    while at < d:
        n, l = mel[i%9]; t = t_(l*q*.95); v = np.sin(2*np.pi*m(n)*t+.25*np.sin(2*np.pi*5.5*t)*np.minimum(t/.2,1)); v = v+.35*np.sin(2*v)+.2*np.sin(4*np.pi*m(n)*t); put(b, v*np.minimum(t/.03,1)*np.minimum((t[-1]-t)/.05,1)*.28, at); at += l*q; i += 1
    for k in range(int(d/q)+1): r = (45,53,48,55)[(k//4)%4]; put(b, pluck(m(r+(0 if k%2 == 0 else 7)), .5), k*q, .6); [put(b, pluck(m(r+x), .3), (k+.5)*q, .25) for x in (12,16 if r in (53,48,55) else 15,19)]
    return flt(flt(b, 3200), 350, 'high')
def score(D, bpm=126):
    b = np.zeros(int(D*SR)); q = 60/bpm; m = lambda n: 440*2**((n-69)/12)
    ch = [(48,60,64,67),(53,60,65,69),(50,62,65,69),(55,59,62,67)]; mel = [[76,0,79,76,0,72,74,0],[77,0,81,77,0,72,76,74],[74,77,0,81,79,0,77,0],[79,0,74,71,0,74,72,0]]
    for bar in range(int(D/(4*q))+1):
        c = ch[bar%4]
        for i in range(8):
            at = (bar*4+i/2)*q
            if i % 4 == 0: put(b, pluck(m(c[0]-(0 if i == 0 else 5)), .5), at, .85)
            if i % 2 == 1:
                for n in c[1:]: put(b, pluck(m(n), .28), at, .28)
            n = mel[bar%4][i]
            if n and bar % 8 != 7: put(b, pluck(m(n), .4), at, .45)
            if i % 4 == 2: t = t_(.05); put(b, flt(rng.normal(size=len(t)), 3500, 'high')*np.exp(-t/.012), at, .13)
    return b
if __name__ == '__main__':
    from timeline import plan
    M = importlib.import_module(sys.argv[1]); P = {s: (a/30, b/30, h/30) for s, a, b, h, _ in plan(M.SHOTS)}; D = max(v[1] for v in P.values())+(TAIL if hasattr(M, 'song') else 0)
    v, sr = sf.read('voice.wav'); v = resample_poly(v, SR, sr)[:int(D*SR)]; v = np.pad(v, (0, int(D*SR)-len(v))); fx = np.zeros_like(v)
    duck = np.ones_like(v)
    for name, at, g in M.sfx(P):
        put(fx, globals()[name](), at, g)
    if hasattr(M, 'song'): a, b = M.song(P); put(fx, song(b-a), a, .55)
    if hasattr(M, 'drone'):
        a, b = M.drone(P); t = t_(b-a); r = t/(b-a); put(fx, sum(np.sin(2*np.pi*f*(1+.35*r)*t) for f in (55,55.6,82.5,110.7))*r**1.5*.28, a)
    for at, d, lv in M.ducks(P): duck[int(at*SR):int((at+d)*SR)] = lv
    k = np.sqrt(np.convolve(v**2, np.ones(4800)/4800, 'same')); k = 1-.55*np.clip(k/.05, 0, 1); sm = np.ones(2400)/2400
    mu = score(D)*np.convolve(k*duck, sm, 'same')
    if hasattr(M, 'song'): put(mu, score(1.0), D-1.0, .8); mu = mu/np.abs(mu).max()*.30
    x = v*2.0+fx*.55+mu; x = np.tanh(x*1.1)/1.1; x = x/np.abs(x).max()*.89; sf.write(sys.argv[2], np.stack([x,x],1), SR); print('mix', D, 'voice rms', round(float(np.sqrt((v*2)**2).mean()),3), 'music rms', round(float(np.sqrt((mu**2).mean())),3))
