"""Lines 1-5. Each shot fn(t, h, d, T): t since cut, h hit time, d duration, T absolute time."""
from world import *
import json, numpy as np, soundfile as sf
TIM = json.load(open('timing.json')); _a, _sr = sf.read('voice.wav'); _e = np.sqrt(np.convolve(_a**2, np.ones(1200)/1200, 'same'))
def talk(T): i = int(T*_sr); return clamp((_e[i]-.02)*7.5) if 0 <= i < len(_e) else 0
def blink(T, k=0): x = (T*1.0+k*1.37) % 2.9; return 1 if x < .11 else 0
class Stage: pass
S = Stage()
def crowd(me, seed=3):
    """Pelicans piled over the square; instances share one mesh."""
    e = empty('crowd'); r = random.Random(seed)
    for j in range(46):
        for i in range(17):
            x = -4.35+i*.54+(j%2)*.27+r.uniform(-.09,.09); y = -8.4+j*.42+r.uniform(-.08,.08)
            z = 1.25+.75*noise.noise(Vector((x*.35,y*.35,2)))+.5*abs(x)/4.3+r.uniform(-.08,.08)
            if y > 10.0 and abs(x-.9) < 1.8: z += 1.0
            o = D.objects.new('c', me); link(o, e, (x,y,z), (r.uniform(-.12,.12), r.uniform(-.12,.12), r.uniform(-.9,.9))); o.scale = (r.uniform(.92,1.08),)*3; o['z0'] = z; o['ph'] = r.uniform(0,6.28); o['yw'] = o.rotation_euler.z
    for x, y, z in ((.3,11.4,9.65),(1.3,11.2,9.65),(.9,12.6,9.65)): o = D.objects.new('c', me); link(o, e, (x,y,z), (0,0,r.uniform(-.4,.4))); o['z0'] = z; o['ph'] = r.uniform(0,6); o['yw'] = 0.
    return e
def fishy(): 
    e = empty('fishy'); m = mat('#7FB4D8', .15, .8, .25); ball((.34,.09,.16), (0,0,0), m, e); ball((.10,.05,.18), (.18,0,0), m, e); ball(.03, (-.11,-.04,.02), mat('#17131C'), e); return e
def counter():
    e = empty('counter', None, (0,0,0)); w = mat('#C98B5E', .4, .3); br = mat('#E9B949', .2, .5, .9)
    for x in (-.62,.62): cyl(.06, 1.7, (x,0,.85), mat('#8A5636'), e)
    rbox((1.75,.18,1.25), (0,0,1.75), w, .09, e); rbox((1.55,.1,1.05), (0,-.07,1.75), mat('#FFF3DF', .5, .2), .06, e)
    for x in (-.36,.36): rbox((.58,.08,.74), (x,-.12,1.70), mat('#3A2A5C', .25, .6), .07, e)
    S.dig = [empty('dg', e, (x,-.17,1.70)) for x in (-.36,.36)]; S.dt = [text('0', .66, mat('#FFFFFF', .35, .3, 0, .25), d, (0,0,0)) for d in S.dig]
    rbox((1.9,.3,.16), (0,-.02,2.42), mat('#FF8A5C'), .07, e); ball((.16,.12,.16), (0,-.05,2.56), br, e); return e
def setnum(n, k=0):
    """k: flip progress 0..1 after the change."""
    for i, c in enumerate(f'{n:02d}'):
        if S.dt[i].data.body != c: S.dt[i].data.body = c
        S.dig[i].rotation_euler.x = 0
    S.dig[1].rotation_euler.x = -(1-k)*1.4
def puff(name='puff'):
    e = empty(name); r = random.Random(5); e['b'] = 1
    for i in range(10): v = Vector((r.gauss(0,1),r.gauss(0,.6),r.gauss(0,1))).normalized()*.3; o = ball(.3, v, mat('#FFFFFF', .9, 0, 0, .5), e); o['v'] = list(v)
    return e
def puffpose(e, loc, t):
    on = 0 < t < .4; show(e, on); e.location = loc
    for o in e.children: v = Vector(o['v']); o.location = v*(.4+3*ss(t,0,.4)); o.scale = (.34*(1-ss(t,.08,.4))+.001,)*3
def make():
    sc = S.sc = setup(720, 1280, 6); S.sun, S.bg = lights(sc); S.cam = camera(sc); S.sc.cycles.adaptive_min_samples = 4; sc.cycles.adaptive_threshold = .08; sc.cycles.max_bounces = 3; sc.cycles.denoising_quality = 'FAST'; sc.render.use_motion_blur = False
    S.town = Town(); S.tob = tobin(); S.bex = bex(); S.pel = [Pelican() for _ in range(5)]; S.fish = [fishy(), fishy()]; S.cnt = counter(); S.puffs = [puff('p%d'%i) for i in range(3)]
    S.n1 = neighbor('#EDB48E', '#5B8DB8', '#8A6F5A', '#C9662E', 0); S.n2 = neighbor('#8A5A3C', '#FFD966', '#4F6D8F', '#2B1D1A', 1)
    S.bag = [empty('bag') for _ in range(2)]
    for b in S.bag: rbox((.34,.24,.42), (0,0,.21), mat('#D9B48A', .75, 0), .04, b)
    S.items = []; r = random.Random(2)
    for i in range(9):
        e = empty('it'); 
        if i % 3 == 0: ball((.10,.10,.62), (0,0,0), mat('#D99A4E', .5, .2), e, (0,1.5,0))
        else: ball(.17, (0,0,0), mat('#F2A65A' if i % 3 == 1 else '#E8604C', .3, .4), e); ball((.03,.03,.06), (0,0,.09), mat('#5FB56C'), e)
        e['v'] = [r.uniform(-1.5,1.5), r.uniform(-1.6,-.2), r.uniform(2.0,3.6)]; S.items.append(e)
    S.crowd = crowd(joined_pelican())
    S.actors = [S.tob.root, S.bex.root, S.n1.root, S.n2.root, S.cnt, S.crowd]+[p.root for p in S.pel]+S.fish+S.puffs+S.bag+S.items
def use(*o):
    for a in S.actors: show(a, a in o)
A0 = ((0,.12,0),(0,.12,0))
def drop(p, x, y, z, t, h, **k):
    """Fall onto z, land at t == h, squash and settle."""
    q = t-h; fall = max(-q,0)
    p.pose((x,y,z+fall*14+ (fall**2)*8), squash=.38*spring(q)+(-.12 if q < 0 else 0), flap=(1.2+.3*math.sin(t*50)) if q < 0 else .35*max(spring(q,2,5),0), blink=1 if 0 <= q < .12 else blink(t,2), **k)
def hat(crush, tilt=0): S.tob.hat.scale = (1+crush*.18, 1+crush*.18, 1-crush*.62); S.tob.hat.rotation_euler = (0,tilt,0)

def s1a(t,h,d,T):
    if t == 0: use(S.tob.root)
    hat(0); k = ss(t,0,h+.55); mv = k < 1
    S.tob.pose((lerp(-2.6,0,k),-2.2,0), lerp(1.25,0,ss(t,h+.2,h+.75)), walk=t*2.1 if mv else None, arms=A0); S.tob.face('flat', talk(T), .45, blink=blink(T,1))
    aim(S.cam, (0,-10.2+t*1.5,2.3-t*.4), (0,2,2.4-t*.35), 33)
def s1b(t,h,d,T):
    p = S.pel[0]
    if t == 0: use(S.tob.root, p.root)
    q = t-h; c = 0 if q < 0 else 1; hat(c*(.62+.3*spring(q))); sq = .10*max(spring(q),0)*c
    S.tob.pose((0,-2.2,0), 0, head=(sq*1.2,0,.05*math.sin(t*3)*(1-c)), arms=((.0+.5*(1-c)*ss(t,0,.3),.15,0),(.9*(1-c)*ss(t,.1,.4),.2,0)), squash=sq*.6)
    S.tob.face('flat', talk(T), .55 if q < 0 or q > .5 else 0, brow=1.2 if 0 < q < .5 else 0, look=(0,1 if .3 < q < .9 else 0), big=1.18 if 0 <= q < .4 else 1, blink=blink(T))
    drop(p, 0, -2.2, 1.56-sq*.4, t, h, yaw=.12, pouch=1+.25*spring(q,4,5) if q > 0 else 1, scale=.86)
    aim(S.cam, (0,-6.1+t*.12,1.62), (0,-2.2,1.62), 44, shake=.03*max(spring(q),0))
def s2a(t,h,d,T):
    p, r = S.pel[:2]
    if t == 0: use(S.tob.root, p.root, r.root)
    q = t-h; hat(.62); S.tob.pose((-.1,-2.2,0), 0, head=(0,0,.55*ss(q,.15,.4)*(1-ss(q,1.0,1.3))), arms=A0); S.tob.face('flat', talk(T), .55, look=(.7*ss(q,.1,.3)*(1-ss(q,1.,1.2)),-.4*ss(q,.1,.3)*(1-ss(q,1.,1.2))), blink=blink(T))
    p.pose((-.1,-2.2,1.56), .12, blink=blink(T,3), scale=.86); drop(r, 1.02, -2.35, 0, t, h, yaw=-.12)
    aim(S.cam, (.1,-8.6,1.55), (.2,-2,1.5), 40, shake=.05*max(spring(q),0))
def s2b(t,h,d,T):
    if t == 0: use(S.cnt); S.cnt.location = (0,-1.5,0); S.cnt.rotation_euler = (0,0,.12)
    q = t-h; setnum(1 if q < 0 else 2, ss(q,0,.13) if q >= 0 else 1); aim(S.cam, (.0,-5.9+t*.25,1.85), (0,-1.5,1.8), 44, shake=.02*max(spring(q),0))
def s3a(t,h,d,T):
    p, r = S.pel[:2]
    if t == 0: use(p.root, r.root)
    b = 1 if h+.1 < t < h+.24 or h+.42 < t < h+.54 else 0; b2 = 1 if h+.3 < t < h+.44 else 0
    p.pose((-.42,-2.4,0), .16, blink=b); r.pose((.42,-2.3,0), -.14, blink=b2, tilt=.22*ss(t,h,h+.25)); aim(S.cam, (0,-6.5+t*.4,.95), (0,-2.3,.68), 44)
def s3b(t,h,d,T):
    p, r = S.pel[:2]
    if t == 0: use(S.tob.root, p.root, r.root, *S.fish)
    hat(0); q = t-h; th = h-.38; w = ss(t,0,th)*(1-ss(t,th,th+.12)); S.tob.pose((-1.0,-2.2,0), .95, arms=((0,.12,0),(1.9*w*-1+1.7*ss(t,th,th+.12)*(1-ss(q,.2,.5)),.15,0)), lean=(.1*ss(t,th,th+.1),0,0)); S.tob.face('smile' if q > .3 else 'flat', talk(T), .5, blink=blink(T))
    pp = [(.22,-2.6,0),(1.12,-1.7,0)]
    for i, (z, f) in enumerate(zip((p,r), S.fish)):
        tt = q-i*.12; k = clamp((t-th-i*.12)/.38); on = 0 < k < 1; show(f, on); hd = Vector((-.62,-2.65,1.15)); en = Vector((pp[i][0]-.3,pp[i][1]-.32,.62)); f.location = hd.lerp(en, k)+Vector((0,0,1.0*4*k*(1-k)*.7)); f.rotation_euler = (0,t*14,0)
        g = tt-.0; z.pose(pp[i], -1.0, mouth=ss(tt,-.3,-.08)*(1-ss(tt,0,.07)), squash=.22*max(spring(g),0) if g > 0 else -.05*ss(tt,-.3,0), pouch=1+.7*max(spring(g,1.5,6),0)*(g > 0)); gone = tt > .30; show(z.root, not gone); puffpose(S.puffs[i], (pp[i][0],pp[i][1],.55), tt-.30)
    aim(S.cam, (.1,-8.8,1.6), (.05,-2.2,1.25), 43)
def s4a(t,h,d,T):
    if t == 0: use(S.n1.root, S.n2.root, *S.bag, *S.items)
    q = t-h; k = clamp(t/h); x = lerp(1.45,.36,k) if q < 0 else .36+.28*ss(q,0,.25); rec = max(spring(q,1.5,5),0) if q > 0 else 0; hold = ((1.3,.0,0),(1.3,.0,0)) if q < 0 else ((lerp(1.3,.9,ss(q,0,.2)),.9*ss(q,0,.12)*(1-ss(q,.6,1))+.1,0),)*2
    for i, (n, sx) in enumerate(((S.n1,-1),(S.n2,1))):
        n.pose((sx*x,-1.6+i*.05,0), -sx*math.pi/2*(1-.55*ss(q,.5,.9)), walk=t*2.2 if q < 0 else None, arms=hold, lean=(-.28*rec,0,0), squash=.08*rec); n.face('smile' if q < 0 else 'flat', .8 if 0 < q < .45 else 0, big=1.2 if 0 < q < .5 else 1, brow=1 if 0 < q < .5 else 0, look=(0,-.8*ss(q,.5,.7)), blink=blink(T,i))
        b = S.bag[i]
        if q < 0: b.location = (sx*(x-.50),-1.62+i*.05,.62+abs(math.cos(t*2.2*2*math.pi))*.04); b.rotation_euler = (0,0,0)
        else: f = min(q,.36); b.location = (sx*(x-.42+q*0), -1.95-.3*ss(q,0,.3), max(.62+.6*f-6.2*f*f, .14)); b.rotation_euler = (1.45*ss(q,0,.3),sx*.6*ss(q,0,.3),sx*.3)
    for e in S.items:
        show(e, q > 0); v = e['v']; f = max(q,0); z = .75+v[2]*f-4.9*f*f; g = min(f,.95)
        if z < .1: z = .1+abs(math.sin((f)*9))*.18*math.exp(-3.5*f)
        e.location = (v[0]*g, -1.8+v[1]*g, z); e.rotation_euler = (g*5*v[1],g*6*v[0],0)
    aim(S.cam, (0,-8.4+t*.28,1.65), (0,-1.6,1.35), 42, shake=.04*max(spring(q),0))
def s4b(t,h,d,T):
    if t == 0: use(S.n1.root, S.n2.root)
    q = t-h; k = ss(q,-.06,.16)*(1-ss(q,.55,.85))
    for i, (n, sx) in enumerate(((S.n1,-1),(S.n2,1))):
        n.pose((sx*.60,-1.6,.0), -sx*.30, head=(-.08*k,sx*.25*k,-sx*.45), arms=((.5*k,(1.15 if (i==0) else .45)*k+.1,0),(.5*k,(.45 if (i==0) else 1.15)*k+.1,0)), bob=.06*k); n.face('flat', talk(T)*(i == 0)*.9, brow=1.3*k, lid=.35, look=(-sx*.8,0), blink=blink(T,i))
    aim(S.cam, (0,-6.9+t*.15,1.6), (0,-1.6,1.3), 41)
def s5a(t,h,d,T):
    if t == 0: use(S.tob.root)
    hat(0); S.tob.pose((2.72,-2.15,0), -.22, lean=(-.04,.17,0), head=(-.05,-.10+.05*math.sin(t*5),0), arms=((1.15,-.45,0),(1.0,-.45,0)), legs=(.30,-.03)); S.tob.face('smile', 0, .72, blink=blink(T,1)); aim(S.cam, (1.7,-7.6+t*.35,1.5), (2.65,-2.1,1.35), 42)
def s5b(t,h,d,T):
    if t == 0: use(S.crowd, S.tob.root)
    for o in S.crowd.children: ph = o['ph']; o.location.z = o['z0']+.07*max(math.sin(T*9+ph),0); o.rotation_euler.z = o['yw']+.25*math.sin(T*2.2+ph)
    hat(.25); S.tob.pose((.0,-.4,1.75), 0, arms=((2.9,.35+.3*math.sin(T*16),0),(2.9,.35+.3*math.sin(T*16+2),0)), head=(-.15,0,.2*math.sin(T*9))); S.tob.face(open=.9, big=1.2, brow=1.2, tilt=.8); aim(S.cam, (.5-t*.25,-9.2+t*.5,9.6+t*.3), (.1,3.4,2.2), 36)
SHOTS = [('1a',1,'town',s1a),('1b',1,'sorry',s1b),('2a',2,'sorry',s2a),('2b',2,'count',s2b),('3a',3,'leave',s3a),('3b',3,'fish',s3b),('4a',4,'never',s4a),('4b',4,'happened',s4b),('5a',5,'great',s5a),('5b',5,'Tuesday',s5b)]
def sfx(P):
    h = {k: v[2] for k, v in P.items()}; c = {k: v[0] for k, v in P.items()}
    e = [('step', c['1a']+.12+i*.24, .8) for i in range(4)]+[('whistle', h['1b']-.42, 1),('thud', h['1b'], 1),('honk', h['1b']+.16, .8),('whistle', h['2a']-.24, .7),('thud', h['2a'], 1),('honk', h['2a']+.2, .7),('flip', h['2b'], 1)]
    e += [('flip', h['3a']+x, .15) for x in (.1,.3,.42)]+[('whoosh', h['3b']-.38, .5),('gulp', h['3b'], 1),('gulp', h['3b']+.12, .8),('pop', h['3b']+.3, 1),('pop', h['3b']+.42, .8)]
    e += [('step', c['4a']+i*.23, .7) for i in range(4)]+[('thud', h['4a'], .8),('rustle', h['4a']+.05, 1),('rustle', h['4a']+.4, .7),('whoosh', c['5b']-.1, .8)]
    return e+[('honk', c['5b']+.12+i*.13+.04*(i%3), .55) for i in range(9)]
def ducks(P): return [(P['1b'][2]-.1, .5, .35), (P['5a'][1]-.12, .15, .0), (P['5b'][0], 9, .25)]
def hud(P):
    """(time, count) steps for the corner counter; None hides it."""
    return [(0, None), (P['1b'][2], 1), (P['2a'][2], 2), (P['2b'][0], None), (P['3a'][0], 2), (P['3b'][2]+.3, 1), (P['3b'][2]+.42, 0), (P['5a'][0], None), (P['5b'][0], 82)]
