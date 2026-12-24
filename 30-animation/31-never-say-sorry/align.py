import numpy as np, soundfile as sf, json
from scipy.fftpack import dct
def feat(a, sr=24000, hop=240, n=600):
    a = a/np.sqrt((a**2).mean()); a = np.append(a[0], a[1:]-.95*a[:-1]); F = np.lib.stride_tricks.sliding_window_view(np.pad(a,(n//2,n)), n)[::hop]*np.hanning(n); P = np.abs(np.fft.rfft(F, 1024))**2
    m = lambda f: 2595*np.log10(1+f/700); pts = 700*(10**(np.linspace(m(80),m(8000),42)/2595)-1); b = np.fft.rfftfreq(1024,1/sr); W = np.array([np.interp(b,[pts[i],pts[i+1],pts[i+2]],[0,1,0]) for i in range(40)])
    L = np.log(P@W.T+1e-3); c = dct(L, axis=1, norm='ortho')[:,:14]; c[:,1:] = (c[:,1:]-c[:,1:].mean(0))/(c[:,1:].std(0)+1e-6); c[:,0] = (c[:,0]-c[:,0].mean())/c[:,0].std()*2; return c
def dtw(X, Y):
    D = np.sqrt(((X[:,None]-Y[None])**2).sum(-1)); n, m = D.shape; C = np.full((n+1,m+1), np.inf); C[0,0] = 0; B = np.zeros((n,m), np.int8)
    for i in range(n):
        for j in range(m):
            o = (C[i,j], C[i,j+1]+.3, C[i+1,j]+.3); k = int(np.argmin(o)); C[i+1,j+1] = D[i,j]+o[k]; B[i,j] = k
    i, j = n-1, m-1; p = []
    while i >= 0 and j >= 0: p.append((i,j)); k = B[i,j]; i, j = (i-1,j-1) if k == 0 else (i-1,j) if k == 1 else (i,j-1)
    return p[::-1], C[n,m]/(n+m), D
if __name__ == '__main__':
    a, _ = sf.read('voice.wav'); b, _ = sf.read('vo_raw.wav'); X, Y = feat(a), feat(b); print(X.shape, Y.shape)
    p, c, D = dtw(X, Y); p = np.array(p); np.save('path.npy', p); print('cost', c); T = json.load(open('timing.json')); f = lambda t: float(np.interp(t*100, p[:,0], p[:,1]))/100
    for L in T: 
        w = L['words']; i0, i1 = w[0][2]*100, w[-1][3]*100; s = p[(p[:,0]>=i0)&(p[:,0]<=i1)]; print(L['line'], round(f(w[0][2]),2), round(f(w[-1][3]),2), 'ratio', round((f(w[-1][3])-f(w[0][2]))/(w[-1][3]-w[0][2]),2), 'dist', round(float(D[s[:,0],s[:,1]].mean()),2), ' '.join(x[0] for x in w)[:50])
