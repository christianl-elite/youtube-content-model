"""Recorded voiceover -> voice.wav + timing.json. Phrases come from pauses in the recording, in script order; lines not recorded yet keep the guide voice."""
import json, subprocess, numpy as np, soundfile as sf
from make_voice import LINES, weight, say
SR = 24000; TEMPO = 1.15
def phrases(path, tempo, db=-38, gap=.15):
    subprocess.run(['ffmpeg','-v','error','-y','-i',path,'-ac','1','-ar',str(SR),'-af',f'atempo={tempo}','vo_t.wav'], check=True); a, _ = sf.read('vo_t.wav')
    e = np.sqrt(np.convolve(a**2, np.ones(480)/480, 'same')); on = e > np.sqrt((a**2).mean())*10**(-22/20); ix = np.where(on)[0]; out = []; s = p = ix[0]
    for i in ix[1:]:
        if i-p > gap/tempo*SR: out.append((s,p)); s = i
        p = i
    return a, out+[(s,p)]
SPLIT = [  # phrase text exactly as the recording pauses; second value: pause after
 [('In this town...',.12),('every time you say sorry, a pelican appears.',.12)],[('One sorry...',.18),('one pelican.',.18),('And the town keeps count.',.18)],[('They only leave...',.15),('if you feed them a fish.',.3)],
 [('So in Pardon Bay, you never apologize...',.18),('you just say,',.12),('"That happened."',.3)],[('It worked great...',.2),('until Tuesday.',.6)],[("That's when Bex moved here...",.15),('from the politest town on Earth.',.25)],
 [('First thing she did...',.15),("was step on the baker's foot.",.2)],[('Sorry!',.4),('Oh no... sorry!',.45)],[('Then she apologized... to the pelicans.',.2),('By lunch, we had twelve.',.25)]]

SPLIT2 = [
 [('Bex just smiled.',.18),("It's okay...",.15),('I brought a spoon.',.3)],
 [('At school,',.06),('our teacher lost our tests...',.15),('and apologized to all thirty of us.',.12)],
 [('The pelicans swallowed the desks...',.18),('the clock...',.2),('and Martin.',.6)],
 [("Don't panic,",.08),('said Bex.',.12),('I brought a spoon.',.3)],
 [('Then a breakup song came on the radio...',.15),('and the chorus was the S word.',.15),('Forty times.',.7)],
 [("Now you couldn't see the town...",.2),('just beaks.',.5)],
 [('Only one person was smiling.',.15),('Gilda Brine...',.15),('owner of the only fish shop.',.12)],
 [('One fish...',.2),('one hundred coins.',.2)],[('And guess who wrote the song.',.35)],
 [('In forty years,',.1),('Gilda had never said the S word...',.2),('not once.',.2)],
 [('So Bex walked right up to her...',.15),('and whispered something.',.8)],[('Gilda leaned in.',.25),('Sorry?',1.2)],
 [('Bex grinned.',.15),('I said...',.15),('I brought a spoon.',.4)],
 [('Then the sky went dark...',.25),('forty years of skipped apologies,',.12),('all at once.',.6)],
 [('One giant egg landed on the fish shop.',.45),('Bex tapped it with her spoon...',.8)],[('And a tiny voice inside said...',.5),('Sorry.',.35)]]
MERGE2 = {6, 15, 22}   # chunks (1-based) that run on into the next one
def lay(path, ph, a, split, out, T, t, first):
    subprocess.run(['ffmpeg','-v','error','-y','-i',path,'-ac','1','-ar',str(SR),'-af',f'atempo={TEMPO}','vo_t.wav'], check=True); b, _ = sf.read('vo_t.wav')
    want = [x for l in split for x in l]; assert len(ph) >= len(want), (len(ph), len(want)); g = .11/np.sqrt((b[np.abs(b) > .005]**2).mean()); k = 0
    for i, L in enumerate(split, first):
        r = {'line':i,'start':t,'words':[]}
        for text, p in L:
            s, e = int(ph[k][0]/TEMPO), int(ph[k][1]/TEMPO); k += 1; lo = max(s-int(.03*SR), 0); hi = min(e+int(.06*SR), len(b)); x = b[lo:hi]*g; x[:120] *= np.linspace(0,1,120); x[-600:] *= np.linspace(1,0,600)
            ws = text.split(); W = np.array([weight(w) for w in ws]); d = (e-s)/SR; c = np.r_[0,np.cumsum(W)]/W.sum()*d+(s-lo)/SR
            for w, u, v in zip(ws, c, c[1:]): r['words'].append([w,'T',round(t+u,3),round(t+v,3)])
            out += [x, np.zeros(int(p*SR))]; t += (len(x)+int(p*SR))/SR
        r['end'] = t; T.append(r)
    return t
if __name__ == '__main__':
    out = []; T = []; a, ph = phrases('vo.mp3', TEMPO, gap=.15); ph = [(s*TEMPO+1e-6, e*TEMPO+1e-6) for s, e in ph]; t = lay('vo.mp3', ph[:sum(map(len, SPLIT))], a, SPLIT, out, T, 0, 1)
    a, c = phrases('vo2.mp3', 1.0, gap=.12); ph = []; join = False
    for i, (s, e) in enumerate(c, 1): ph = ph[:-1]+[(ph[-1][0], e)] if join else ph+[(s, e)]; join = i in MERGE2
    assert len(ph) == sum(map(len, SPLIT2)), len(ph); t = lay('vo2.mp3', ph, a, SPLIT2, out, T, t, len(SPLIT)+1)
    for (s,e), w in zip(ph, [x for l in SPLIT2 for x in l]): print(round((e-s)/SR*20/sum(weight(q) for q in w[0].split()),2), w[0])
    sf.write('voice_new.wav', np.concatenate(out), SR); json.dump(T, open('timing_new.json','w')); print('total', round(t,2))
