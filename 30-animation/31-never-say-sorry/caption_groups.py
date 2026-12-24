"""caption_groups.py: captions.json -> groups.json. Snaps S-words to the hiss that starts them, then groups words into short readable phrases."""
import json, re, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
from make_vo import SPLIT, SPLIT2
from make_voice import LINES
a, sr = sf.read('voice.wav'); band = lambda f, k: np.sqrt(np.convolve(sosfilt(butter(4, f, k, fs=sr, output='sos'), a)**2, np.ones(480)/480, 'same'))[::240]
r = band(4500,'hp')/(band(3000,'lp')+.01); on = [i/100 for i in range(1, len(r)) if r[i] > .35 >= r[i-1]]
C = json.load(open('captions.json')); script = [w for segs, _ in LINES for s in segs for w in s[1].split()]
assert [c[1] for c in C] == script, 'captions differ from the script'
k = 0; G = []
for phr in (p for L in SPLIT+SPLIT2 for p in L):
    W = C[k:k+len(phr[0].split())]; k += len(W); t0, t1 = W[0][2], W[-1][3]; t = np.array([w[2] for w in W]+[t1]); fix = {0: t0, len(W): t1}
    for i, w in enumerate(W[1:], 1):
        if re.match(r'"?s(?!h)', w[1].lower()):
            n = min(on, key=lambda x: abs(x-t[i]))
            if abs(n-t[i]) < .22 and t0+.08 < n < t1-.08: fix[i] = n
    ks = sorted(fix); ks = [q for j, q in enumerate(ks) if j == 0 or fix[q] > max(fix[z] for z in ks[:j])]; t = np.interp(t, [t[q] for q in ks], [fix[q] for q in ks])
    txt = [w[1] for w in W]
    if phr[0] == 'I brought a spoon.': G.append([phr[0], t0, t1, 'spoon']); continue
    # fewest groups, then most even, each at most 19 characters and broken after a comma
    best = {0: (0, [])}
    for j in range(1, len(W)+1):
        for i in range(max(0, j-4), j):
            s = ' '.join(txt[i:j])
            if i in best and (len(s) <= 19 or j-i == 1) and not any(x[-1] in ',.!?' for x in txt[i:j-1]):
                weak = j < len(W) and re.sub(r'\W','',txt[j-1].lower()) in ('a','the','to','of','on','her','our','and','in','one','was','so','at')
                c = best[i][0]+100+(len(s)-13)**2/4+30*weak+90*(t[j]-t[i] < .45)+45*(j-i == 1 and len(W) > 1)
                if j not in best or c < best[j][0]: best[j] = (c, best[i][1]+[(i,j)])
    for i, j in best[len(W)][1]: G.append([' '.join(txt[i:j]), float(t[i]), float(t[j]), 'cap'])
assert ' '.join(g[0] for g in G).split() == script
for g, n in zip(G, G[1:]+[[None, 1e9]]): g[1] = round(max(g[1]-.04, 0), 3); g[2] = round(n[1]-.04 if n[1]-g[2] < .45 else g[2]+.3, 3)
json.dump(G, open('groups.json','w'))
if __name__ == '__main__': [print(f'{g[1]:6.2f} {g[2]-g[1]:.2f} {g[0]}') for g in G]
