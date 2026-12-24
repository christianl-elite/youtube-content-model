"""Narration: per-segment TTS, word timings, one WAV. Output: voice.wav, timing.json"""
import json, re, numpy as np, soundfile as sf
from scipy.signal import resample_poly
from fractions import Fraction
from kokoro_onnx import Kokoro
K = Kokoro('kokoro-v1.0.int8.onnx', 'voices-v1.0.bin')
SR = 24000
# speaker: voice, speed, pitch
V = {'T': ('am_puck', 1.08, 1.13), 'B': ('af_bella', 1.0, 1.10), 'G': ('bf_emma', .9, .97), 'E': ('af_nicole', .95, 1.45)}
# line: [(speaker, text, pause after)], hold after line
LINES = [
 ([('T','In this town...',.16),('T','every time you say sorry, a pelican appears.',0)],.05),
 ([('T','One sorry...',.2),('T','one pelican. And the town keeps count.',0)],.05),
 ([('T','They only leave...',.2),('T','if you feed them a fish.',0)],.15),
 ([('T','So in Pardon Bay, you never apologize...',.15),('T','you just say, "That happened."',0)],.15),
 ([('T','It worked great...',.2),('T','until Tuesday.',0)],.6),
 ([('T',"That's when Bex moved here...",.15),('T','from the politest town on Earth.',0)],.1),
 ([('T','First thing she did...',.15),('T',"was step on the baker's foot.",0)],.15),
 ([('B','Sorry!',.45),('B','Oh no... sorry!',0)],.45),
 ([('T','Then she apologized...',.15),('T','to the pelicans.',.15),('T','By lunch, we had twelve.',0)],.1),
 ([('T','Bex just smiled.',.1),('B',"It's okay... I brought a spoon.",0)],.3),
 ([('T','At school, our teacher lost our tests...',.15),('T','and apologized to all thirty of us.',0)],.1),
 ([('T','The pelicans swallowed the desks...',.15),('T','the clock...',.2),('T','and Martin.',0)],.6),
 ([('B',"Don't panic,",.05),('T','said Bex.',.1),('B','I brought a spoon.',0)],.3),
 ([('T','Then a breakup song came on the radio...',.15),('T','and the chorus was the S word.',.15),('T','Forty times.',0)],.9),
 ([('T',"Now you couldn't see the town...",.25),('T','just beaks.',0)],.6),
 ([('T','Only one person was smiling.',.1),('T','Gilda Brine...',.15),('T','owner of the only fish shop.',0)],.1),
 ([('T','One fish...',.2),('T','one hundred coins.',0)],.2),
 ([('T','And guess who wrote the song.',0)],.4),
 ([('T','In forty years, Gilda had never said the S word...',.2),('T','not once.',0)],.2),
 ([('T','So Bex walked right up to her...',.15),('T','and whispered something.',0)],.9),
 ([('T','Gilda leaned in.',.25),('G','Sorry?',0)],1.3),
 ([('T','Bex grinned.',.15),('B','I said... I brought a spoon.',0)],.4),
 ([('T','Then the sky went dark...',.25),('T','forty years of skipped apologies, all at once.',0)],.7),
 ([('T','One giant egg landed on the fish shop.',.5),('T','Bex tapped it with her spoon...',0)],.9),
 ([('T','And a tiny voice inside said...',.6),('E','Sorry.',0)],.35),
]
def say(sp, text):
    v, speed, pitch = V[sp]
    a, sr = K.create(text, voice=v, speed=speed / pitch * 1.0 if pitch else speed, lang='en-gb' if v[0]=='b' else 'en-us')
    fr = Fraction(1/pitch).limit_denominator(100)
    a = resample_poly(a, fr.numerator, fr.denominator)
    e = np.convolve(np.abs(a), np.ones(240)/240, 'same'); ix = np.where(e > .012)[0]
    a = a[max(ix[0]-240,0):ix[-1]+600].copy()
    a[-200:] *= np.linspace(1,0,200)
    return a / max(np.sqrt((a**2).mean()),1e-6) * .11
def weight(w): 
    return max(len(re.findall('[aeiouy]+', w.lower())),1)*2 + len(re.sub('[^a-z]','',w.lower()))*.6 + (2.2 if w[-1] in '.,?!' else 0)
if __name__ == '__main__':
    out=[]; t=0; T=[]
    for i,(segs,hold) in enumerate(LINES,1):
        L={'line':i,'start':t,'words':[]}
        for sp,text,p in segs:
            a=say(sp,text); d=len(a)/SR; ws=text.split(); W=np.array([weight(w) for w in ws]); c=np.r_[0,np.cumsum(W)]/W.sum()*d
            for w,x,y in zip(ws,c,c[1:]): L['words'].append([w,sp,round(t+x,3),round(t+y,3)])
            out+= [a,np.zeros(int(p*SR))]; t+=d+p
        out.append(np.zeros(int(hold*SR))); t+=hold; L['end']=t; T.append(L)
        print(i,round(L['start'],2),round(t,2),' '.join(w[0] for w in L['words']))
    a=np.concatenate(out); sf.write('voice.wav',a,SR); json.dump(T,open('timing.json','w')); print(len(a)/SR)
