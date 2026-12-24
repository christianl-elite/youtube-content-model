"""compose.py <module> <frames> <mix.wav> <out.mp4>: grade, word captions, counter, encode at 1080x1920/30."""
import sys, os, re, json, subprocess, importlib, numpy as np; from PIL import Image, ImageDraw, ImageFont, ImageEnhance
from timeline import plan
M = importlib.import_module(sys.argv[1]); fr, wav, out = sys.argv[2:5]; W, H = 1080, 1920
def font(s): f = ImageFont.truetype('fredoka.ttf', s); f.set_variation_by_axes([700, 100] if f.get_variation_axes()[0]['name'] in (b'Weight','Weight') else [100, 700]); return f
PL = plan(M.SHOTS); P = {s: (a/30, b/30, h/30) for s, a, b, h, _ in PL}; N = max(p[2] for p in PL); HUD = M.hud(P)
FC = font(104); FH = font(74); _c = {}
def cap(s):
    if s in _c: return _c[s]
    F = FC; wide = lambda F: sum(F.getlength(p) for p in s.split())+.34*F.size*s.count(' ')
    if wide(F) > 960: F = font(int(104*960/wide(F)))
    im = Image.new('RGBA', (int(wide(F))+60, 200)); d = ImageDraw.Draw(im)
    for back in (1, 0):
        u = 30
        for p in s.split():
            if back: [d.text((u, y), p, font=F, fill='#141B3C', stroke_width=12, stroke_fill='#141B3C', anchor='ls') for y in (134, 130)]
            else: d.text((u, 130), p, font=F, fill='#FF9A85' if 'sorry' in p.lower() else '#FFFFFF', anchor='ls')
            u += F.getlength(p)+.34*F.size
    _c[s] = im; return im
def badge(n, pulse):
    im = Image.new('RGBA', (290, 130)); d = ImageDraw.Draw(im); d.rounded_rectangle((6,12,284,124), 56, fill='#141B3C'); d.rounded_rectangle((6,6,284,116), 56, fill='#FFF7E6', outline='#141B3C', width=7)
    d.ellipse((30,28,96,94), fill='#FFC9A8', outline='#141B3C', width=5); d.ellipse((60,40,78,58), fill='white'); d.ellipse((67,45,76,54), fill='#141B3C'); d.polygon([(82,54),(140,62),(84,82)], fill='#FF8A5C', outline='#141B3C')
    d.text((208,60), str(n), font=FH, fill='#E8604C' if pulse > 0 else '#141B3C', anchor='mm'); return im
LB = font(44)
STILL = {'2a','3b','7b','10b','12a','12c','13b','14b','14c','16a','16c','22b','23a'}
def push(f, size):
    # shots whose camera stands still get a slow 4% push so no moment freezes
    s, a, b = next((s, a, b) for s, a, b, _, _ in PL if a <= f < b); k = 1-.04*(f-a)/(b-a)*(s in STILL); w, h = size; return ((1-k)*w/2, (1-k)*h/2, (1+k)*w/2, (1+k)*h/2)
GR = json.load(open('groups.json'))
def phrase():
    f = font(112); im = Image.new('RGBA', (1060, 330)); d = ImageDraw.Draw(im)
    for w_, col in ((26,'#141B3C'),(17,'#9A5B22')): d.multiline_text((530,160), 'I brought\na spoon', font=f, fill=col, stroke_width=w_, stroke_fill=col, anchor='mm', align='center', spacing=2)
    d.multiline_text((530,160), 'I brought\na spoon', font=f, fill='#FFD966', anchor='mm', align='center', spacing=2); return im.rotate(5, Image.BICUBIC, expand=True)
PHC = phrase()
ff = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-ss',os.environ.get('RANGE','0').split(',')[0] and str(int(os.environ.get('RANGE','0').split(',')[0])/30),'-i',wav,'-c:v','libx264','-crf','17','-preset',os.environ.get('PRESET','medium'),'-pix_fmt','yuv420p','-colorspace','bt709','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out], stdin=subprocess.PIPE)
TAIL = 34 if hasattr(M, 'song') else 0
def endcard(k):
    im = Image.new('RGB', (W,H), '#FFD966'); d = ImageDraw.Draw(im); s = 1+.12*max(1-k/.15,0); d.ellipse((540-250*s,690-320*s,540+250*s,690+320*s), fill='#F6E3C5', outline='#141B3C', width=14)
    pts = [(540+(38 if i%2 else -38), 470+i*42) for i in range(9)]; d.line(pts, fill='#141B3C', width=11, joint='curve'); [d.ellipse((540+x-20,690+y-20,540+x+20,690+y+20), fill='#FFC29C') for x,y in ((-150,60),(140,-90),(-110,-140),(120,150),(-60,220))]
    d.multiline_text((540,1190), 'Who is in\nthe egg?', font=font(150), fill='#FFFFFF', stroke_width=16, stroke_fill='#141B3C', anchor='mm', align='center', spacing=10)
    if k > .35: d.text((540,1440), 'Part two', font=font(96), fill='#E8604C', stroke_width=10, stroke_fill='#FFF7E6', anchor='mm')
    return im
A, B = map(int, os.environ.get('RANGE', f'0,{N+TAIL}').split(','))  # RANGE=a,b composes a slice so slices can run in parallel
for f in range(A, min(B, N+TAIL)):
    if f >= N:
        ff.stdin.write((Image.new('RGB', (W,H)) if f < N+4 else endcard((f-N-4)/30)).tobytes()); continue
    p = next((q for d in ('fix','blur') if os.path.isfile(q := f'{d}/{f:05d}.png') and not os.path.islink(q)), f'{fr}/{f:05d}.png')
    if not os.path.exists(p): raise SystemExit('missing frame '+p)
    im = Image.open(p).convert('RGB'); z = push(f, im.size); im = im.resize((W,H), Image.LANCZOS, box=z); im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.16)).enhance(1.04); t = f/30
    g = next((g for g in GR if g[1] <= t+1e-6 < g[2]), None)
    if g:
        q = t-g[1]; k = 1+(.18 if g[3] == 'spoon' else .05)*max(1-q/.1, 0); c = PHC if g[3] == 'spoon' else cap(g[0])
        if k > 1: c = c.resize((int(c.width*k), int(c.height*k)), Image.LANCZOS)
        im.paste(c, ((W-c.width)//2, 1290-c.height//2), c)
    a = [h for h in HUD if h[0] <= t+1e-3][-1]
    if a[1] is not None: q = t-a[0]; s = 1+.25*max(1-q/.18, 0); c = badge(a[1], .3-q); c = c.resize((int(c.width*s), int(c.height*s)), Image.LANCZOS); im.paste(c, (60+145-c.width//2, 215-c.height//2), c)
    if os.environ.get('LABEL'): ImageDraw.Draw(im).text((W-40,60), os.environ['LABEL'], font=LB, fill='#FFFFFF', stroke_width=5, stroke_fill='#141B3C', anchor='ra')
    ff.stdin.write(im.tobytes())
ff.stdin.close(); ff.wait(); print('done', N)
