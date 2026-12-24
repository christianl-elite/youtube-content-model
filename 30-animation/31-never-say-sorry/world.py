"""Original toy-like 3D kit for 'Never say sorry': materials, primitives, characters, sets. Z up, characters face -Y."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, noise
D = bpy.data
def rgb(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in c) + (1,)
_m = {}
def mat(color, rough=.32, coat=.35, metal=0, emit=0):
    k = (color, rough, coat, metal, emit)
    if k in _m: return _m[k]
    m = D.materials.new('m_'+color); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = rgb(color); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .12
    if emit: b.inputs['Emission Color'].default_value = rgb(color); b.inputs['Emission Strength'].default_value = emit
    _m[k] = m; return m
def link(o, parent=None, loc=(0,0,0), rot=(0,0,0)):
    bpy.context.scene.collection.objects.link(o); o.parent = parent; o.location = loc; o.rotation_euler = rot; return o
def empty(name='e', parent=None, loc=(0,0,0), rot=(0,0,0)): return link(D.objects.new(name, None), parent, loc, rot)
_mesh = {}
def _obj(me, m, parent, loc, rot):
    o = D.objects.new('o', me); link(o, parent, loc, rot)
    if m:
        if not me.materials: me.materials.append(m)
        o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = m
    return o
def finish(bm, smooth=True):
    me = D.meshes.new('me'); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = smooth
    return me
def rbox(size, loc=(0,0,0), m=None, r=None, parent=None, rot=(0,0,0), taper=1, seg=5):
    """Rounded box; taper scales the bottom face in x and y."""
    r = min(size)*.3 if r is None else min(r, min(size)*.499); k = ('b', tuple(size), r, taper, seg)
    if k not in _mesh:
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts:
            t = taper if v.co.z < 0 else 1
            v.co = Vector((v.co.x*size[0]*t, v.co.y*size[1]*t, v.co.z*size[2]))
        bmesh.ops.bevel(bm, geom=bm.edges[:]+bm.verts[:], offset=r, segments=seg, profile=.5, affect='EDGES', clamp_overlap=True)
        _mesh[k] = finish(bm)
    return _obj(_mesh[k], m, parent, loc, rot)
def ball(size, loc=(0,0,0), m=None, parent=None, rot=(0,0,0)):
    if 's' not in _mesh:
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=.5); _mesh['s'] = finish(bm)
    o = _obj(_mesh['s'], m, parent, loc, rot); o.scale = size if hasattr(size, '__len__') else (size,)*3; return o
def cyl(r, h, loc=(0,0,0), m=None, parent=None, rot=(0,0,0), r2=None, bev=.02):
    k = ('c', r, h, r2, bev)
    if k not in _mesh:
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=40, radius1=r, radius2=r if r2 is None else r2, depth=h)
        if bev:
            es = [e for e in bm.edges if len(e.link_faces) == 2 and any(len(f.verts) > 4 for f in e.link_faces)]
            bmesh.ops.bevel(bm, geom=es, offset=min(bev, h*.45), segments=3, profile=.5, affect='EDGES')
        _mesh[k] = finish(bm)
    return _obj(_mesh[k], m, parent, loc, rot)
def tube(pts, r, m=None, parent=None, loc=(0,0,0), rot=(0,0,0)):
    cu = D.curves.new('c', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 4; cu.use_fill_caps = True
    s = cu.splines.new('POLY'); s.points.add(len(pts)-1)
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    cu.materials.append(m); return link(D.objects.new('t', cu), parent, loc, rot)
_font = None
def text(s, size, m, parent=None, loc=(0,0,0), rot=(math.pi/2,0,0), depth=.02):
    global _font
    _font = _font or D.fonts.load(__import__('os').path.abspath('fredoka.ttf'))
    c = D.curves.new('txt', 'FONT'); c.body = s; c.font = _font; c.size = size; c.extrude = depth; c.bevel_depth = depth*.3; c.offset = size*.018
    c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.materials.append(m); return link(D.objects.new('txt', c), parent, loc, rot)
def show(o, on):
    o.hide_render = not on
    for c in o.children: show(c, on)

# ---------- motion helpers ----------
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ss(x, a=0, b=1): x = clamp((x-a)/(b-a)) if b != a else float(x >= a); return x*x*(3-2*x)
def lerp(a, b, t): return a+(b-a)*t
def spring(t, f=3.2, d=7): return 0 if t < 0 else math.exp(-d*t)*math.cos(2*math.pi*f*t)

# ---------- characters ----------
class Kid:
    """Rounded blocky person built from pivots, posed directly every frame."""
    def __init__(s, skin, top, legs, shoes, scale=1, sleeve=None, brow='#2A1C17', width=1):
        w = width; sk = mat(skin, .42, .15); s.sk = sk; s.scale = scale
        s.root = empty('kid'); s.root.scale = (scale,)*3
        s.body = empty('body', s.root, (0,0,.46))
        s.torso = rbox((.60*w,.36*w,.60), (0,0,.29), mat(top), .12, s.body, taper=.92)
        s.neck = empty('neck', s.body, (0,0,.60))
        s.head = rbox((.64,.56,.56), (0,0,.29), sk, .19, s.neck, seg=7)
        s.legs = []; s.arms = []
        for sx in (-1, 1):
            p = empty('hip', s.root, (sx*.145*w,0,.46)); s.legs.append(p)
            rbox((.25*w,.27*w,.42), (0,0,-.18), mat(legs), .08, p)
            rbox((.27*w,.38,.17), (0,-.05,-.375), mat(shoes), .07, p)
            a = empty('sh', s.body, (sx*(.30*w+.095),0,.53)); s.arms.append(a)
            rbox((.19,.21,.30), (0,0,-.10), mat(sleeve or top), .08, a)
            rbox((.165,.18,.30), (0,0,-.30), sk, .075, a)
            ball((.19,.20,.19), (0,0,-.45), sk, a)
        s.hands = [empty('hand', a, (0,0,-.47)) for a in s.arms]
        s.f = empty('face', s.neck, (0,-.283,.29)); blk = mat('#17131C', .12, .8); wh = mat('#FFFFFF', .3, 0, 0, .6)
        s.eyes = []; s.lids = []; s.brows = []
        for sx in (-1, 1):
            e = empty('eye', s.f, (sx*.135,0,.02)); s.eyes.append(e)
            ball((.088,.045,.125), (0,0,0), blk, e); ball((.03,.02,.035), (.018,-.021,.032), wh, e)
            s.lids.append(rbox((.112,.05,.085), (sx*.135,-.010,.1), sk, .024, s.f))
            s.brows.append(rbox((.135,.04,.035), (sx*.138,-.005,.135), mat(brow, .6, 0), .016, s.f))
        s.nose = ball((.05,.05,.04), (0,-.005,-.045), sk, s.f)
        dark = mat('#5B1626', .5, 0); ln = mat('#3A1B1F', .5, 0)
        arc = lambda k: [(x*.085, 0, k*(x*x-.5)*.055) for x in [i/8-1 for i in range(17)]]
        s.m_smile = tube(arc(1.2), .0125, ln, s.f, (0,.0,-.125)); s.m_flat = rbox((.14,.026,.026), (0,0,-.125), ln, .012, s.f); s.m_frown = tube(arc(-1.1), .0125, ln, s.f, (0,0,-.125))
        s.m_open = empty('mo', s.f, (0,-.0,-.125)); ball((.13,.04,.11), (0,0,0), dark, s.m_open); ball((.08,.03,.045), (0,-.008,-.028), mat('#F0788C', .4, .2), s.m_open)
        s.cheeks = [ball((.10,.02,.06), (sx*.215,.012,-.075), mat('#F08A7A', .6, 0), s.f) for sx in (-1,1)]
        s.pose()
    def pose(s, loc=None, yaw=None, head=(0,0,0), arms=((0,0,0),(0,0,0)), legs=(0,0), lean=(0,0,0), bob=0, squash=0, walk=None):
        """head/lean: (pitch, roll, yaw); arms: per side (forward swing, outward lift, twist)."""
        if loc is not None: s.root.location = loc
        if yaw is not None: s.root.rotation_euler = (0,0,yaw)
        if walk is not None:
            a = math.sin(walk*2*math.pi); legs = (a*.55, -a*.55); bob += abs(math.cos(walk*2*math.pi))*.045
            arms = tuple((ar[0]+(-a if i == 0 else a)*.5, ar[1]+.08, ar[2]) for i, ar in enumerate(arms))
        s.root.scale = (s.scale*(1+squash*.5), s.scale*(1+squash*.5), s.scale*(1-squash))
        s.body.location.z = .46+bob; s.body.rotation_euler = lean
        s.neck.rotation_euler = head
        for i, a in enumerate(s.arms): s_ = -1 if i == 0 else 1; f, o, t = arms[i]; o = -o if f > 1.9 else o; a.rotation_euler = (-f, -s_*o, s_*t); a.location.z = .53
        for i, l in enumerate(s.legs): l.rotation_euler = (-legs[i],0,0); l.location.z = .46+bob*.6
    def face(s, mouth='smile', open=0, lid=0, brow=0, tilt=0, look=(0,0), big=1, blink=0):
        """lid 0..1, brow height, tilt >0 worried / <0 stern, look (x,z) offsets."""
        for i, e in enumerate(s.eyes):
            sx = -1 if i == 0 else 1
            e.location = (sx*.135+look[0]*.03, -.002, .02+look[1]*.03); e.scale = (big, 1, max(big*(1-blink), .1))
            s.lids[i].location.z = .125-lid*.05*1.15; show(s.lids[i], lid > .05)
            b = s.brows[i]; b.location.z = .135+brow*.05+(big-1)*.05; b.rotation_euler = (0, sx*tilt*.45, 0)
        o = open > .06
        show(s.m_open, o); s.m_open.scale = (.75+.35*min(open,1), 1, max(open, .05)*1.05)
        for n, x in (('smile', s.m_smile), ('flat', s.m_flat), ('frown', s.m_frown)): show(x, not o and mouth == n)

def tobin():
    k = Kid('#D9A06F', '#5DAA68', '#2B3A67', '#F4F4F2'); w = mat('#8CCB90', .4, .2); d = mat('#3F8A50', .4, .2)
    for x in (-.17, 0, .17): rbox((.035,.004,.44), (x,-.181,.29), d, .001, k.body)
    for z in (.14, .29, .44): rbox((.46,.004,.03), (0,-.1815,z), w, .001, k.body)
    for sx in (-1,1): rbox((.13,.05,.09), (sx*.085,-.17,.575), mat('#5DAA68'), .02, k.body, rot=(.3,sx*.35,0))
    for z in (.2,.34,.46): ball((.035,.02,.035), (0,-.188,z), mat('#FFF7E0'), k.body)
    h = mat('#1E1A22', .35, .4)
    rbox((.68,.40,.30), (0,.115,.37), h, .13, k.neck)
    for x in (-.2,-.07,.07,.2): ball((.16,.07,.12), (x,-.262,.465), h, k.neck, (0,0,0))
    for sx in (-1,1): rbox((.07,.16,.19), (sx*.325,-.06,.36), h, .03, k.neck); ball((.07,.11,.13), (sx*.335,-.02,.25), k.sk, k.neck)
    k.hat = empty('hat', k.neck, (0,0,.50)); c = mat('#F7F4EC', .55, .1)
    cyl(.352, .30, (0,0,.13), c, k.hat, r2=.27, bev=.09); cyl(.50, .17, (0,0,-.045), c, k.hat, r2=.35, bev=.025)
    cyl(.362, .06, (0,0,.05), mat('#E8604C', .45, .2), k.hat, r2=.345, bev=.012)
    k.feather = empty('fe', k.hat, (.32,-.10,.05), (.1,.35,0)); ball((.055,.10,.34), (0,0,.17), mat('#FFC9A8', .5, .1), k.feather); tube([(0,0,-.04),(0,0,.3)], .008, mat('#FFF3DF'), k.feather, (0,-.03,0))
    return k
def spoon(parent=None, loc=(0,0,0), rot=(0,0,0)):
    e = empty('spoon', parent, loc, rot); w = mat('#D99A4E', .12, 1); cyl(.032, .62, (0,0,0), w, e, r2=.04, bev=.012)
    ball((.25,.10,.32), (0,0,.42), w, e); b = ball((.19,.06,.25), (0,-.034,.425), mat('#C07F38', .08, 1), e); ball(.07, (0,0,-.32), w, e); return e
def bex():
    k = Kid('#7A4A30', '#FFFFFF', '#B9A2E3', '#8A5636', .92, brow='#2B1712'); l = mat('#B9A2E3'); g = mat('#E9B949', .2, .5, .9)
    rbox((.61,.375,.22), (0,0,.09), l, .07, k.body); rbox((.40,.05,.28), (0,-.175,.30), l, .03, k.body); rbox((.20,.03,.12), (0,-.207,.29), mat('#A58AD6'), .02, k.body)
    for sx in (-1,1): rbox((.075,.40,.035), (sx*.17,0,.592), l, .015, k.body); rbox((.075,.03,.22), (sx*.17,-.183,.49), l, .012, k.body); ball((.06,.03,.06), (sx*.17,-.205,.43), g, k.body)
    for sx in (-1,1): rbox((.07,.03,.25), (sx*.17,.183,.47), l, .012, k.body)
    for p in k.legs: rbox((.262,.285,.06), (0,0,-.27), mat('#FFD966'), .025, p)
    h = mat('#2E1A14', .6, .1)
    rbox((.685,.46,.32), (0,.075,.40), h, .15, k.neck); ball((.60,.25,.17), (0,-.19,.545), h, k.neck)
    rnd = random.Random(4)
    for sx in (-1,1):
        ball(.36, (sx*.33,.05,.63), h, k.neck); cyl(.10, .05, (sx*.24,.05,.555), mat('#FFD966'), k.neck, (0,sx*.8,0))
        for i in range(16):
            v = Vector((rnd.gauss(0,1), rnd.gauss(0,1), rnd.gauss(0,1))).normalized()*.135; ball(.13, (sx*.33+v.x, .05+v.y, .63+v.z), h, k.neck)
        bpy.ops.mesh.primitive_torus_add(major_radius=.118, minor_radius=.0125, major_segments=40, minor_segments=10); r = bpy.context.object
        r.data.materials.append(g); r.parent = k.f; r.location = (sx*.135,-.035,.015); r.rotation_euler = (math.pi/2,0,0)
        for p in r.data.polygons: p.use_smooth = True
        ball((.07,.11,.13), (sx*.335,-.02,.25), k.sk, k.neck); tube([(sx*.25,-.035,0),(sx*.33,.02,.0),(sx*.335,.26,.0)], .009, g, k.f, (0,0,.02))
    tube([(-.02,-.035,.02),(.02,-.035,.02)], .01, g, k.f)
    k.back = spoon(k.body, (0,.235,.32), (0,.62,math.pi)); tube([(-.27,-.19,.10),(.27,-.2,.52)], .018, mat('#8A5636'), k.body)
    k.held = spoon(k.hands[1], (0,-.02,.0), (math.pi/2,0,0)); show(k.held, False); return k
def neighbor(skin, top, legs, hair, style=0, scale=1.12):
    k = Kid(skin, top, legs, '#6B4A3A', scale, brow=hair); h = mat(hair, .45, .25)
    rbox((.68,.44,.30), (0,.09,.42), h, .13, k.neck)
    if style == 0: ball((.62,.30,.18), (0,-.17,.56), h, k.neck)
    else: ball(.30, (0,.10,.68), h, k.neck); ball((.5,.2,.15), (-.08,-.21,.545), h, k.neck, (0,.2,0))
    for sx in (-1,1): ball((.07,.11,.13), (sx*.335,-.02,.25), k.sk, k.neck)
    return k
def baker():
    k = Kid('#EDB48E', '#F2A7B5', '#6E7A92', '#7A5138', 1.2, width=1.18, brow='#A8A8AE'); w = mat('#FFFDF6', .6, .05); g = mat('#A8A8AE', .5, .2)
    rbox((.60,.03,.74), (0,-.225,.12), w, .012, k.body); rbox((.66,.10,.09), (0,-.0,.30), w, .04, k.body)
    for sx in (-1,1): ball((.17,.07,.075), (sx*.07,-.012,-.075), g, k.f, (0,sx*.3,0)); ball((.10,.3,.2), (sx*.32,.02,.28), g, k.neck)
    cyl(.27, .16, (0,0,.60), w, k.neck, bev=.03)
    for i in range(7): a = i/7*2*math.pi; ball(.30, (math.cos(a)*.17, math.sin(a)*.17, .76), w, k.neck)
    ball(.36, (0,0,.83), w, k.neck); return k

class Pelican:
    def __init__(s, scale=1, tint='#FFC9A8'):
        p = mat(tint, .38, .3); c = mat('#FFF3DF', .4, .25); o = mat('#FF8A5C', .22, .6); o2 = mat('#F4703F', .25, .6); s.scale = scale
        s.root = empty('pel'); s.b = empty('pb', s.root); s.root.scale = (scale,)*3
        rbox((.56,.54,.60), (0,0,.44), p, .20, s.b, seg=6); ball((.44,.20,.40), (0,-.20,.33), c, s.b)
        ball((.16,.26,.13), (0,.30,.42), p, s.b, (.5,0,0))
        for i, a in enumerate((-.35,0,.35)): ball((.045,.05,.16), (a*.14,.02,.77), p, s.b, (0,a,0))
        s.wings = [empty('w', s.b, (sx*.275,.02,.55)) for sx in (-1,1)]
        for w in s.wings: rbox((.09,.34,.28), (0,.03,-.10), mat('#FFB58C', .4, .3), .045, w)
        for sx in (-1,1): rbox((.07,.07,.18), (sx*.13,0,.09), o2, .03, s.b); rbox((.19,.26,.06), (sx*.13,-.05,.03), o2, .028, s.root)
        s.up = empty('ub', s.b, (0,-.24,.56)); rbox((.25,.60,.085), (0,-.28,.0), o, .04, s.up); ball((.07,.10,.07), (0,-.57,-.02), o2, s.up)
        s.lo = empty('lb', s.b, (0,-.24,.52)); s.pouch = ball((.29,.60,.30), (0,-.26,-.07), o2, s.lo); rbox((.23,.56,.05), (0,-.27,-.015), o, .024, s.lo)
        s.eyes = []
        for sx in (-1,1):
            e = empty('pe', s.b, (sx*.17,-.262,.645)); s.eyes.append(e); ball((.135,.06,.135), (0,0,0), mat('#FFFFFF', .25, .5), e); ball((.06,.04,.065), (0,-.024,0), mat('#17131C', .1, .8), e)
    def pose(s, loc=None, yaw=None, squash=0, mouth=0, flap=0, blink=0, pouch=1, scale=1, tilt=0):
        if loc is not None: s.root.location = loc
        if yaw is not None: s.root.rotation_euler = (0,0,yaw)
        k = s.scale*scale; s.root.scale = (k*(1+squash*.55), k*(1+squash*.55), k*(1-squash)); s.b.rotation_euler = (0,tilt,0)
        s.up.rotation_euler = (-mouth*.75,0,0); s.lo.rotation_euler = (mouth*.25,0,0); s.pouch.scale = (.29*pouch,.60,.30*pouch)
        for i, w in enumerate(s.wings): w.rotation_euler = (0, (1 if i == 0 else -1)*flap, 0)
        for e in s.eyes: e.scale = (1,1,max(1-blink,.08))
    def all(s): return [o for o in s.root.children_recursive if o.type == 'MESH']
def joined_pelican():
    """One static mesh for crowds."""
    p = Pelican(); bpy.context.view_layer.update(); bm = bmesh.new(); mats = []
    for o in p.all():
        m = o.material_slots[0].material
        if m not in mats: mats.append(m)
        n0 = len(bm.faces); tmp = o.data.copy(); tmp.transform(o.matrix_world); bm.from_mesh(tmp); bm.faces.ensure_lookup_table()
        for f in bm.faces[n0:]: f.material_index = mats.index(m); f.smooth = True
    me = D.meshes.new('crowd'); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    show(p.root, False); p.root.location = (0,0,-50); return me

# ---------- town ----------
def window(p, x, z, w=.75, h=.95, y=0, box=None):
    rbox((w+.18,.12,h+.18), (x,y-.02,z), mat('#FFF9EC'), .05, p); rbox((w,.08,h), (x,y-.06,z), mat('#7CC4E8', .06, 1), .05, p)
    rbox((.05,.05,h), (x,y-.10,z), mat('#FFF9EC'), .015, p); rbox((w,.05,.05), (x,y-.10,z+.04), mat('#FFF9EC'), .015, p)
    if box:
        rbox((w+.2,.24,.2), (x,y-.16,z-h/2-.1), mat('#C98B5E'), .05, p); r = random.Random(x*7+z)
        for i in range(7): xx = x-w/2+i*w/6; ball(.17, (xx,y-.18,z-h/2+.03), mat('#62B26F', .6, .1), p); ball(.11, (xx+r.uniform(-.03,.03),y-.25,z-h/2+.08+r.uniform(0,.06)), mat(box), p)
def awning(p, w, z, y, c1, c2, n=8, d=.95):
    e = empty('aw', p, (0,y,z), (.42,0,0)); sw = w/n
    for i in range(n): m = mat(c1 if i % 2 else c2, .5, .15); x = -w/2+sw*(i+.5); rbox((sw*.995,d,.07), (x,-d/2,0), m, .02, e); cyl(sw/2*.985, .05, (x,-d+.03,-.02), m, e, (math.pi/2-.42,0,0), bev=.015)
    return e
def door(p, x, c, y=0, h=1.75, w=.95):
    rbox((w+.22,.14,h+.16), (x,y-.02,h/2), mat('#FFF9EC'), .06, p); rbox((w,.1,h), (x,y-.07,h/2-.02), mat(c), .07, p); rbox((w*.6,.05,h*.38), (x,y-.12,h*.66), mat('#7CC4E8', .06, 1), .05, p); ball(.10, (x+w*.36,y-.15,h*.42), mat('#E9B949', .2, .5, .9), p)
def building(loc, rot, w, d, h, c, roof, dc, box='#F2708A', shop=None):
    p = empty('bld', None, loc, (0,0,rot)); rbox((w,d,h), (0,d/2,h/2), mat(c, .55, .1), .16, p); rbox((w+.14,d+.14,.32), (0,d/2,.16), mat('#E9DFCF', .7, 0), .08, p)
    rbox((w+.36,d+.36,.24), (0,d/2,h), mat('#FFF9EC', .5, .1), .09, p); rbox((w+.1,d+.1,.62), (0,d/2,h+.33), mat(roof, .45, .2), .28, p, taper=1.12); rbox((.5,.5,.8), (w*.28,d*.6,h+.85), mat(c, .55, .1), .1, p); rbox((.6,.6,.16), (w*.28,d*.6,h+1.27), mat('#FFF9EC'), .06, p)
    door(p, -w*.26, dc); n = 2 if w > 3 else 1
    if shop: rbox((w*.48,.12,1.3), (w*.2,-.02,1.05), mat('#FFF9EC'), .06, p); rbox((w*.44,.1,1.15), (w*.2,-.06,1.05), mat('#8FD0EE', .06, 1), .05, p); awning(p, w*.98, 2.55, -.02, *shop)
    else: window(p, w*.2, 1.25, box=box)
    z = 3.45 if shop else 3.0
    while z < h-.5:
        for i in range(n): window(p, (-w*.25, w*.25)[i] if n == 2 else 0, z, box=box)
        z += 1.65
    return p
def lamp(loc):
    p = empty('lamp', None, loc); m = mat('#3E5C76', .35, .4); cyl(.17, .2, (0,0,.1), m, p, bev=.05); cyl(.055, 2.6, (0,0,1.4), m, p); cyl(.11, .1, (0,0,2.66), m, p, bev=.03); ball((.40,.40,.44), (0,0,2.93), mat('#FFF1C2', .2, .6, 0, .5), p); cyl(.23, .1, (0,0,3.15), m, p, r2=.08, bev=.03); return p
def topiary(loc, s=1):
    p = empty('top', None, loc); p.scale = (s,)*3; cyl(.26, .42, (0,0,.21), mat('#E8896A', .5, .2), p, r2=.33, bev=.04); cyl(.05, .5, (0,0,.6), mat('#8A5636'), p)
    r = random.Random(loc[0]*3+loc[1])
    for i in range(18): v = Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1))).normalized()*.27; ball(.42, (v.x,v.y,1.1+v.z), mat('#5FB56C' if i % 3 else '#74C67C', .6, .1), p)
def cobble_mat():
    m = D.materials.new('cobble'); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord'); v = n.new('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = 3.0; v.inputs['Randomness'].default_value = .65
    v2 = n.new('ShaderNodeTexVoronoi'); v2.inputs['Scale'].default_value = 3.0; v2.inputs['Randomness'].default_value = .65
    r = n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .02; r.color_ramp.elements[1].position = .10
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; h = n.new('ShaderNodeValToRGB'); s = n.new('ShaderNodeSeparateColor')
    for e, c in zip(h.color_ramp.elements, ('#EAD9C6', '#DCC6B4')): e.color = rgb(c)
    e = h.color_ramp.elements.new(.5); e.color = rgb('#F3E7D8')
    l.new(tc.outputs['Object'], v.inputs['Vector']); l.new(tc.outputs['Object'], v2.inputs['Vector']); l.new(v.outputs['Distance'], r.inputs['Fac']); l.new(v2.outputs['Color'], s.inputs['Color']); l.new(s.outputs[0], h.inputs['Fac'])
    l.new(r.outputs['Color'], mx.inputs['Factor']); mx.inputs['A'].default_value = rgb('#B99F92'); l.new(h.outputs['Color'], mx.inputs['B']); l.new(mx.outputs['Result'], b.inputs['Base Color'])
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .18; bp.inputs['Distance'].default_value = .05; l.new(r.outputs['Color'], bp.inputs['Height']); l.new(bp.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = .5; b.inputs['Coat Weight'].default_value = .12; return m
class Town:
    def __init__(s):
        bpy.ops.mesh.primitive_plane_add(size=1); g = bpy.context.object; g.scale = (60,33,1); g.location = (0,.5,0); g.data.materials.append(cobble_mat()); g.data.transform(Matrix.Diagonal((60,33,1,1))); g.scale = (1,1,1)
        rbox((60,.5,.7), (0,17,.2), mat('#FFF9EC'), .12)
        bpy.ops.mesh.primitive_plane_add(size=1); w = bpy.context.object; w.data.transform(Matrix.Diagonal((500,300,1,1))); w.location = (0,167,-.5); sea = mat('#35C3C9', .14, .6); w.data.materials.append(sea)
        r = math.pi/2; L = -4.5; R = 4.5
        s.bakery = building((L,0,0), r, 4.0, 3.5, 4.9, '#FFB9C6', '#E8604C', '#7A5138', '#FFFFFF', ('#FFFDF6','#F2708A'))
        building((L,4.6,0), r, 3.8, 3.5, 6.4, '#FFE08A', '#5B8DB8', '#4F9D8F'); building((L,-4.6,0), r, 3.8, 3.5, 6.0, '#A9E3CB', '#F2A65A', '#E8604C', '#FFD966'); building((L-.4,9.2,0), r, 3.8, 3.5, 5.0, '#BFD9F7', '#E8604C', '#F2A65A')
        building((R,-4.4,0), -r, 3.8, 3.5, 5.0, '#FFD1A6', '#4F9D8F', '#5B8DB8'); building((R,0.2,0), -r, 3.9, 3.5, 6.6, '#A9E3CB', '#E8604C', '#F2708A', '#FFD966'); building((R,4.8,0), -r, 3.9, 3.5, 5.2, '#FFB9C6', '#5B8DB8', '#4F9D8F', '#FFFFFF'); building((R+.4,9.4,0), -r, 3.8, 3.5, 6.2, '#FFE08A', '#F2A65A', '#E8604C')
        # behind the camera, for reverse angles
        back = []
        for x, c, rf in ((-6.,'#BFD9F7','#E8604C'),(-1.8,'#FFE08A','#4F9D8F'),(2.4,'#FFB9C6','#5B8DB8'),(6.6,'#A9E3CB','#F2A65A')): back += building((x,-13.5,0), math.pi, 3.9, 3.5, 5.6+(x%2)*.5, c, rf, '#7A5138').children
        for o in back:
            for q in [o]+list(o.children_recursive): q.visible_shadow = False
        # fish shop, centre back
        f = s.fish = empty('fish', None, (.9,10.6,0)); sg = '#2F8F83'; rbox((3.0,3,8.2), (0,1.5,4.1), mat(sg, .4, .3), .16, f); rbox((3.3,3.3,.3), (0,1.5,8.2), mat('#E9B949', .25, .5, .6), .1, f); rbox((2.7,2.7,1.5), (0,1.5,8.9), mat('#237368', .4, .3), .3, f, taper=1.15)
        door(f, -.75, '#E9B949'); rbox((1.35,.12,1.4), (.62,-.02,1.1), mat('#E9B949', .25, .5, .6), .06, f); rbox((1.2,.1,1.22), (.62,-.06,1.1), mat('#8FD0EE', .06, 1), .05, f); awning(f, 3.0, 2.7, -.02, '#E9B949', '#F6D98A', 7)
        for z in (4.3, 6.2): window(f, 0, z, 1.1, 1.2)
        sf = mat('#F6D98A', .25, .5, .3); fs = empty('fs', f, (0,-.35,3.35)); ball((1.5,.2,.62), (0,0,0), sf, fs); ball((.5,.12,.75), (.82,0,0), sf, fs); ball(.12, (-.45,-.1,.08), mat('#17131C'), fs)
        # bus stop and clutter
        s.lamps = [lamp((x,y,0)) for x, y in ((-3.2,-2.2),(3.3,-2.0),(-3.2,2.5),(3.2,3.0),(-3.2,7.6),(3.4,7.8))]
        for x, y, k in ((-4.0,-2.3,1),(4.0,-2.1,1),(-4.0,2.3,1.1),(4.0,2.5,1),(-4.0,6.9,1),(4.1,7.1,1.1),(-1.4,10.3,1),(3.1,10.3,1)): topiary((x,y,0), k)
        b = empty('bench', None, (3.4,.4,0), (0,0,-r))
        for i in range(3): rbox((1.7,.15,.07), (0,-.18+i*.18,.48), mat('#D99A4E'), .03, b); rbox((1.7,.07,.14), (0,.25,.68+i*.18), mat('#D99A4E'), .03, b)
        for x in (-.7,.7): rbox((.09,.5,.48), (x,0,.24), mat('#3E5C76'), .03, b); rbox((.09,.08,.75), (x,.3,.75), mat('#3E5C76'), .03, b)
        # bunting across the square
        cols = ('#F2708A','#FFD966','#5DAA68','#5B8DB8','#F2A65A')
        for y, z in ((1.6,5.0),(6.3,5.3)):
            pts = [(x, y, z-1.0*(1-(x/4.6)**2)) for x in [(-4.6+9.2*i/24) for i in range(25)]]; tube(pts, .015, mat('#FFF9EC'))
            for i, q in enumerate(pts[1:-1]):
                bm = bmesh.new(); v = [bm.verts.new(c) for c in ((-.16,0,0),(.16,0,0),(0,0,-.36))]; bm.faces.new(v); me = finish(bm, False); _obj(me, mat(cols[i%5], .6, .05), None, q, (0,0,0))
        # clouds
        rn = random.Random(11); cw = mat('#FFFFFF', .9, 0, 0, .35)
        for x, y, z, k in ((-22,95,30,5),(20,105,37,6),(3,120,52,6),(-38,120,47,7),(44,120,26,6),(-9,110,17,3.5)):
            for i in range(9): ball((k*rn.uniform(1.1,1.8),k,k*rn.uniform(.7,1.1)), (x+(i-4)*k*.5, y+rn.uniform(-1,1), z+k*.35*math.cos((i-4)*.4)+rn.uniform(-.2,.2)*k), cw)
def lights(sc):
    w = D.worlds.new('w'); sc.world = w; w.use_nodes = True; n = w.node_tree.nodes; l = w.node_tree.links
    tc = n.new('ShaderNodeTexCoord'); sp = n.new('ShaderNodeSeparateXYZ'); cr = n.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements
    e[0].position = .48; e[0].color = rgb('#FFF0DC'); e[1].position = 1; e[1].color = rgb('#4FA8EE'); a = e.new(.56); a.color = rgb('#C4E8FB'); a = e.new(.72); a.color = rgb('#86CBF7')
    mp = n.new('ShaderNodeMapRange'); mp.inputs['From Min'].default_value = -1; l.new(tc.outputs['Generated'], sp.inputs[0]); l.new(sp.outputs['Z'], mp.inputs['Value']); l.new(mp.outputs[0], cr.inputs['Fac']); l.new(cr.outputs[0], n['Background'].inputs[0]); n['Background'].inputs[1].default_value = .85
    s = D.lights.new('sun', 'SUN'); s.energy = 3.6; s.angle = .16; s.color = (1,.93,.82); o = D.objects.new('sun', s); link(o, None, (0,0,20), (math.radians(48), math.radians(8), math.radians(-38))); return o, n['Background']
def camera(sc):
    c = D.cameras.new('cam'); c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; o = link(D.objects.new('cam', c)); sc.camera = o; return o
def aim(cam, loc, tgt, lens=40, roll=0, shake=0, t=0, dof=None):
    loc = Vector(loc); tgt = Vector(tgt)
    if shake: tgt += Vector((math.sin(t*71), math.sin(t*57+1), math.sin(t*83+2)))*shake
    q = (tgt-loc).to_track_quat('-Z', 'Y'); cam.location = loc; cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = q @ __import__('mathutils').Quaternion((0,0,1), roll); cam.data.lens = lens
    cam.data.dof.use_dof = dof is not None
    if dof: cam.data.dof.focus_distance = (tgt-loc).length; cam.data.dof.aperture_fstop = dof
def setup(w=720, h=1280, spp=16):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; r = sc.render; r.engine = 'CYCLES'; c = sc.cycles
    r.resolution_x = w; r.resolution_y = h; r.resolution_percentage = 100; r.fps = 30; r.use_persistent_data = True; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.compression = 15
    c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .05; c.adaptive_min_samples = 6; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_prefilter = 'FAST'
    c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 0; c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 3; c.use_fast_gi = False
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; return sc
