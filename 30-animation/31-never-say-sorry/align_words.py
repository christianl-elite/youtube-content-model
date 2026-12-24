"""align_words.py: word times for the recorded voice. Guide speech gives per-word lengths, then DTW on MFCCs inside each recorded phrase places them. Writes captions.json."""
import json, re, numpy as np, soundfile as sf, onnxruntime as ort
from scipy.fft import dct
from scipy.signal import resample_poly
from kokoro_onnx import Kokoro
from make_vo import SPLIT, SPLIT2
SR = 24000; HOP = 240
def expose(src='kokoro-v1.0.int8.onnx', name=b'/encoder/Round_output_0'):
    # protobuf merge: appending a ModelProto that holds only graph.output adds one output (durations per token)
    ld = lambda tag, b: bytes([tag]) + (bytes([len(b)]) if len(b) < 128 else bytes([len(b) & 127 | 128, len(b) >> 7])) + b
    vi = ld(0x0A, name); open('kokoro_dur.onnx','wb').write(open(src,'rb').read() + ld(0x3A, ld(0x62, vi)))
def mfcc(a):
    n = 600; a = np.append(a[0], a[1:]-.97*a[:-1]); a = np.pad(a, (n//2, n)); F = np.stack([a[i:i+n]*np.hanning(n) for i in range(0, len(a)-n, HOP)]); S = np.abs(np.fft.rfft(F, 1024))**2
    m = np.linspace(2595*np.log10(1+100/700), 2595*np.log10(1+7500/700), 34); h = (700*(10**(m/2595)-1))/SR*1024; k = np.arange(513)
    fb = np.stack([np.clip(np.minimum((k-h[i])/(h[i+1]-h[i]), (h[i+2]-k)/(h[i+2]-h[i+1])), 0, None) for i in range(32)]); c = dct(np.log(S@fb.T+1e-7), norm='ortho')[:, :13]; c[:,0] *= .5
    c = (c-c.mean(0))/(c.std(0)+1e-6)*np.r_[1.2, np.ones(12)]; d = np.gradient(c, axis=0); return np.c_[c, d*1.5]
def dtw(A, B):
    n, m = len(A), len(B); C = np.sqrt(((A[:,None]-B[None])**2).mean(2)); C += .5*np.abs(np.arange(n)[:,None]/n-np.arange(m)[None]/m)
    D = np.full((n+1, m+1), 1e9); D[0,0] = 0; P = np.zeros((n+1, m+1), int)
    for i in range(1, n+1):
        for j in range(1, m+1):
            o = (D[i-1,j-1], D[i-1,j]+.12, D[i,j-1]+.12); k = int(np.argmin(o)); D[i,j] = o[k]+C[i-1,j-1]; P[i,j] = k
    i, j = n, m; path = []
    while i > 0 and j > 0: path.append((i-1,j-1)); k = P[i,j]; i, j = i-(k != 2), j-(k != 1)
    return np.array(path[::-1]), D[n,m]/len(path)
if __name__ == '__main__':
    expose(); K = Kokoro('kokoro-v1.0.int8.onnx', 'voices-v1.0.bin'); S = ort.InferenceSession('kokoro_dur.onnx', providers=['CPUExecutionProvider']); print([(o.name) for o in S.get_outputs()], [(i.name, i.type) for i in S.get_inputs()])
    v, _ = sf.read('voice.wav'); T = json.load(open('timing.json')); st = K.get_voice_style('am_michael'); out = []
    for L, ph in zip(T, SPLIT+SPLIT2):
        w = iter(L['words'])
        for text, _ in ph:
            W = [next(w) for _ in text.split()]; assert [x[0] for x in W] == text.split(); s, e = W[0][2], W[-1][3]
            ps = [K.tokenizer.phonemize(re.sub(r'[."]+$|^"', '', x) or x, 'en-us') for x in text.split()]; tok = [K.tokenizer.tokenize(p) for p in ps]; ids = []; own = []
            for k, q in enumerate(tok): ids += q+([16] if k < len(tok)-1 else []); own += [k]*len(q)+([-1] if k < len(tok)-1 else [])
            inp = {}
            for i in S.get_inputs():
                inp[i.name] = np.array([[0]+ids+[0]], np.int64) if 'tok' in i.name or 'id' in i.name else np.array(st[len(ids)], np.float32).reshape(1,-1) if i.name == 'style' else np.ones(1, np.float32 if 'float' in i.type else np.int32)
            au, du = S.run(None, inp)[:2]; au = au.ravel(); du = np.asarray(du).ravel(); u = len(au)/du.sum(); edge = np.r_[0, np.cumsum(du)]*u
            b0 = [edge[1+own.index(k)]/SR for k in range(len(tok))]; e0 = edge[1+len(own)-own[::-1].index(len(tok)-1)]/SR
            g = au[int(b0[0]*SR):int(e0*SR)]; x = v[int(s*SR):int(e*SR)]; p, c = dtw(mfcc(g), mfcc(x)); f = lambda t: np.median(p[np.abs(p[:,0]-min((t-b0[0])*100, p[-1,0])) < 1.5, 1])/100
            lin = [(t-b0[0])/(e0-b0[0])*(e-s) for t in b0]; al = [0]+[f(t) for t in b0[1:]]
            for k, q in enumerate(W): out.append([L['line'], q[0], round(s+al[k],3), round(s+(al[k+1] if k+1 < len(W) else e-s),3)])
            print(L['line'], f'cost {c:.2f} rate {(e0-b0[0])/(e-s):.2f}', ' '.join(f"{q[0]}[{s+a:.2f} dur{s+l-s-a:+.2f} old{q[2]-s-a:+.2f}]" for q, a, l in zip(W, al, lin)))
    json.dump(out, open('captions.json','w'))
