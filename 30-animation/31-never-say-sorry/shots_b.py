"""Lines 6-25. Same shot signature as shots_a: fn(t, h, d, T)."""
from shots_a import *
import shots_a as A
PI = math.pi; X = Vector((40,0,0))   # interior sets sit far from the square
KIT = Vector((80,0,0)); SHP = Vector((120,0,0))

def gilda():
    k = Kid('#F3D3C2', '#2F8F83', '#1F5F58', '#1C1A22', 1.42, width=.92, brow='#B9BDC8'); g = mat('#E9B949', .18, .6, .9); c = mat('#2F8F83', .35, .4); sv = mat('#C9CDD8', .3, .5)
    rbox((.60,.42,.72), (0,0,-.02), c, .08, k.body, taper=1.18); rbox((.05,.02,.62), (0,-.225,.02), mat('#237368'), .008, k.body)
    for z in (-.24,-.06,.12,.30,.46): cyl(.052, .03, (.0,-.232 if z < .2 else -.19,z), g, k.body, (PI/2,0,0), bev=.01)
    for sx in (-1,1): rbox((.20,.07,.16), (sx*.13,-.15,.58), mat('#237368'), .03, k.body, rot=(.3,sx*.5,0))
    for a in k.arms: rbox((.185,.20,.17), (0,0,-.33), mat('#1C1A22', .3, .5), .07, a); ball((.205,.215,.205), (0,0,-.45), mat('#1C1A22', .3, .5), a); rbox((.215,.235,.06), (0,0,-.235), g, .025, a)
    rbox((.68,.44,.34), (0,.09,.40), sv, .14, k.neck); rbox((.62,.12,.13), (0,-.235,.535), sv, .06, k.neck); rbox((.30,.26,.24), (0,.16,.66), sv, .08, k.neck)
    h = empty('till', k.neck, (.12,-.08,.62), (0,.16,0)); rbox((.30,.24,.13), (0,0,.05), g, .03, h); rbox((.26,.10,.13), (0,.06,.16), g, .03, h); rbox((.20,.02,.07), (0,.005,.165), mat('#FFF7E6'), .008, h)
    for i in range(3): ball(.045, (-.08+i*.08,-.10,.12), mat('#E8604C'), h)
    for sx in (-1,1): ball((.07,.11,.13), (sx*.335,-.02,.25), k.sk, k.neck); ball(.055, (sx*.345,-.04,.16), g, k.neck); show(k.cheeks[0 if sx < 0 else 1], True)
    k.lipst = rbox((.12,.02,.03), (0,-.004,-.125), mat('#C43D4B'), .012, k.f); show(k.lipst, False); return k
def martin(scale=.98):
    k = Kid('#F6CFB2', '#FFFFFF', '#5B8DB8', '#E8604C', scale, brow='#B4501F'); h = mat('#D9632A', .5, .2); r = random.Random(8)
    for z in (.10,.24,.38,.52): rbox((.612,.372,.07), (0,0,z), mat('#E8604C'), .03, k.body)
    rbox((.67,.44,.28), (0,.09,.42), h, .13, k.neck)
    for i in range(26): a = r.uniform(0,2*PI); q = r.uniform(.05,.30); ball(.17, (math.cos(a)*q*1.05, math.sin(a)*q*.9+.02, .60-q*.25), h, k.neck)
    for i in range(6): ball((.018,.01,.018), ((-1)**i*(.09+.035*(i//2)), -.004, -.045-.02*(i%3)), mat('#D08A62', .6, 0), k.f)
    for sx in (-1,1): ball((.07,.11,.13), (sx*.335,-.02,.25), k.sk, k.neck)
    return k
def teacher():
    k = Kid('#C98F6B', '#E0A93B', '#2B3A67', '#5A3A2A', 1.28, width=.9, brow='#8C8F9A'); h = mat('#9EA2AE', .45, .25); c = mat('#E0A93B', .6, .1)
    rbox((.60,.42,.58), (0,0,-.14), mat('#2B3A67', .5, .1), .08, k.body, taper=1.1); rbox((.20,.02,.42), (0,-.172,.34), mat('#FFF7E6'), .01, k.body)
    rbox((.68,.44,.34), (0,.09,.40), h, .14, k.neck); ball((.60,.26,.17), (.06,-.18,.545), h, k.neck, (0,.18,0))
    for sx in (-1,1): ball((.07,.11,.13), (sx*.335,-.02,.25), k.sk, k.neck)
    return k
def bus():
    e = empty('bus', None); b = mat('#F2A65A', .2, .7); w = mat('#FFF9EC', .3, .5); rbox((2.3,5.4,2.5), (0,0,1.75), b, .35, e); rbox((2.36,5.46,.5), (0,0,1.1), w, .2, e); rbox((2.0,5.0,.2), (0,0,3.05), w, .09, e)
    gl = mat('#8FD0EE', .05, 1)
    for i in range(3): rbox((.1,1.1,.85), (-1.14,-.55+i*1.35,2.2), gl, .05, e)
    rbox((.1,1.0,2.0), (-1.14,-1.95,1.55), mat('#5B6B8C', .2, .6), .05, e); rbox((1.9,.1,1.1), (0,-2.70,2.15), gl, .05, e)
    for sx in (-1,1): ball((.34,.14,.34), (sx*.75,-2.72,1.1), mat('#FFF1C2', .2, .6, 0, .6), e)
    for y in (-1.0,1.7):
        for sx in (-1,1): cyl(.46, .26, (sx*1.05,y,.46), mat('#2B2A33', .6, .2), e, (0,PI/2,0), bev=.07); cyl(.22, .28, (sx*1.06,y,.46), w, e, (0,PI/2,0), bev=.03)
    rbox((.4,.9,.14), (-1.3,-1.95,.35), mat('#5B6B8C'), .05, e); return e
def egg():
    e = empty('egg'); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=40, radius=1)
    for v in bm.verts: z = v.co.z; s_ = 1-.16*z; v.co = Vector((v.co.x*s_, v.co.y*s_, z*1.28))
    _obj = D.objects.new('eggm', finish(bm)); _obj.data.materials.append(mat('#F1DCBC', .28, .5)); link(_obj, e); S.eggm = _obj; r = random.Random(12)
    for i in range(46):
        th = r.uniform(0,2*PI); z = r.uniform(-.9,.95); q = math.sqrt(1-z*z)*(1-.16*z); n = Vector((math.cos(th)*q, math.sin(th)*q, z/1.28)).normalized(); s_ = r.uniform(.05,.14)
        o = ball((s_,s_,.012), (math.cos(th)*q, math.sin(th)*q, z*1.28), mat('#FFC29C', .4, .3), e); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = n.to_track_quat('Z','Y')
    return e
def surf(th, z):  # point on the unit egg
    q = math.sqrt(max(1-z*z,0))*(1-.16*z); return Vector((math.sin(th)*q*1.008, -math.cos(th)*q*1.008, z*1.285))
def crack(parent):
    r = random.Random(3); pts = [surf(.02, -.42)]; th, z = .02, -.42; segs = []
    for i in range(15): z += .055; th = .02+(.075 if i % 2 else -.075)*r.uniform(.6,1.2); q = surf(th, z); segs.append(tube([pts[-1], q], .010, mat('#5A3A2A', .7, 0), parent)); pts.append(q)
    for i, sx in ((4,1),(7,-1),(10,1)): a = pts[i]; segs.append(tube([a, surf(sx*.16, -.42+.055*i+.03), surf(sx*.24, -.42+.055*i+.10)], .008, mat('#5A3A2A', .7, 0), parent))
    return segs
def paperstack():
    out = []
    for i in range(22): e = empty('pp'); rbox((.30,.004,.40), (0,0,0), mat('#FFFFFF', .7, 0, 0, .15), .001, e, seg=1); [rbox((.20,.002,.015), (0,-.003,.10-j*.06), mat('#9DB4D0', .7, 0), .0005, e, seg=1) for j in range(4)]; out.append(e)
    return out
def room(o, w, d, h, wall, floor, skirting='#FFF9EC'):
    e = empty('room', None, o); rbox((w,d,.1), (0,d/2-3,-.05), mat(floor, .4, .3), .02, e); rbox((w,.2,h), (0,d-3,h/2), mat(wall, .7, .05), .03, e)
    for sx in (-1,1): rbox((.2,d,h), (sx*w/2,d/2-3,h/2), mat(wall, .7, .05), .03, e); rbox((.1,d,.22), (sx*(w/2-.13),d/2-3,.11), mat(skirting), .03, e)
    rbox((w,.1,.22), (0,d-3.13,.11), mat(skirting), .03, e); return e
def desk(loc):
    e = empty('desk', None, loc); rbox((.95,.62,.10), (0,0,.72), mat('#E2AE6E', .3, .5), .045, e); rbox((.82,.5,.16), (0,0,.60), mat('#C98B5E'), .04, e)
    for x in (-.38,.38):
        for y in (-.22,.22): rbox((.07,.07,.55), (x,y,.28), mat('#5B8DB8'), .03, e)
    return e
def classroom():
    e = room(X, 7.4, 9.5, 9.5, '#A9E3CB', '#E9C79A'); wh = mat('#FFF9EC')
    rbox((3.5,.12,1.7), (-.2,6.30,2.05), mat('#C98B5E'), .06, e); rbox((3.25,.1,1.45), (-.2,6.24,2.05), mat('#2F6B5C', .7, .05), .03, e)
    for y in (-.4,2.0,4.4):
        rbox((.16,1.5,1.9), (3.58,y,2.1), wh, .05, e); rbox((.12,1.3,1.7), (3.52,y,2.1), mat('#BFE9FF', .3, 0, 0, 1.6), .04, e); rbox((.16,.06,1.7), (3.48,y,2.1), wh, .02, e)
    S.desks = [desk(X+Vector((x,y,0))) for y in (.3,2.0,3.7) for x in (-2.1,0,2.1)]; [setattr(d, 'parent', None) for d in S.desks]
    S.clock = empty('clock', None, X+Vector((2.35,6.15,2.9))); cyl(.48, .14, (0,0,0), mat('#E8604C', .3, .5), S.clock, (PI/2,0,0), bev=.05); cyl(.40, .16, (0,-.01,0), wh, S.clock, (PI/2,0,0), bev=.02)
    for i in range(12): a = i*PI/6; ball((.05,.03,.05), (math.sin(a)*.33,-.10,math.cos(a)*.33), mat('#141B3C'), S.clock)
    rbox((.045,.03,.26), (.06,-.11,.10), mat('#141B3C'), .012, S.clock, rot=(0,.6,0)); rbox((.035,.03,.32), (-.05,-.12,.13), mat('#141B3C'), .012, S.clock, rot=(0,-.4,0)); return e
def radio():
    e = empty('radio'); c = mat('#FFF3DF', .22, .7); q = mat('#35B8B0', .22, .7); rbox((1.25,.55,.80), (0,0,.42), q, .16, e); rbox((1.08,.1,.62), (0,-.25,.43), c, .08, e)
    S.dial = cyl(.21, .08, (.26,-.31,.48), mat('#FFC04D', .3, .5, 0, 1.6), e, (PI/2,0,0), bev=.03); S.needle = rbox((.025,.03,.17), (.26,-.36,.48), mat('#E8604C'), .008, e)
    for i in range(5): rbox((.44,.04,.045), (-.26,-.31,.28+i*.085), mat('#C98B5E'), .02, e)
    S.knob = empty('knob', e, (.26,-.32,.20)); cyl(.075, .13, (0,0,0), mat('#E8604C', .25, .6), S.knob, (PI/2,0,0), bev=.03); tube([(.5,.1,.8),(.62,.1,1.5)], .018, mat('#C9CDD8', .2, .5, .9), e); ball(.06, (.62,.1,1.5), mat('#E8604C'), e)
    for sx in (-1,1): rbox((.18,.3,.08), (sx*.42,0,.02), mat('#8A5636'), .03, e)
    return e
def kitchen():
    # open back wall: the room looks out onto a painted street made of two facades
    e = empty('kitchen', None, KIT); w = mat('#FFE6B8', .7, .05); tq = mat('#4FBDB6', .3, .4); wh = mat('#FFF9EC')
    rbox((8,7,.1), (0,.5,-.05), mat('#E9C79A', .4, .3), .02, e); rbox((2.95,.16,1.6), (0,3,.8), w, .02, e); rbox((2.95,.16,4.3), (0,3,5.85), w, .02, e)
    for sx in (-1,1): rbox((2.6,.2,8), (sx*2.75,3,4), w, .02, e); rbox((.2,6.7,8), (sx*3.4,-.5,4), w, .02, e)
    for z in (1.62,3.72): rbox((3.0,.3,.14), (0,2.95,z), wh, .05, e)
    for x in (-1.45,0,1.45): rbox((.13,.3,2.2), (x,2.95,2.67), wh, .05, e)
    rbox((6.6,1.0,.95), (0,2.3,.47), tq, .06, e); rbox((6.7,1.1,.12), (0,2.28,1.0), mat('#FFF3DF', .2, .6), .05, e)
    for x in (-2.4,-1.2,0,1.2,2.4): rbox((1.0,.05,.7), (x,1.79,.5), mat('#63CFC8', .3, .4), .04, e); ball(.09, (x+.36,1.74,.68), mat('#E9B949', .2, .5, .9), e)
    for x in (-2.1,2.1): rbox((1.3,.6,.95), (x,2.65,3.0), tq, .07, e); rbox((1.1,.05,.75), (x,2.33,3.0), mat('#63CFC8', .3, .4), .04, e)
    S.kb = [building(KIT+Vector((-2.4,9,-.5)), 0, 3.8, 3, 5.2, '#FFB9C6', '#5B8DB8', '#4F9D8F', '#FFFFFF'), building(KIT+Vector((1.9,9.4,-.5)), 0, 3.9, 3, 6.0, '#FFE08A', '#E8604C', '#5B8DB8')]
    S.rad = radio(); S.rad.location = KIT+Vector((0,2.12,1.06)); return e
def coin(): e = empty('coin'); cyl(.10, .03, (0,0,0), mat('#F2C14E', .18, .6, .85), e, bev=.01); cyl(.065, .036, (0,0,0), mat('#E0A32E', .25, .5, .85), e, bev=.005); return e
def shop():
    e = room(SHP, 6.4, 8.0, 7.5, '#1F6F68', '#3B4A66', '#E9B949'); g = mat('#E9B949', .2, .5, .85); r = random.Random(6)
    rbox((3.6,.9,1.05), (0,1.0,.52), mat('#174F4A', .3, .5), .08, e); rbox((3.8,1.05,.12), (0,1.0,1.08), g, .05, e)
    for x in (-1.2,0,1.2): rbox((1.0,.06,.62), (x,.55,.52), mat('#2F8F83', .25, .6), .05, e)
    for x in (-2.2,2.2): cyl(.02, 1.3, (x,1.6,3.9), g, e, bev=0); cyl(.32, .30, (x,1.6,3.2), g, e, r2=.12, bev=.03); ball(.24, (x,1.6,3.05), mat('#FFE2A0', .3, .2, 0, 3), e)
    S.cal = []
    for j in range(5):
        for i in range(8):
            c = empty('cal', e, (-2.75+i*.785, 4.84, .75+j*.80)); rbox((.62,.05,.66), (0,0,0), mat('#FFF7E6', .6, .05), .03, c); rbox((.62,.055,.15), (0,-.004,.255), mat(('#E8604C','#E9B949','#5B8DB8')[(i+j)%3], .5, .1), .03, c); S.cal.append(c); text('0', .40, mat('#141B3C'), c, (0,-.035,-.07), depth=.006)
    S.rec = empty('rec', e, (0,2.6,2.55)); rbox((1.5,.1,1.5), (0,.03,0), mat('#2B2A33', .3, .5), .05, S.rec); rbox((1.34,.1,1.34), (0,.0,0), mat('#7A2E3A', .8, 0), .03, S.rec); cyl(.58, .05, (0,-.07,0), mat('#F2C14E', .15, .8, .95), S.rec, (PI/2,0,0), bev=.015)
    for q in (.30,.38,.46,.53): bpy.ops.mesh.primitive_torus_add(major_radius=q, minor_radius=.006, major_segments=64, minor_segments=6); o = bpy.context.object; o.data.materials.append(mat('#B98420', .2, .6, .9)); o.parent = S.rec; o.location = (0,-.097,0); o.rotation_euler = (PI/2,0,0)
    cyl(.21, .03, (0,-.095,0), mat('#2F8F83'), S.rec, (PI/2,0,0), bev=.01); f = empty('mini', S.rec, (0,-.12,-.01)); rbox((.20,.05,.19), (0,0,0), mat('#F3D3C2', .42, .15), .06, f); rbox((.22,.05,.08), (0,.0,.09), mat('#C9CDD8'), .03, f)
    for sx in (-1,1): ball((.025,.02,.035), (sx*.045,-.03,.01), mat('#17131C'), f); rbox((.05,.02,.02), (sx*.045,-.03,.03), mat('#F3D3C2', .42, .15), .006, f)
    tube([(-.04,-.03,-.04),(0,-.03,-.055),(.04,-.03,-.04)], .006, mat('#C43D4B'), f); rbox((1.6,.09,.10), (0,2.62,1.45), g, .03, e)
    S.sign = empty('sign', None, SHP+Vector((.78,.72,1.16))); cyl(.02, .9, (0,.05,.42), g, S.sign, bev=0); S.sf = empty('sf', S.sign, (0,0,.62)); rbox((1.15,.08,.72), (0,0,0), mat('#C98B5E'), .05, S.sf); rbox((1.02,.09,.60), (0,0,0), mat('#FFF7E6', .5, .1), .04, S.sf)
    text('1 fish', .22, mat('#141B3C'), S.sf, (0,-.055,.0), depth=.008); b = empty('bk', S.sf, (0,.055,0), (0,0,PI)); text('100', .36, mat('#E8604C'), b, (0,0,.09), depth=.01); text('coins', .20, mat('#141B3C'), b, (0,0,-.17), depth=.008)
    S.cush = empty('cush', None, SHP+Vector((-.75,.85,1.14))); rbox((.95,.7,.26), (0,0,.14), mat('#7B4FA3', .8, 0), .12, S.cush)
    for x in (-.45,.45):
        for y in (-.32,.32): ball(.10, (x,y,.12), g, S.cush); ball((.06,.06,.14), (x*1.1,y*1.1,.03), g, S.cush)
    f = fishy(); f.parent = S.cush; f.location = (0,-.02,.33); f.scale = (1.7,)*3; f.rotation_euler = (-.5,0,0); return e
def make():
    A.make(); S.gil = gilda(); S.mar = martin(); S.tch = teacher(); S.bak = baker(); S.busy = bus(); S.busy.location = (2.35,2.6,0); S.egg = egg(); S.crk = crack(S.egg); S.pap = paperstack()
    S.kids = [neighbor('#8A5A3C','#F2708A','#5B8DB8','#2B1D1A',1,.95), neighbor('#F3D3C2','#FFD966','#4F9D8F','#C9A24A',0,.95), neighbor('#C98F6B','#5B8DB8','#8A6F5A','#4A2F22',1,.95)]
    S.cls = classroom(); S.kit = kitchen(); S.shp = shop(); S.coins = [coin() for _ in range(26)]; S.pel += [Pelican() for _ in range(9)]; S.puffs += []
    S.eye = empty('hole', S.egg, surf(0,.10)); ball((.30,.10,.34), (0,.02,0), mat('#2A1420', .8, 0), S.eye); b = S.ball = empty('eyeb', S.eye, (0,-.02,0)); ball((.23,.10,.25), (0,0,0), mat('#FFFFFF', .2, .7, 0, .2), b); S.iris = ball((.13,.05,.14), (0,-.04,0), mat('#35B8B0', .1, .9), b); S.pup = ball((.075,.03,.085), (0,-.062,0), mat('#17131C', .1, .9), b); ball((.03,.02,.035), (.025,-.078,.03), mat('#FFFFFF', .2, 0, 0, 1), b); S.lid = ball((.27,.13,.20), (0,-.02,.12), mat('#FFC9A8', .4, .3), S.eye)
    S.shadow = empty('shade', None, (0,0,30)); ball((14,18,1), (0,0,0), mat('#6A5B8C', .6, 0), S.shadow)
    S.actors += [S.gil.root,S.mar.root,S.tch.root,S.bak.root,S.busy,S.egg,S.clock,S.sign,S.cush,S.shadow]+S.pap+[k.root for k in S.kids]+S.coins+[p.root for p in S.pel[5:]]+S.desks
    S.sets = {'cls':S.cls,'kit':S.kit,'shp':S.shp}; S.kitx = [S.rad]+S.kb
    # interior fill lights, off outdoors
    S.fill = []
    for o, k, pw, col in ((X,'cls',420,(1,.95,.88)),(KIT,'kit',120,(1,.92,.80)),(SHP,'shp',420,(.75,1,.95)),(SHP,'shp',170,(1,.80,.50))):
        l = D.lights.new('f', 'AREA'); l.energy = pw; l.size = 5; l.color = col; ob = D.objects.new('f', l); i = len(S.fill); link(ob, None, o+(Vector((-1.5,-3.5,4.4)) if i < 3 else Vector((3,-1,3.6)))); ob.rotation_euler = (Vector((0,2.5,1.2))-(ob.location-o)).to_track_quat('-Z','Y').to_euler(); S.fill.append((k, ob))
def scene(k='town', *o, teal=0):
    use(*o); S.desks[4].location = X+Vector((0,2,0)); S.desks[4].scale = (1,)*3; S.desks[4].rotation_euler = (0,0,0); S.clock.location = X+Vector((2.35,6.15,2.9)); S.clock.scale = (1,)*3
    for n, r in S.sets.items(): show(r, n == k)
    for r in S.kitx: show(r, k == 'kit')
    for n, l in S.fill: l.hide_render = n != k
    S.sun.data.energy = {'town':3.6,'cls':0,'kit':1.5,'shp':0}[k]; S.bg.inputs[1].default_value = {'town':.85,'cls':.55,'kit':.85,'shp':.30}[k]; S.sun.data.color = (1,.93,.82)
    if teal: S.sun.data.color = (.42,.95,.90); S.sun.data.energy = 2.4; S.bg.inputs[1].default_value = .55
def spn(k, held=True): show(k.held, held); show(k.back, not held)
def bexuse(held=False): spn(S.bex, held)
RAISE = lambda k: ((0,.15,0),(2.75*k,.42*k+.1,0))
def held(k):  # keep the spoon upright as the arm lifts
    S.bex.held.rotation_euler = (PI/2+ (2.75*k-PI/2 if k > .57 else 0)*1.0+ .0, 0, 0)

def s6a(t,h,d,T):
    b = S.bex
    if t == 0: scene('town', S.busy, b.root); bexuse()
    q = t-h; k = ss(t,0,h+.05); b.pose((lerp(1.45,.35,k),.55,lerp(.40,0,ss(t,h-.15,h+.05))+.22*math.sin(PI*clamp(k))), -PI/2*(1-ss(q,.02,.3)), arms=((0,.5*(1-ss(q,.1,.3))+.12,0),)*2, squash=.13*max(spring(q),0) if q > 0 else 0); b.face('smile', .5 if q > .2 else 0, brow=.6, blink=blink(T))
    aim(S.cam, (-.3,-3.6+t*.2,.42), (.55,1.0,1.55), 32)
def s6b(t,h,d,T):
    b = S.bex
    if t == 0: scene('town', b.root); bexuse()
    b.pose((-2.35,-2.35,0), -1.15, head=(.0+.28*ss(t,h,h+.2)*(1-ss(t,h+.45,h+.65)),0,0), lean=(.35*ss(t,h,h+.2)*(1-ss(t,h+.45,h+.65)),0,0), arms=((.1,.12,0),(2.6,.35+.35*math.sin(t*15),0))); b.face('smile', .55*(math.sin(t*17) > -.2), look=(0,.4), brow=.7, blink=blink(T))
    aim(S.cam, (-2.55+t*.1,-6.7,1.35), (-2.72,-2.2,1.45), 41)
def s7a(t,h,d,T):
    b = S.bex
    if t == 0: scene('town', b.root, S.bak.root); bexuse()
    x = lerp(1.9,-1.1,t/d); b.pose((x,.15,.10*abs(math.sin(t*2*PI*1.6))), -PI/2, walk=t*1.6, arms=A0, head=(0,.10*math.sin(t*10),0)); b.face('smile', brow=.6, lid=0, blink=blink(T)); S.bak.pose((-2.3,.35,0), .5, arms=((0,.12,0),(0,.12,0))); S.bak.face('smile', blink=blink(T,2))
    aim(S.cam, (x*.75-.1,-5.6,1.5), (x*.75-.35,.2,1.2), 40)
def s7b(t,h,d,T):
    b, k = S.bex, S.bak
    if t == 0: scene('town', b.root, k.root); bexuse()
    q = t-h; k.pose((-.30,-1.0,0), .9, arms=A0); f = ss(t,0,h); b.pose((lerp(.55,.02,f),-1.20,0), -PI/2, arms=A0, legs=(-.15,lerp(.2,.45,f)+.5*math.sin(PI*f))); b.legs[1].location.z += .11*f+.28*math.sin(PI*f)
    c = ss(q,-.03,.03)*(1-.25*max(spring(q),0)) if q > -.03 else 0; k.legs[0].children[1].scale = (1+.25*c,1+.25*c,1-.55*c)
    if t+1/30 >= d-.001: k.legs[0].children[1].scale = (1,1,1)
    aim(S.cam, (.35,-4.1,.62), (-.14,-1.2,.20), 52, shake=.02*max(spring(q),0)*(q > 0))
def s8a(t,h,d,T):
    b, p = S.bex, S.pel[0]
    if t == 0: scene('town', b.root, p.root); bexuse()
    q = t-h-.24; b.pose((-.25,-2.0,0), .1, head=(-.08*ss(t,0,.1),0,0), arms=((1.75*ss(t,0,.12),-.28,0),(1.75*ss(t,0,.12),-.28,0)), bob=.03*max(spring(t),0)); b.face(open=max(talk(T),.35), big=1.25, tilt=1, brow=1.1); drop(p, .82, -2.1, 0, t, h+.24, yaw=-.3)
    aim(S.cam, (0,-6.0+t*.2,1.35), (.12,-2.0,1.12), 42, shake=.03*max(spring(q),0))
def s8b(t,h,d,T):
    b, p, r = S.bex, S.pel[0], S.pel[1]
    if t == 0: scene('town', b.root, p.root, r.root); bexuse()
    q = t-h-.12; w = ss(t,h-.32,h-.12); b.pose((-.25,-2.0,0), lerp(.35,-.55,w), head=(-.05,.1*math.sin(t*4),0), arms=((1.75,-.28,0),(1.75,-.28,0))); b.face('frown', open=talk(T)*.9, big=1.2, tilt=1.1, brow=1); p.pose((.82,-2.1,0), -.3, blink=blink(T,1)); drop(r, -1.22, -1.9, 0, t, h+.12, yaw=.35)
    aim(S.cam, (.0,-6.1,1.35), (lerp(.55,-.42,w),-2.0,1.12), 41, shake=.03*max(spring(q),0))
def s9a(t,h,d,T):
    b = S.bex; P_ = S.pel[:4]
    if t == 0: scene('town', b.root, *[p.root for p in P_]); bexuse()
    k = ss(t,h-.15,h+.15)*(1-ss(t,h+.35,h+.6)); b.pose((.15,-3.0,0), PI, lean=(.75*k,0,0), head=(.2*k,0,0), arms=A0); b.face()
    for i, p in enumerate(P_): p.pose(((-1.05,-.35,.45,1.1)[i],(-1.1,-.7,-.9,-1.2)[i],0), 0+(i-1.5)*-.15, blink=blink(T,i), tilt=.15*math.sin(T*3+i))
    aim(S.cam, (.75,-6.1,1.9), (.05,-1.3,.85), 40)
def s9b(t,h,d,T):
    b = S.bex; P_ = S.pel[:6]
    if t == 0: scene('town', b.root, *[p.root for p in P_]); bexuse()
    k = .5+.5*math.sin(t*11); b.pose((0,-2.6,0), .0, lean=(.30*k,0,0), head=(.1*k,0,0), arms=((1.5,-.3,0),(1.5,-.3,0))); b.face('frown', .25+.5*(math.sin(t*22) > 0), tilt=1.1, brow=.8, big=1.1)
    for i, p in enumerate(P_): drop(p, (-1.0,1.0,-.45,.55,-1.35,1.45)[i], (-1.1,-1.0,.1,.0,.7,.8)[i], 0, t, .16+i*.19, yaw=(-.2 if i % 2 else .2))
    aim(S.cam, (0,-6.7+t*.25,1.55), (0,-2.0,1.2), 41)
RING = [(-1.9,-2.7),(-.95,-3.4),(1.0,-3.3),(1.9,-2.5),(-2.4,-1.0),(-1.3,-1.4),(1.35,-1.3),(2.4,-.9),(-1.9,.6),(-.5,.5),(.7,.6),(1.9,.7)]
def ring(T, n=12):
    for i, (x,y) in enumerate(RING[:n]): S.pel[i].pose((x,y,0), math.atan2(-x,2.0+y)*(.55 if y > -2 else .35)+.2*math.sin(T*1.3+i*2), blink=blink(T,i), tilt=.10*math.sin(T*3+i), flap=.4*max(math.sin(T*8+i*1.7),0)**6)
def s9c(t,h,d,T):
    if t == 0: scene('town', S.bex.root, S.tob.root, *[p.root for p in S.pel[:12]]); bexuse()
    hat(0); ring(T); S.bex.pose((.45,-1.9,0), 0, arms=((.8,-.2,0),(.8,-.2,0))); S.bex.face('frown', tilt=1); S.tob.pose((-.40,-1.9,0), 0, arms=A0, head=(0,0,.4*math.sin(t*2.5))); S.tob.face('flat', lid=.5, blink=blink(T)); aim(S.cam, (0,-9.6+t*.4,5.0), (0,-1.2,.75), 37)
def s10a(t,h,d,T):
    b = S.bex
    if t == 0: scene('town', b.root, S.pel[0].root, S.pel[1].root); bexuse()
    S.pel[0].pose((-1.0,-.8,0), .2, blink=blink(T,1)); S.pel[1].pose((1.0,-.6,0), -.2, blink=blink(T,2)); b.pose((0,-2.2,0), 0, head=(-.05,.10*ss(t,h,h+.2),0), arms=A0); b.face('smile', talk(T) if t > h+.45 else 0, brow=.5, blink=blink(T,2)); aim(S.cam, (0,-5.6+t*.35,1.42), (0,-2.2,1.33), 46)
def s10b(t,h,d,T):
    b = S.bex
    if t == 0: scene('town', b.root, S.tob.root); bexuse(True)
    k = ss(t,h-.4,h); hat(0); b.pose((.38,-2.2,0), .12, head=(-.08,0,-.1), arms=RAISE(k)); held(k); b.face('smile', talk(T), brow=.8, blink=blink(T,2)); S.tob.pose((-.58,-1.95,0), .3, head=(0,-.08*ss(t,h,h+.2),.35*ss(t,h,h+.2)), arms=A0); S.tob.face('flat', lid=.6, look=(.9*ss(t,h,h+.15),.5*ss(t,h,h+.15)), brow=.5*ss(t,h+.3,h+.4)); aim(S.cam, (0,-6.9,1.75), (.05,-2.1,1.55), 41)
def paper(t, base, spread, k=1):
    r = random.Random(9)
    for i, e in enumerate(S.pap): a = r.uniform(0,6.28); u = r.uniform(.3,1); v = r.uniform(.4,1.2); f = t*k; e.location = Vector(base)+Vector((math.cos(a)*u*spread*min(f*2.2,1.6)+ .8*f, math.sin(a)*u*spread*.6*min(f*2,1.4), v*1.5*min(f*2.6,1)-.25*f+.12*math.sin(f*5+i))); e.rotation_euler = (f*3*u+a, f*4*v, a+f*2)
def klass(T, n=9):
    for i, k in enumerate(S.kids): c = [(-1.55,1.0),(1.55,2.7),(-1.9,2.7)][i]; k.pose(X+Vector((c[0],c[1],.0)), 0, arms=((1.2,-.1,0),(1.2,-.1,0)))
def s11a(t,h,d,T):
    if t == 0: scene('cls', S.tch.root, S.clock, *S.pap, *S.desks, *[k.root for k in S.kids]); show(S.desks[1], False); show(S.desks[4], False); show(S.desks[7], False)
    q = t-h+.75; klass(T); w = ss(q,0,.3); S.tch.pose(X+Vector((-.1,4.75,0)), .0, arms=((lerp(1.2,2.5,w),lerp(-.2,.7,w),0),)*2, lean=(-.08*w,0,0)); S.tch.face('frown', .9*w, big=1+.2*w, tilt=w, brow=w)
    for k in S.kids: k.face('flat', big=1+.2*w, brow=w)
    paper(max(q,0), X+Vector((-.1,4.35,1.35)), 1.6); aim(S.cam, X+Vector((0,-3.4+t*.35,2.05)), X+Vector((0,4,1.35)), 33)
def s11b(t,h,d,T):
    P_ = S.pel[:6]
    if t == 0: scene('cls', S.tch.root, S.clock, *S.desks, *[p.root for p in P_])
    y = lerp(4.6,1.5,t/d); k = .5+.5*math.sin(t*13); S.tch.pose(X+Vector((1.05,y,0)), 0, lean=(.45*k,0,0), head=(.15*k,0,0), arms=((.9,-.2,0),(.9,-.2,0)), walk=t*2); S.tch.face('frown', .3+.5*(math.sin(t*25) > 0), tilt=1.1, brow=1)
    for i, p in enumerate(P_): c = [(0,3.7),(2.1,3.7),(0,2.0),(2.1,2.0),(0,.3),(2.1,.3)][i]; drop(p, X.x+c[0], c[1], .77, t, .08+i*.16, yaw=.1*(i%3-1), scale=.8)
    aim(S.cam, X+Vector((.9,-3.3,2.1)), X+Vector((1.0,2.4,1.25)), 36)
def s11c(t,h,d,T):
    if t == 0: scene('town', S.cnt); S.cnt.location = (0,-1.5,0); S.cnt.rotation_euler = (0,0,-.12)
    n = int(lerp(12,42,ss(t,0,h))); setnum(n, 1 if t > h else (t*12)%1); aim(S.cam, (0,-5.9+t*.3,1.85), (0,-1.5,1.8), 44, shake=.015*(t < h))
def beakshot(t,h, what, loc, yaw=0): pass
def s12a(t,h,d,T):
    p = S.pel[0]; k = S.desks[4]
    if t == 0: scene('cls', p.root, *S.desks, S.pel[1].root, S.pel[2].root); show(S.desks[1], False)
    q = t-h; g = ss(t,h-.30,h); b = X+Vector((-.62,2.0,0)); p.pose(b+Vector((0,-.05,0)), PI/2, mouth=1.5*ss(t,.1,h-.28)*(1-ss(t,h-.03,h+.05)), pouch=1+1.3*ss(q,-.05,.03)*(1-.25*ss(q,.1,.5)), squash=.14*max(spring(q),0)*(q > 0), scale=1.75)
    k.location = (X+Vector((0,2,0))).lerp(b+Vector((.75,0,.72)), g); k.scale = (1-.93*g,)*3; k.rotation_euler = (0,-1.1*g,0); show(k, q < .02); S.pel[1].pose(X+Vector((-2.1,3.7,.77)), .2, blink=blink(T,1)); S.pel[2].pose(X+Vector((2.1,3.7,.77)), -.2, blink=blink(T,2)); aim(S.cam, X+Vector((-.1,-2.6,1.5)), X+Vector((-.1,2,1.0)), 38, shake=.06*max(spring(q),0)*(q > 0))
    if t+1/30 >= d-.001: k.location = X+Vector((0,2,0)); k.scale = (1,)*3; k.rotation_euler = (0,0,0)
def s12b(t,h,d,T):
    p = S.pel[0]; c = S.clock; o = X+Vector((2.35,6.15,2.9))
    if t == 0: scene('cls', p.root, c, *S.desks); [setattr(S.desks[4], a, v) for a, v in (('location',X+Vector((0,2,0))),('scale',(1,1,1)),('rotation_euler',(0,0,0)))]
    q = t-h; g = ss(t,h-.2,h); b = X+Vector((1.35,5.75,2.15)); p.pose(b, PI/2, mouth=1.5*ss(t,0,h-.18)*(1-ss(t,h-.03,h+.05)), flap=1.0+.5*math.sin(t*40), pouch=1+.9*ss(q,-.05,.03), squash=.12*max(spring(q),0)*(q > 0), scale=1.3); c.location = o.lerp(b+Vector((.75,-.05,.72)), g); c.scale = (1-.8*g,)*3; show(c, q < .02); aim(S.cam, X+Vector((1.3,1.6,2.4)), X+Vector((1.75,6,2.65)), 40, shake=.05*max(spring(q),0)*(q > 0))
def s12c(t,h,d,T):
    p, m = S.pel[0], S.mar; c = S.clock
    if t == 0: scene('cls', p.root, m.root, *S.desks); show(S.desks[1], False); c.location = X+Vector((2.35,6.15,2.9)); c.scale = (1,)*3
    q = t-h; p.pose(X+Vector((-.75,.5,0)), .95, mouth=1.25, pouch=2.1, blink=blink(T,1), scale=2.1, squash=.07*max(spring(q),0)*(q > 0)); up = ss(t,h-.25,h+.03); m.pose(X+Vector((.16,-.16,lerp(-.35,.72,up)+.03*max(spring(q),0)*(q > 0))), .1, arms=((.2,.2,0),(2.75,.45+.30*math.sin(t*13)*(q > 0),0)), head=(0,.10*math.sin(t*6),0)); [show(l, False) for l in m.legs]; m.face('smile', .55 if .1 < q < .6 else 0, brow=.6, blink=blink(T,3)); aim(S.cam, X+Vector((0,-5.9+t*.3,1.9)), X+Vector((-.1,.2,1.55)), 40)
def s13a(t,h,d,T):
    if t == 0: scene('cls', S.clock, *S.desks, *[k.root for k in S.kids], *[p.root for p in S.pel[:9]]); show(S.desks[1], False)
    for i, k in enumerate(S.kids): c = [(-2.1,2.0),(0,3.7),(2.1,2.0)][i]; k.pose(X+Vector((c[0]*.62 if i != 1 else 0,c[1],.77+.06*abs(math.sin(T*9+i)))), (.3,0,-.3)[i], arms=((2.6,.3+.25*math.sin(T*18+i),0),(2.6,.3+.25*math.sin(T*18+i+1),0))); k.face(open=.95, big=1.25, tilt=1, brow=1)
    for i, p in enumerate(S.pel[:9]): c = [(-1.0,.4),(1.0,.5),(-.1,1.1),(-1.1,2.9),(1.1,2.8),(-2.4,3.6),(2.4,3.7),(-.6,4.8),(.9,4.9)][i]; p.pose(X+Vector((c[0],c[1],.10*max(math.sin(T*10+i*2),0))), .5*math.sin(T*2+i), flap=.6*abs(math.sin(T*12+i)), blink=blink(T,i))
    S.desks[7].location = X+Vector((0,3.7,0)); aim(S.cam, X+Vector((0,-3.6+t*.3,2.15)), X+Vector((0,3,1.45)), 34)
def s13b(t,h,d,T):
    b = S.bex
    if t == 0: scene('cls', b.root, S.desks[4], S.clock, S.pel[0].root, S.pel[1].root, S.pel[2].root); bexuse(True)
    k = ss(t,h-.35,h); b.pose(X+Vector((0,1.9,.77)), 0, head=(-.10,0,0), arms=((.0,.55,.0),(2.75*k,.42*k+.1,0)), bob=.03*max(spring(t-h),0)*(t > h)); held(k); b.face('smile', talk(T), brow=.8, blink=blink(T,1))
    for i, p in enumerate(S.pel[:3]): p.pose(X+Vector(((-1.05,1.15,-1.5)[i],(1.2,1.4,3.6)[i],0)), (.3,-.3,.2)[i], blink=blink(T,i), flap=.7*abs(math.sin(T*11+i)))
    aim(S.cam, X+Vector((.1,-2.2,.75)), X+Vector((.05,1.9,1.88)), 36)
def bpm(t): return math.sin(t*2*PI*2.1)
def s14a(t,h,d,T):
    if t == 0: scene('kit'); S.knob.location = (.26,-.32,.20); show(S.knob, True)
    q = t-h; r = S.rad; r.location = KIT+Vector((0,2.12,1.06)); r.scale = (1,1,1+.035*max(bpm(t),0)*(q > -.1)); S.needle.rotation_euler = (0,.7*math.sin(t*5),0); aim(S.cam, KIT+Vector((-.1,-1.2+t*.35,1.75)), KIT+Vector((0,2.1,1.55)), 44)
def s14b(t,h,d,T):
    k = S.tob
    if t == 0: scene('kit', k.root)
    hat(0); w = ss(t,h-.3,h+.1); S.rad.scale = (1,1,1+.035*max(bpm(t),0)); k.pose(KIT+Vector((lerp(-1.6,-.62,w),lerp(.2,.95,w),0)), PI*.80, lean=(.32*w,0,0), arms=((1.7*w,.1,0),(1.95*w,.0,0)), legs=(.5*w,-.6*w)); k.face(open=.8, big=1.2, brow=1, tilt=.6); aim(S.cam, KIT+Vector((1.5,-3.3,1.9)), KIT+Vector((-.25,1.6,1.35)), 38)
def s14c(t,h,d,T):
    k = S.tob
    if t == 0: scene('kit', k.root)
    hat(0); q = t-h; kx = Vector((.26,-.32,.20)); k.pose(KIT+Vector((-.62,.92,0)), .42, lean=(0,0,0), head=(.05*ss(q,0,.2),0,-.25), arms=((.0,.12,0),(1.75,-.05,0))); k.face('flat', open=0 if q < 0 else .5*(q < .35), big=1 if q < 0 else 1.15, look=(.9,-.3) if q < .3 else (0,0), brow=1 if q > 0 else 0, lid=0 if q < .4 else .5); up = ss(q,0,.15); S.knob.location = kx.lerp(Vector((.12,-1.05,.12)), up); S.rad.scale = (1,1,1+.035*max(bpm(t),0)); aim(S.cam, KIT+Vector((.35,-2.9,1.75)), KIT+Vector((-.18,1.4,1.45)), 42, shake=.02*max(spring(q),0)*(q > 0))
def s14d(t,h,d,T):
    P_ = S.pel[:14]
    if t == 0: scene('kit', S.tob.root, *[p.root for p in P_]); S.knob.location = (.26,-.32,.20); show(S.knob, False)
    hat(0); r = random.Random(5)
    for i, p in enumerate(P_):
        x = r.uniform(-1.6,1.6); y = r.uniform(4.0,6.6); ht = .1+i*.115; q = t-ht; z = -.2+(.55 if i > 6 else 0)
        if q < 0: p.pose(KIT+Vector((x,y,z+max(-q,0)*13)), r.uniform(-.5,.5), flap=1.2+.4*math.sin(T*45+i), squash=-.1)
        else: p.pose(KIT+Vector((x,y,z+.9*(i%3 == 0)+.7)), r.uniform(-.5,.5), squash=.3*max(spring(q),0), blink=blink(T,i))
    S.tob.pose(KIT+Vector((-.72,.9,0)), PI-.25, arms=((.0,.15,0),(0,.15,0)), head=(-.12,0,.3*math.sin(t*3))); S.tob.face(); S.rad.scale = (1,1,1+.035*max(bpm(t),0)); aim(S.cam, KIT+Vector((.2,-3.6+t*.3,2.2)), KIT+Vector((.0,3,2.15)), 36)
def bobcrowd(T, k=1):
    for o in S.crowd.children: ph = o['ph']; o.location.z = o['z0']+.05*k*max(math.sin(T*6+ph),0); o.rotation_euler.z = o['yw']+.2*k*math.sin(T*2.2+ph)
def s15a(t,h,d,T):
    if t == 0: scene('town', S.crowd, S.tob.root)
    bobcrowd(T); hat(.3); S.tob.pose((0,-.4,1.35), 0, arms=((.0,.9,0),(0,.9,0)), head=(0,0,.5*math.sin(t*2))); S.tob.face('flat', lid=.6); aim(S.cam, (.4-t*.2,-10.2+t*1.0,10.2-t*.5), (.1,3.4,2.2), 36)
def s15b(t,h,d,T):
    if t == 0: scene('town', S.crowd)
    k = ss(t,h-.12,h+.05); fz = Vector((0,-7.6,3.6))
    for o in S.crowd.children: o.location.z = o['z0']+.05*max(math.sin(T*6+o['ph']),0)*(1-k); a = math.atan2(o.location.x-fz.x, -(fz.y-o.location.y)); tg = -math.atan2(o.location.x, max(o.location.y+7.6,.3))*1.0; o.rotation_euler.z = lerp(o['yw']+1.9*(1 if o['ph'] > 3 else -1), tg, k)
    aim(S.cam, (0,-7.4+t*.25,3.3), (0,-3.2,1.75), 40)
SHOPX = Vector((.9,10.6,0))
def s16a(t,h,d,T):
    g = S.gil
    if t == 0: scene('town', g.root)
    g.pose(SHOPX+Vector((-.1,-1.2,0)), .0, arms=((.25,-.05,0),(.25,-.05,0))); g.face('smile', lid=.75); z = lerp(.75,1.95,ss(t,0,h+.35)); aim(S.cam, SHOPX+Vector((-.1,-4.6,z-.35)), SHOPX+Vector((-.1,-1.2,z)), 48)
def s16b(t,h,d,T):
    g = S.gil
    if t == 0: scene('town', g.root)
    if t >= h-.02 and S.bg.inputs[1].default_value > .6: scene('town', g.root, teal=1)
    q = t-h; g.pose(SHOPX+Vector((-.1,-1.2,0)), 0, head=(.0,.08*ss(q,.1,.5),0), arms=((.0,lerp(.1,.75,ss(q,0,.3)),0),)*2); g.face('smile', lid=.75, brow=-.4, tilt=-.6); aim(S.cam, SHOPX+Vector((.3,-7.6+t*.5,1.0)), SHOPX+Vector((-.05,0,2.5)), 36, shake=.03*max(spring(q),0)*(q > 0))
def s16c(t,h,d,T):
    if t == 0: scene('town', S.gil.root, teal=1)
    f = [c for c in S.town.fish.children if c.name.startswith('fs')][0]; f.rotation_euler = (0,.16*math.sin(t*4.5),0); S.gil.pose(SHOPX+Vector((-.1,-1.2,0)), 0, arms=A0); S.gil.face('smile', lid=.75); aim(S.cam, SHOPX+Vector((-.9,-4.6,2.5)), SHOPX+Vector((.05,-.3,3.1)), 42)
def s17a(t,h,d,T):
    if t == 0: scene('shp', S.cush, S.gil.root); 
    S.gil.pose(SHP+Vector((-.66,2.0,0)), 0, arms=((.5,.0,0),(.5,.0,0))); S.gil.face('smile', lid=.75); aim(S.cam, SHP+Vector((-.80+t*.15,-2.3,1.95)), SHP+Vector((-.72,.9,1.62)), 46)
def s17b(t,h,d,T):
    g = S.gil
    if t == 0: scene('shp', S.sign, g.root, *S.coins)
    q = t-h; S.sf.rotation_euler = (0,0,PI*ss(q,-.14,.06)+.08*spring(q,3,5)*(q > .06)); g.pose(SHP+Vector((-.15,2.0,0)), -.15, arms=((.4,0,0),(1.5*ss(t,0,h-.1)*(1-ss(q,.1,.3)),.1,0))); g.face('smile', lid=.75); r = random.Random(4)
    for i, c in enumerate(S.coins): u = q-i*.012; on = u > 0; show(c, on); vx, vy, vz = r.uniform(-1.3,1.0), r.uniform(-1.1,-.1), r.uniform(1.8,3.4); f = max(u,0); z = .05+vz*f-5*f*f; c.location = SHP+Vector((.75+vx*f, .30+vy*f, 1.16+(z if z > 0 else abs(math.sin(f*10))*.10*math.exp(-3*f)))); c.rotation_euler = (f*9*vx, f*8, i) if z > 0 else (0,0,i)
    aim(S.cam, SHP+Vector((.30,-3.3+t*.2,1.95)), SHP+Vector((.34,1.2,1.85)), 40)
def s18(t,h,d,T):
    g = S.gil
    if t == 0: scene('shp', g.root)
    k = ss(t,h-.45,h); g.pose(SHP+Vector((lerp(-.2,-1.2,k),1.75,0)), .1*k, head=(0,-.12*k,0), arms=((.0,.12,0),(.0,lerp(.12,1.15,k),0))); g.face('smile', lid=.75, look=(.8*k,.4*k), brow=.4*k); aim(S.cam, SHP+Vector((-.38,-3.1+t*.3,2.1)), SHP+Vector((-.38,2.4,2.2)), 38)
def s19a(t,h,d,T):
    if t == 0: scene('shp'); show(S.rec, False)
    aim(S.cam, SHP+Vector((lerp(-1.7,1.2,ss(t,0,d*1.1)),1.55,2.5)), SHP+Vector((lerp(-1.5,1.4,ss(t,0,d*1.1)),4.8,2.45)), 34)
def s19b(t,h,d,T):
    if t == 0: scene('shp'); show(S.rec, False)
    aim(S.cam, SHP+Vector((-.395,3.3-t*.75,2.35)), SHP+Vector((-.395,4.8,2.33)), 40)
def lane(T, part=1):
    for i, p in enumerate(S.pel[:12]): sx = -1 if i % 2 else 1; y = -4.6+(i//2)*1.35; p.pose((sx*lerp(.55,1.25+.12*(i%3),part),y,0), -sx*.9*part, blink=blink(T,i), tilt=.08*math.sin(T*3+i))
def s20a(t,h,d,T):
    b = S.bex; g = S.gil
    if t == 0: scene('town', b.root, g.root, *[p.root for p in S.pel[:12]], teal=1); bexuse()
    lane(T, ss(t,0,h+.1)); b.pose((0,lerp(-5.4,-3.2,t/d),0), PI, walk=t*2.2, arms=A0); b.face(); g.pose((.0,3.6,0), 0, arms=((.0,.6,0),(0,.6,0))); g.face('smile', lid=.75, tilt=-.5); aim(S.cam, (.55,-9.3+t*.7,2.0), (0,0,1.55), 38)
def duo(yb=0): return (-.62,-2.2,0), (.55,-2.0,0)
def s20b(t,h,d,T):
    b, g = S.bex, S.gil; q = t-h
    if t == 0: scene('town', b.root, g.root, teal=1); bexuse()
    pb, pg = duo(); w = ss(t,h-.25,h); b.pose(pb, 1.05, arms=((.0,.12,0),(2.05*w,-.30*w,0)), head=(-.22*w,0,0), bob=.05*w); b.face('smile', .22+.15*math.sin(t*25) if q > .25 else 0, brow=.4, blink=blink(T)); g.pose(pg, -.95, head=(.20,0,0), arms=A0); g.face('flat', lid=.6, look=(-.4,-.5), blink=blink(T,2)); aim(S.cam, (0,-7.3+t*.3,1.75), (0,-2.1,1.5), 42)
def s21(t,h,d,T):
    g = S.gil; q = t-h
    if t == 0: scene('town', g.root, teal=1)
    w = ss(t,.1,.6); f = ss(q,.55,.85); g.pose((0,-2.0,0), .30*w*(1-f), lean=(.16*w*(1-f),0,0), head=(.10*w*(1-f),.18*w*(1-f),0), arms=((.0,.12,0),(2.35*w*(1-ss(q,.7,1.0)),-.42*w,0))); g.face('smile' if t < h-.3 else ('flat' if q < .6 else 'frown'), talk(T)*(q > -.05), lid=.6*(1-f), big=1+.38*f, brow=.5*w+f, tilt=1.1*f); aim(S.cam, (.05,-5.3+t*.22,2.0), (.03,-2.0,1.95), 50)
def s22a(t,h,d,T):
    b = S.bex
    if t == 0: scene('town', b.root); bexuse()
    k = ss(t,h-.1,h+.12); b.pose((0,-2.2,0), .1, head=(.10*k,.12*k,0), arms=A0); b.face('smile', talk(T) if t > h+.4 else 0, lid=.55*k, brow=-.2, tilt=-.7*k); aim(S.cam, (0,-5.1+t*.4,1.38), (0,-2.2,1.33), 48)
def s22b(t,h,d,T):
    b, g = S.bex, S.gil
    if t == 0: scene('town', b.root, g.root); bexuse(True)
    k = ss(t,h-.35,h); b.pose((-.55,-2.3,0), .1, head=(-.05,0,0), arms=RAISE(k)); held(k); b.face('smile', talk(T), brow=.8); g.pose((.66,-1.5,0), -.35, head=(-.05,0,0), arms=((1.7,-.35,0),(1.7,-.35,0))); g.face('frown', .5*ss(t,h,h+.1), big=1.35, tilt=1.1, brow=1); aim(S.cam, (0,-7.3,1.9), (.05,-2.0,1.75), 40, shake=.02*max(spring(t-h),0)*(t > h))
def dim(k): S.sun.data.energy = lerp(3.6,.55,k); S.bg.inputs[1].default_value = lerp(.85,.34,k); S.sun.data.color = (lerp(1,.62,k),lerp(.93,.60,k),lerp(.82,1,k))
def s23a(t,h,d,T):
    if t == 0: scene('town', S.shadow)
    k = ss(t,.15,h+.25); S.shadow.location = (2,lerp(66,24,k),lerp(38,36,k)); dim(k*.9); aim(S.cam, (0,-3.0,1.0), (.3,3.2,6.6), 26)
def s23b(t,h,d,T):
    if t == 0: scene('town', S.cnt); S.cnt.location = (0,-1.5,0); S.cnt.rotation_euler = (0,0,.10); dim(.75)
    q = t-h
    if q < .22: setnum(random.Random(int(t*15)).randint(10,99), 1)
    else:
        for x in S.dt: x.data.body = '?'
        for x in S.dig: x.rotation_euler.x = -.6*max(spring(q-.22),0)
    aim(S.cam, (0,-5.8+t*.25,1.85), (0,-1.5,1.8), 44, shake=.03*(q < .22))
def s23c(t,h,d,T):
    if t == 0: scene('town', S.tob.root, S.bex.root, S.gil.root, S.mar.root, S.pel[0].root, S.pel[1].root); bexuse(); [show(l, False) for l in S.mar.legs]
    dim(lerp(.75,1,t/d)); u = ss(t,.05,.35); hat(0); S.tob.pose((-1.15,-2.2,0), .1, head=(-.42*u,0,0), arms=A0); S.tob.face(open=.6*u, big=1.15); S.bex.pose((.18,-2.5,0), 0, head=(-.42*u,0,0), arms=A0); S.bex.face('smile', .5*u, big=1.1); S.gil.pose((1.15,-1.5,0), -.1, head=(-.40*u,0,0), arms=((1.6,-.3,0),(1.6,-.3,0))); S.gil.face('frown', .8*u, big=1.3, tilt=1, brow=1)
    p = S.pel[0]; p.pose((-.52,.5,.0), .0, mouth=1.25, pouch=2.1, scale=1.7); S.mar.pose((-.50,-.40,.62), 0, head=(-.4*u,0,0), arms=((0,.2,0),(2.75,.3+.3*math.sin(t*9),0))); S.mar.face('smile', .5*u); S.pel[1].pose((1.75,-2.9,0), -.3, tilt=.2); aim(S.cam, (0,-9.0+t*.3,2.9), (.0,-2,1.5), 39)
EGG = Vector((.9,8.6,0))
def s24a(t,h,d,T):
    g = S.gil; q = t-h
    if t == 0: scene('town', S.egg, g.root); dim(.9); [show(s_, False) for s_ in S.crk]; show(S.eye, False)
    aw = [c for c in S.town.fish.children if c.name.startswith('aw')][0]; k = 1 if q > 0 else 0; dim(lerp(.9,0,ss(q,0,.6))); sq = .16*spring(q,2.4,5)*k; f = max(-q,0); S.egg.location = EGG+Vector((0,0,2.95*(1-sq)+f*20+f*f*16)); S.egg.scale = (2.3*(1+sq*.5),2.3*(1+sq*.5),2.3*(1-sq)); S.egg.rotation_euler = (0,0,.25); aw.rotation_euler.x = .42+.75*k; x = ss(q,.25,.7); g.pose((lerp(4.4,2.2,x),3.4,0), lerp(-1.1,.1,x), walk=t*3 if 0 < x < 1 else None, arms=((1.6,.4,0),(1.6,.4,0))); g.face(open=.9*(q > 0), big=1.3, tilt=1, brow=1); show(g.root, q > .2); aim(S.cam, (.4,-6.2+t*.3,2.1), (.75,6.5,3.3), 33, shake=.28*max(spring(q,5,4),0)*k)
def eggclose(): S.egg.location = (.55,0,2.65); S.egg.scale = (2.1,)*3; S.egg.rotation_euler = (0,0,0); [setattr(a, 'rotation_euler', (1.17,0,0)) for a in S.town.fish.children if a.name.startswith('aw')]
def s24b(t,h,d,T):
    b = S.bex; q = t-h
    if t == 0: scene('town', S.egg, b.root); bexuse(True); show(S.eye, False); eggclose()
    n = [h, h+.28, h+.56]; tap = sum(math.exp(-((t-x)/.07)**2) for x in n); k = .62+.18*(1-tap); b.pose((1.45,-2.75,0), -2.15, head=(-.1,0,0), arms=((.0,.12,0),(1.5+.45*(1-tap),.1,0))); S.bex.held.rotation_euler = (PI*.72,0,0); b.face('smile'); g = clamp((t-h-.02)/.62); m = len(S.crk)
    for i, s_ in enumerate(S.crk): show(s_, i/m < g and q > 0)
    S.egg.rotation_euler = (0,.012*sum(max(spring(t-x,6,9),0) for x in n if t > x),0); aim(S.cam, (.75,-8.8+t*.25,1.9), (.62,-1.8,1.9), 40)
def s25a(t,h,d,T):
    b, k = S.bex, S.tob
    if t == 0: scene('town', S.egg, b.root, k.root); bexuse(); [show(s_, True) for s_ in S.crk]; show(S.eye, False); eggclose()
    hat(0); w = ss(t,.1,h); wob = math.sin(t*34)*.012*(t > h-.1); S.egg.rotation_euler = (0,wob,0); b.pose((1.42,-3.0,0), -2.2, lean=(.24*w,0,0), arms=A0); b.face('smile'); k.pose((-.42,-3.1,0), 2.3, lean=(.24*w,0,0), arms=A0); k.face('flat', brow=1); aim(S.cam, (.4,-9.3+t*.7,2.0), (.44,-1.8,2.0), 40)
def s25b(t,h,d,T):
    if t == 0: scene('town', S.egg); [show(s_, True) for s_ in S.crk]; show(S.eye, True); eggclose()
    q = t-h; op = ss(t,.05,h-.12); bl = clamp(1.5-abs(t-h-.24)/.055); o = op*(1-bl); S.lid.location.z = lerp(.0,.17,o); S.lid.scale = (.27,lerp(.25,.15,o),lerp(.32,.12,o)); S.ball.location.x = .028*math.sin(t*3.4); S.egg.rotation_euler = (0,.01*math.sin(t*30)*(q > 0)*math.exp(-3*max(q,0)),0); aim(S.cam, (.55,-5.0+t*.25,2.95), (.55,-2.0,2.92), 60)
SB = [('6a',6,'Bex',s6a),('6b',6,'politest',s6b),('7a',7,'did',s7a),('7b',7,'foot',s7b),('8a',8,'Sorry',s8a),('8b',8,'sorry',s8b),('9a',9,'apologized',s9a),('9b',9,'pelicans',s9b),('9c',9,'twelve',s9c),('10a',10,'smiled',s10a),('10b',10,'spoon',s10b),('11a',11,'tests',s11a),('11b',11,'apologized',s11b),('11c',11,'thirty',s11c),('12a',12,'desks',s12a),('12b',12,'clock',s12b),('12c',12,'Martin',s12c),('13a',13,'panic',s13a),('13b',13,'spoon',s13b),('14a',14,'song',s14a),('14b',14,'radio',s14b),('14c',14,'chorus',s14c),('14d',14,'Forty',s14d),('15a',15,'town',s15a),('15b',15,'beaks',s15b),('16a',16,'person',s16a),('16b',16,'Gilda',s16b),('16c',16,'fish',s16c),('17a',17,'fish',s17a),('17b',17,'hundred',s17b),('18',18,'song',s18),('19a',19,'forty',s19a),('19b',19,'never',s19b),('20a',20,'walked',s20a),('20b',20,'whispered',s20b),('21',21,'Sorry',s21),('22a',22,'grinned',s22a),('22b',22,'spoon',s22b),('23a',23,'sky',s23a),('23b',23,'forty',s23b),('23c',23,'once',s23c),('24a',24,'landed',s24a),('24b',24,'tapped',s24b),('25a',25,'voice',s25a),('25b',25,'Sorry',s25b)]
def _wrap(fn):  # opening shots need the outdoor light reset too
    def g(t,h,d,T):
        if t == 0: scene('town')
        fn(t,h,d,T)
    return g
SHOTS = [(a,b,c,_wrap(f)) for a,b,c,f in A.SHOTS]+SB
def sfx(P):
    h = {k: v[2] for k, v in P.items()}; c = {k: v[0] for k, v in P.items()}; e = A.sfx(P)
    drops = lambda t0, n, dt, g=.6: [x for i in range(n) for x in (('thud', t0+i*dt, g), ('honk', t0+i*dt+.1, g*.6))]
    e += [('hiss', c['6a'], .8),('step', h['6a'], 1)]+[('step', c['7a']+i*.31, .7) for i in range(4)]+[('squeak', h['7b'], 1),('thud', h['7b'], .6)]
    e += [('whistle', h['8a']-.05, .5),('thud', h['8a']+.24, 1),('honk', h['8a']+.36, .7),('whoosh', h['8b']-.35, .5),('thud', h['8b']+.12, 1),('honk', h['8b']+.26, .7)]+drops(c['9b']+.16, 6, .19, .6)+[('honk', h['9c'], .7),('tok', h['10b'], 1)]
    e += [('rustle', h['11a']-.5, 1),('rustle', h['11a']-.1, .8)]+drops(c['11b']+.08, 6, .16, .5)+[('flip', c['11c']+i*.08, .5) for i in range(6)]
    e += [('gulp', h['12a'], 1.1),('gulp', h['12b'], 1.1),('gulp', h['12c'], 1.1),('pop', h['12c']+.12, .8)]+[('honk', c['13a']+i*.17, .4) for i in range(6)]+[('tok', h['13b'], 1),('flip', c['14a']+.05, .8),('whoosh', c['14b'], .6),('snap', h['14c'], 1),('boing', h['14c']+.05, .7)]
    e += drops(c['14d']+.1, 14, .115, .55)+[('rumble', c['14d']+.4, .8),('honks', h['15b'], 1.1),('bell', c['16b'], .9),('hum', h['16b'], .8),('creak', c['16c']+.1, .5),('ding', h['17a'], .6),('flip', h['17b']-.1, 1)]+[('coin', h['17b']+i*.07, .6) for i in range(9)]
    e += [('scratch', h['18']-.15, .9),('ding', h['18']+.1, .8),('hum', h['19b'], 1)]+[('step', c['20a']+i*.23, .8) for i in range(9)]+[('whisper', h['20b']+.35, .7),('thud', h['21']+.62, 1),('honk', h['21']+.78, .9),('tok', h['22b'], 1.1),('ding', h['22b'], .9)]
    e += [('wind', c['23a'], 1),('rumble', c['23a']+.3, .8)]+[('flip', c['23b']+i*.07, .6) for i in range(9)]+[('wind', c['23c'], .8),('boom', h['24a'], 1.5),('rumble', h['24a'], 1),('tok', h['24b'], 1),('tok', h['24b']+.28, 1),('tok', h['24b']+.56, 1.1),('crack', h['24b']+.6, 1),('crack', h['24b']+.85, .7),('crack', c['25a']+.3, .5),('squish', c['25b']+.1, .6),('pop', h['25b']+.55, .0)]
    return e+[('honk', max(v[1] for v in P.values())+.25, 1)]
def ducks(P):
    return [(P['1b'][2]-.1,.5,.35),(P['5a'][1]-.12,.15,0),(P['5b'][0],P['5b'][1]-P['5b'][0],.35),(P['10b'][2]-.05,.5,.3),(P['12c'][2]-.05,.6,0),(P['13b'][2]-.05,.4,.3),(P['14a'][0],P['16a'][0]-P['14a'][0],0),(P['19b'][2]-.1,.8,.3),(P['20b'][0],P['22b'][2]-P['20b'][0],0),(P['23a'][0],99,0)]
def song(P): return P['14a'][0], P['15b'][2]
def drone(P): return P['23a'][0], P['24a'][2]
def hud(P):
    o = A.hud(P)+[(P['6a'][0], None),(P['8a'][2]+.24, 1),(P['8b'][2]+.12, 2)]+[(P['9b'][0]+.16+i*.19, 3+i) for i in range(6)]+[(P['9c'][0], 12),(P['11a'][0], 12)]
    o += [(P['11b'][0]+.08+i*.16, 13+i) for i in range(6)]+[(P['11c'][0], None),(P['12a'][0], 42)]; a, b = P['14d'][0]+.1, P['14d'][1]; n = 40
    o += [(a+(b-a-.1)*i/n, 42+i+1) for i in range(n)]+[(P['16a'][0], 82),(P['17a'][0], None),(P['20a'][0], 82),(P['21'][2]+.62, 83),(P['23a'][0], 83),(P['23b'][0], None),(P['23c'][0], '?'),(P['25a'][0], None)]
    return o
def freeze(): pass
