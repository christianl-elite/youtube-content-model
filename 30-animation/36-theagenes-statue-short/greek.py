"""Scenery and people for the Theagenes short: temple, town, square, ship, sea, fire, whip, priestess and carved stone."""
import importlib.util
from motion import *
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
TAU = 2 * math.pi
_spec = importlib.util.spec_from_file_location("ea_nasir_shots", pathlib.Path(__file__).parents[1] / "35-ea-nasir-short/shots.py")
ea_nasir = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(ea_nasir); walker = ea_nasir.walker
HATER = {**H.MAN, U + "old-averagemuscle-averageweight": .45, U + "young-averagemuscle-averageweight": .55, "nose_nose-hump-incr": .7, "x:eyebrows-left-down": 1, "x:eyebrows-right-down": 1, "x:eye-left-slit": .25, "x:eye-right-slit": .25}
SCARED = {**HATER, "x:eyebrows-left-down": 0, "x:eyebrows-right-down": 0, "x:eye-left-slit": 0, "x:eye-right-slit": 0, "x:mouth-open": .8, "x:eyebrows-left-up": .9, "x:eyebrows-right-up": .9, "x:eye-left-opened-up": .8, "x:eye-right-opened-up": .8}
WOMAN = {"macrodetails_caucasian-female-young": 1, "macrodetails_universal-female-young-averagemuscle-averageweight": 1}


def link(o, parent=None):
    bpy.context.scene.collection.objects.link(o)
    if parent: o.parent = parent
    return o


def empty(at=(0, 0, 0), turn=0):
    e = link(bpy.data.objects.new("group", None)); e.location, e.rotation_euler = at, (0, 0, turn); return e


def cast(f):
    """A figure turned into plain meshes that many copies can share; hair curves are left out."""
    dg = bpy.context.evaluated_depsgraph_get(); out = []
    for o in f.objs:
        if o.type == "MESH":
            for x in o.modifiers:
                if x.type == "SUBSURF": x.levels = x.render_levels = min(x.levels, 1 if o.name.startswith("outfit") else 0)
            bpy.context.view_layer.update(); out.append(bpy.data.objects.new("cast", bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)))
        o.hide_render = True
    return out


def grid(P, m, name="grid"):
    """A smooth sheet from an array of points shaped (rows, columns, 3)."""
    r, c = P.shape[:2]; i = np.arange(r * c).reshape(r, c)
    return mesh(name, P.reshape(-1, 3), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), m)


def lathe(profile, m, n=48, flutes=0, name="lathe"):
    """Turns (radius, height) pairs round the z axis; flutes cuts column grooves."""
    a = np.linspace(0, TAU, n + 1); cut = 1 - .075 * np.abs(np.sin(a * flutes / 2)) if flutes else np.ones(n + 1)
    return grid(np.array([np.stack([r * cut * np.cos(a), r * cut * np.sin(a), np.full(n + 1, z)], -1) for r, z in profile]), m, name)


def soft(o, steps):
    """Bends a mesh through [(seconds, vertices), ...]."""
    if not o.data.shape_keys: o.shape_key_add(name="base")
    for i, (t, co) in enumerate(steps):
        k = o.shape_key_add(name="k"); k.data.foreach_set("co", np.asarray(co, "f4").ravel())
        for j in (i - 1, i, i + 1):
            if 0 <= j < len(steps): k.value = float(j == i); k.keyframe_insert("value", frame=frame(steps[j][0]))
    linear_keys(o)


def linear_keys(o):
    for l in o.data.shape_keys.animation_data.action.layers:
        for s in l.strips:
            for b in s.channelbags:
                for c in b.fcurves:
                    for z in c.keyframe_points: z.interpolation = "LINEAR"


# ---------- buildings ----------
def marble(c=(.66, .60, .50)):
    return stone(c)


def column(at, h, m, r=None, src={}):
    r = r or h * .095; o = lathe([(r * (1 - .22 * z ** 1.4), z * h * .93) for z in np.linspace(0, 1, 9)], m, 160, 20, "column"); o.location = at
    c = lathe([(r * .80, h * .93), (r * .84, h * .94), (r * 1.18, h * .965)], m, 48); c.location = at
    b = box((r * 2.5, r * 2.5, h * .035), (at[0], at[1], at[2] + h * .9825), m, .01); return [o, c, b]


def temple(at, s=1, nx=6, ny=9, m=None):
    """A Doric temple facing -Y; s is the column height in metres."""
    e = empty(at); m = m or marble(); paint = mat("paint", (.10, .15, .30), .8); g = .52 * s; W, L = g * (nx - 1), g * (ny - 1); made = []
    for i in range(3): made.append(box((W + s * (.62 - .14 * i), L + s * (.62 - .14 * i), .09 * s), (0, L / 2, (i + .5) * .09 * s), m, .01 * s))
    z = .27 * s; proto = column((0, 0, 0), s, m); spots = [(i * g - W / 2, y) for i in range(nx) for y in (0, L)] + [(x, j * g) for j in range(1, ny - 1) for x in (-W / 2, W / 2)]
    for x, y in spots:
        for o in proto: c = o.copy(); c.location = Vector(o.location) + Vector((x, y, z)); link(c, e)
    for o in proto: bpy.data.objects.remove(o)
    t = z + s; made += [box((W + .26 * s, L + .26 * s, .16 * s), (0, L / 2, t + .08 * s), m, .01 * s), box((W + .22 * s, L + .22 * s, .15 * s), (0, L / 2, t + .235 * s), m, .005), box((W + .42 * s, L + .42 * s, .05 * s), (0, L / 2, t + .335 * s), m, .01 * s)]
    for i in range(nx * 2 - 1): made.append(box((.10 * s, .03 * s, .145 * s), (i * g / 2 - W / 2, -.12 * s, t + .235 * s), paint, 0))
    made.append(box((W * .8, L * .8, s), (0, L / 2, z + s / 2), mat("cella", (.10, .07, .05), .9), 0))
    w, h, l0, l1, b = W / 2 + .24 * s, .16 * (W + .4 * s), -.24 * s, L + .24 * s, t + .36 * s
    made.append(mesh("roof", [(-w, l0, b), (w, l0, b), (0, l0, b + h), (-w, l1, b), (w, l1, b), (0, l1, b + h)], [(0, 1, 2), (5, 4, 3), (1, 4, 5, 2), (0, 2, 5, 3)], m, False))
    for sg in (-1, 1):  # raking cornice
        q = box((math.hypot(w, h) + .05 * s, .1 * s, .05 * s), (sg * w / 2, l0 - .03 * s, b + h / 2 + .02 * s), m, .005); q.rotation_euler = (0, sg * math.atan2(h, w), 0); made.append(q)
    for o in made: o.parent = e
    return e


def cypress(at, h, m, seed=0):
    from mathutils import noise
    P = []
    for i in range(30):
        s = i / 29; r = .13 * h * math.sin(min(s * 4, 1.57)) * (1 - s) ** .7
        P.append([(r * k * math.cos(a), r * k * math.sin(a), h * (.04 + .96 * s)) for a in np.linspace(0, TAU, 30) for k in [1 + .45 * noise.noise(Vector((math.cos(a) * 2.5, math.sin(a) * 2.5, s * 14 + seed * 9)))]])
    o = grid(np.array(P), m, "cypress"); o.location = at; return o


def town(seed=2, at=(0, 26, 0), n=110, m=None, wide=34, warm=0):
    """Plaster houses with tiled roofs climbing a hill, a temple on top."""
    from mathutils import noise
    r = np.random.default_rng(seed); X, Y, Z = at
    hill = lambda x, y: 9.5 * math.exp(-((x / 17) ** 2 + ((y - 34) / 17) ** 2)) + .5 * noise.noise(Vector((x * .12, y * .12, 3)))
    g = np.linspace(-60, 60, 160); k = np.linspace(-1, 90, 130)
    o = grid(np.array([[(x, y, hill(x, y)) for x in g] for y in k]), mat("hill", (.21, .19, .10), .95, bump=.8, scale=4, vary=.4)); o.location = at
    walls = [plaster(c) for c in ((.62, .54, .42), (.52, .42, .30), (.68, .62, .52))]; tile = mat("tiles", (.34, .13, .06), .85, bump=1, scale=9, stretch=(4, .5, 1)); dark = mat("window", (.03, .02, .015), .9)
    for i in range(n):
        x, y = r.uniform(-wide, wide), r.uniform(1, 27); w, d, h = r.uniform(2, 3.6), r.uniform(2, 3), r.uniform(1.8, 3.2); z = hill(x, y); b, ro = h, .5 * r.uniform(.7, 1.1); e = empty((X + x, Y + y, Z + z - .8), r.normal(0, .15))
        box((w, d, h + .8), (0, 0, (h + .8) / 2), walls[i % 3], .03).parent = e; V = [(sx * (w / 2 + .15), sy * (d / 2 + .18), h + .75) for sx in (-1, 1) for sy in (-1, 1)] + [(-w / 2 - .15, 0, h + .8 + ro * 1.6), (w / 2 + .15, 0, h + .8 + ro * 1.6)]
        mesh("roof", V, [(0, 2, 5, 4), (3, 1, 4, 5), (1, 0, 4), (2, 3, 5), (0, 1, 3, 2)], tile, False).parent = e
        for q in (-.25, .22): box((.35, .06, .55 if q < 0 else 1.1), (q * w, -d / 2 - .01, .8 + (h * .62 if q < 0 else .55)), mat("lit", (1, .5, .18), .9, emit=warm) if warm and r.random() < .5 else dark, 0).parent = e
    temple((X, Y + 29, Z + hill(0, 30) - .4), 3.4, 6, 8, m); t = mat("cypress", (.018, .035, .015), .95, bump=1, scale=30)
    for i in range(26):
        x, y = r.uniform(-20, 20), r.uniform(0, 30); cypress((X + x, Y + y, Z + hill(x, y) - .2), r.uniform(2.5, 5), t, i)


def plinth(s=None):
    s = s or stone((.60, .55, .46)); return [box((1.0, .9, .95), (0, 0, .60), s, .025), box((1.25, 1.15, .16), (0, 0, .08), s, .02), box((1.2, 1.1, .14), (0, 0, 1.13), s, .025)]


def square(night=True, back=True):
    """The town square: paving, a colonnade behind and the light of the hour. The plinth stands in the middle."""
    n = 300; g = np.linspace(-14, 14, n); X, Y = np.meshgrid(g, g); gap = np.minimum(np.abs((X + .55 * (np.floor(Y / .8) % 2)) % 1.1 - .55), np.abs(Y % .8 - .4))
    m = mat("paving", (.13, .12, .13) if night else (.42, .35, .26), .75, bump=.6, scale=16, vary=.3); o = grid(np.stack([X, Y, .008 * RNG.normal(size=(n, n)) * 0], -1), m, "ground"); flags(m)
    if back:
        s = stone((.35, .34, .36) if night else (.62, .55, .44))
        for x in np.arange(-7.5, 7.6, 1.5): column((x, 6, .3), 3.6, s, .27)
        box((18, 1.0, .6), (0, 6, 4.2), s, .02); box((18, 1.3, .16), (0, 6, 4.58), s, .02); box((18, 5, .3), (0, 7.8, .15), s, .02); box((18, .3, 4), (0, 9.5, 2), plaster((.12, .11, .13) if night else (.50, .24, .14)), 0)
    if night:
        world((.010, .018, .045), (.035, .035, .065), 1); light("SPOT", (-3.4, -4.6, 6.4), (0, 0, 1.6), 2300, (.68, .80, 1), .2, angle=46); light("AREA", (3.2, 2.6, 3.4), (0, 0, 2), 230, (.50, .65, 1), 1); light("AREA", (2.6, -2.8, .8), (.4, 0, 1.6), 55, (1, .56, .26), .5)
    else:
        world((.20, .38, .66), (.86, .74, .58), .75, .52, .2); light("SUN", (-6, -5, 5.5), (0, 0, 0), 4.4, (1, .84, .62), .8)
    return o


def flags(m):
    """Dark joints between paving slabs."""
    n, l = m.node_tree.nodes, m.node_tree.links; co, br, mx, bp = [n.new("ShaderNode" + k) for k in ("TexCoord", "TexBrick", "Mix", "Bump")]; b = n["Principled BSDF"]
    br.inputs["Scale"].default_value, br.inputs["Mortar Size"].default_value, br.inputs["Brick Width"].default_value, br.inputs["Row Height"].default_value = 1, .012, 1.1, .75
    br.inputs["Color1"].default_value, br.inputs["Color2"].default_value, br.inputs["Mortar"].default_value = (1, 1, 1, 1), (.72, .72, .72, 1), (.22, .22, .22, 1)
    l.new(co.outputs["Object"], br.inputs["Vector"]); mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"; mx.inputs[0].default_value = 1; l.new(b.inputs["Base Color"].links[0].from_socket, mx.inputs[6]); l.new(br.outputs["Color"], mx.inputs[7]); l.new(mx.outputs[2], b.inputs["Base Color"])


# ---------- people and bronze ----------
def fists(v, l=(70, 80, 50), r=(70, 80, 50)):
    return H.curl(v, "L", l, (22, 26, 26)) | H.curl(v, "R", r, (22, 26, 26))


def kilt(f, m):
    """A pleated wrap that follows the hips and hangs clear of both legs, also from the side."""
    arm = H.SKIN[:, [i for b, i in H.BONES.items() if any(q in b for q in ("arm", "wrist", "finger", "metacarpal"))]].sum(1) > .3
    bv = BVHTree.FromPolygons([Vector(q) for q in f.p], [tuple(map(int, q)) for q in f.faces if not arm[q].any()]); r0 = f.at("root"); n = 180; A_ = np.linspace(0, TAU, n, endpoint=False); mid = [bv.ray_cast(Vector((r0[0], y, r0[2] + .02)), Vector((0, s, 0)))[0].y for y, s in ((-.5, 1), (.5, -1))]; c = (r0[0], sum(mid) / 2); K = []
    for i in range(11):
        z = r0[2] + .10 - .036 * i; r = []
        for a in A_: d = Vector((math.cos(a), math.sin(a), 0)); o = Vector((*c, z)); h = bv.ray_cast(o + d * .33, -d, .33)[0]; r.append((h - o).dot(d) if h else 0)
        r = np.array(r); r = np.maximum(r, K[-1] if K else 0); K.append(r)
    K = np.array(K)
    for q in range(1, 11):  # taut between the legs
        for _ in range(10): K[q] = np.maximum(K[q], (np.roll(K[q], 1) + np.roll(K[q], -1)) / 2 * .999)
    for _ in range(4): K = (np.roll(K, 1, 1) + 2 * K + np.roll(K, -1, 1)) / 4
    P = []
    for i in range(11): q = K[i] + .007 + .0022 * i + (.0015 + .0016 * i) * np.sin(A_ * 26 + .9 * np.sin(A_ * 3)); P.append(np.stack([c[0] + q * np.cos(A_), c[1] + q * np.sin(A_), np.full(n, r0[2] + .10 - .036 * i) + .010 * np.sin(A_ * 2 + 1) * i / 10], -1))
    P = np.array(P); o = grid(np.concatenate([P, P[:, :1]], 1), m, "kilt"); x = o.modifiers.new("t", "SOLIDIFY"); x.thickness = .006; subdiv(o, 1); f.objs.append(o)


def hero():
    """The statue: one foot forward and closed hands, like early Greek figures of athletes."""
    f = statue({**STAND, **fists(H.shape(FIGHTER)), "head": (5, 0, 0), "upperleg01.L": (-9, 0, 3), "lowerleg01.L": (4, 0, 0), "upperleg01.R": (7, 0, -3)}); kilt(f, bronze()); return f


ON_PLINTH = 1.20


def raised(turn=0, s=1.15):
    return hero().move((0, 0, ON_PLINTH - .01), turn, s)


def athlete(pose, wreath=False, targets=FIGHTER):
    f = Figure(targets, pose, brow("006"), "young_caucasian_male"); kilt(f, cloth("linen", (.62, .54, .40))); f.hair(30000, SCALP, .026, hair_mat(.9), curl=.0045)
    if wreath: crown_on(f)
    return f


def man(pose, color=(.36, .30, .22), targets=LEAN, beard=0, hm=None, hair=True, skin="middleage_caucasian_male", **k):
    f = Figure(targets, pose, {TUNIC: cloth("tunic", color), **brow("006")}, skin, **k); hm = hm or hair_mat(.9)
    if beard: f.hair(32000, BEARD, beard, hm, curl=.002)
    if hair: f.hair(26000, SCALP, .035, hm)
    return f


def hater(pose, targets=HATER, **k):
    return man(pose, (.30, .24, .17), targets, .024, **k)


def leafy(P, N, m, size=.034):
    """Olive leaves along a line of points; N points away from the ring."""
    V, F = [], []
    for i in range(len(P)):
        t = Vector(P[(i + 1) % len(P)]) - Vector(P[i - 1]); t.normalize(); n = Vector(N[i]); u = t.cross(n)
        for sg in (-1, 1):
            d = (t * .85 + u * sg * RNG.uniform(.35, .8) + n * RNG.uniform(.05, .45)).normalized(); w = d.cross(n).normalized() * size * .17; L = size * RNG.uniform(.8, 1.15); p, b = Vector(P[i]), len(V)
            V += [p, p + d * L * .4 + w + n * .002, p + d * L * .4 - w + n * .002, p + d * L * .75 + w * .75, p + d * L * .75 - w * .75, p + d * L - n * .003]; F += [(b, b + 1, b + 2), (b + 1, b + 3, b + 4, b + 2), (b + 3, b + 5, b + 4)]
    return mesh("leaves", V, F, m, False)


def olive(c=(.10, .14, .045)):
    return mat("olive", c, .5, vary=.35, scale=60)


def crown(r=.095, m=None, twigs=(.16, .10, .05)):
    a = np.linspace(0, TAU, 46, endpoint=False); P = np.stack([r * np.cos(a), r * np.sin(a), .012 + .004 * np.sin(a * 5)], -1); N = np.stack([np.cos(a) * .6, np.sin(a) * .6, np.full(46, .8)], -1)
    return [leafy(P, N, m or olive()), path_tube(P, .0035, mat("twig", twigs, .8), True)]


def crown_on(f):
    v, bv = BASE, f.bvh(); k = np.where((np.abs(v[:, 0]) < .15) & (v[:, 1] > 6.75) & (v[:, 1] < 7.05))[0]; tip = f.p[k[np.argmax(v[k, 2])]]; h = f.at("head", 0); P, N = [], []
    for a in np.linspace(0, TAU, 56, endpoint=False):
        d = Vector((math.cos(a), math.sin(a), 0)); c = Vector((h[0], h[1] - .055, tip[2] + .100 - .020 * d.y)); q = bv.ray_cast(c + d * .3, -d)[0] or c + d * .09; P.append(tuple(q + d * .016)); N.append(tuple(d))
    f.objs += [leafy(P, N, olive()), path_tube(P, .003, mat("twig", (.16, .10, .05), .8), True)]


def veil(f, m, low=.34, dome=False):
    """A cloth over the head and shoulders, open at the face."""
    from mathutils import noise
    dg = bpy.context.evaluated_depsgraph_get(); trees = [f.bvh()] + [BVHTree.FromObject(o, dg) for o in f.objs if o.name.startswith("outfit")]; h = f.at("head", 0); top = max(f.p[np.unique(f.faces), 2]) + (.08 if dome else .03); c = Vector((h[0], h[1] - .03, 0)); rows, n = [], 90
    for i in range(34):
        s = i / 33; z = top - (top - (h[2] - low)) * s ** 1.25; open_ = 0 if s < .06 else math.radians(np.interp(s, (.06, .16, .45, 1), (8, 44, 40, 24))); r = []
        for j in range(n):
            a = -math.pi / 2 + open_ + (TAU - 2 * open_) * j / (n - 1); d = Vector((math.cos(a), math.sin(a), 0)); o = c + Vector((0, 0, min(z, top - .035)))
            hit = [t.ray_cast(o + d * .27, -d, .27)[0] for t in trees]; r.append(max([.10] + [(q - o).dot(d) for q in hit if q]))
        rows.append((z, open_, r))
    K = np.array([r for _, _, r in rows])
    for _ in range(5): K[2:-1] = np.maximum(K[2:-1], (K[1:-2] + 2 * K[2:-1] + K[3:]) / 4); K[:, 1:-1] = np.maximum(K[:, 1:-1], (K[:, :-2] + 2 * K[:, 1:-1] + K[:, 2:]) / 4)
    if dome:  # seen from above and behind: round over the whole skull, no dips
        K = np.maximum(K, .118)
        for i, (z, _, _) in enumerate(rows): K[i] = np.minimum(K[i], .15 * math.sqrt(1 - max(0, 1 - (top - z) / .16) ** 2) + 9 * (top - z > .16))
    else:
        for i in range(8): K[i] = np.minimum(K[i], .128 * math.sqrt(1 - (1 - i / 8) ** 2))  # a rounded crown
    P = np.zeros((34, n, 3))
    for i, (z, open_, _) in enumerate(rows):
        a = -math.pi / 2 + open_ + (TAU - 2 * open_) * np.arange(n) / (n - 1); k = K[i] + .022 * min(1, i / 3) + .001 + .016 * (i / 33) * np.sin(a * 13 + 1.5 * np.sin(a * 3) + i * .05); P[i] = np.stack([c.x + k * np.cos(a), c.y + k * np.sin(a), np.full(n, z)], -1)
    o = grid(P, m, "veil"); x = o.modifiers.new("t", "SOLIDIFY"); x.thickness = .004; subdiv(o, 1); f.objs.append(o); return o


SEAT = {"upperleg01.L": (-78, 0, 7), "upperleg01.R": (-78, 0, -7), "lowerleg01.L": (76, 0, 0), "lowerleg01.R": (76, 0, 0)}


def priestess(pose, extra={}, dome=False):
    f = robed({**WOMAN, **extra}, pose, (.42, .36, .28), 0, False, skin="young_caucasian_female", eyes="grey"); f.hair(16000, SCALP, .03, hair_mat(.85), curl=.003); veil(f, cloth("veil", (.30, .035, .03)), dome=dome); return f


# ---------- whip and ropes ----------
def tube(P, r, sides=7):
    """Ring points round a line; r may differ per point."""
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; u = np.cross(T, [.13, .97, .2]); u /= np.linalg.norm(u, axis=1, keepdims=True) + 1e-9; w = np.cross(T, u)
    a = np.linspace(0, TAU, sides + 1); r = np.broadcast_to(r, len(P))[:, None, None]
    return P[:, None] + r * (np.cos(a)[None, :, None] * u[:, None] + np.sin(a)[None, :, None] * w[:, None])


def rope(D, lines, r, m):
    """A rope that moves through lines(t), a function giving its points at a time."""
    T = np.arange(0, D + STEP[0] / 30 + .01, 1 / 30 * max(1, STEP[0] // 2)); o = grid(tube(lines(0), r), m, "rope"); soft(o, [(t, tube(lines(t), r)) for t in T]); return o


def whip(D, hand, aim, m, length=1.9, n=34, blocked=None, floor=.012):
    """Simulates the lash behind a moving hand. hand(t) and aim(t) give the grip and the way the handle points."""
    seg, sub = length / n, 10; dt = 1 / 30 / sub; h, d = np.array(hand(0)), np.array(aim(0)); x = np.array([h + d * seg * min(i, 5) + np.array([.02 * i, 0, -seg * max(i - 5, 0)]) for i in range(n + 1)]); x[:, 2] = np.maximum(x[:, 2], floor); old, out = x.copy(), []
    for k in range(-40 * sub, int((D + .4) * 30) * sub + 1):
        t = max(k * dt, 0)
        if k >= 0 and k % sub == 0: out.append(x.copy())
        v = (x - old) * .996; v *= np.minimum(1, .12 / (np.linalg.norm(v, axis=1, keepdims=True) + 1e-9)); old = x.copy(); x = x + v; x[:, 2] -= 9.8 * dt * dt
        h, d = np.array(hand(t)), np.array(aim(t))
        for _ in range(12):
            for i in range(6): x[i] = h + d * seg * i
            for a in (0, 1):
                e = x[a + 1::2] - x[a:-1:2][:len(x[a + 1::2])]; L = np.linalg.norm(e, axis=1, keepdims=True) + 1e-9; c = e * (1 - seg / L) * .5; x[a:-1:2][:len(c)] += c; x[a + 1::2] -= c
            if blocked: x = blocked(x)
            low = x[:, 2] < floor; x[low, 2] = floor; old[low, :2] = old[low, :2] * .5 + x[low, :2] * .5
    r = np.r_[np.full(6, .013), np.linspace(.0085, .003, n - 5)]; o = grid(tube(out[0], r), m, "whip"); s = STEP[0]; soft(o, [(i / 30, tube(out[i], r)) for i in range(0, len(out), s)]); return o


def grip(f, pose):
    """World place of the right fist and the way the forearm points, for a pose of a figure that was moved."""
    t = H.matrices(f.v, pose)[1]; stage.FRAME[:] = f.frame; a, b = [f.root.matrix_world @ Vector(B(np.array([q]))[0]) for q in (t["finger3-1.R"][0], t["lowerarm01.R"][0])]; return np.array(a), np.array((a - b).normalized())


def between(times, values):
    v = np.array(values); return lambda t: np.array([np.interp(t, times, v[:, i]) for i in range(3)])


# ---------- sea and ship ----------
def sea_top(D, m=None, size=(60, 70), at=(0, 24, 0), amp=.10, n=330, seed=1, every=.2, near=2.2):
    r = np.random.default_rng(seed); u = np.linspace(-1, 1, n); w = np.linspace(0, 1, n); X, Y = np.meshgrid(np.sign(u) * np.abs(u) ** 1.7 * size[0] / 2, w ** near * size[1] - 6); W = []
    for i in range(34): L = .35 * 1.13 ** i; a = r.normal(1.2, .75); k = TAU / L; W.append((k * math.cos(a), k * math.sin(a), math.sqrt(9.8 * k) * .8, r.uniform(0, TAU), amp * .16 * L ** .75))
    cell = np.gradient(Y, axis=0) + .02
    def at_time(t):
        z = sum(h * np.clip(TAU / math.hypot(kx, ky) / cell / 3, 0, 1) * (np.exp(np.sin(kx * X + ky * Y - om * t + ph) - 1) * 2 - .9) for kx, ky, om, ph, h in W); return np.stack([X, Y, z], -1)
    m = m or mat("water", (.008, .035, .05), .07, bump=.22, scale=9); o = grid(at_time(0), m, "sea"); o.location = (at[0], at[1] - 24, at[2]); soft(o, [(t, at_time(t)) for t in np.arange(0, D + STEP[0] / 30 + every, every)]); return o


def ship(at, turn=0, s=1, D=None):
    """A small Greek boat with a high stern and an eye on the bow, which points to +X. Its parts hang on one empty."""
    e = empty(at, turn); e.scale = (s,) * 3; wd = mat("planks", (.17, .085, .04), .7, bump=.8, scale=18, stretch=(.25, 4, 6)); V = np.zeros((61, 17, 3))
    for i in range(61):
        t = i / 30 - 1; w = .72 * max(1 - abs(t) ** 2.8, 0) ** .75 + .015; up = .62 + (.75 * max(-t, 0) ** 4 + .38 * max(t, 0) ** 4); keel = -.32 + .75 * abs(t) ** 5
        for j in range(17): a = math.pi * j / 16; V[i, j] = (t * 2.9, -w * math.copysign(abs(math.cos(a)) ** .7, math.cos(a)), up - (up - keel) * math.sin(a) ** .8)
    h = grid(V, wd, "hull"); q = h.modifiers.new("t", "SOLIDIFY"); q.thickness = .05; h.parent = e; red = mat("rail", (.24, .035, .02), .6)
    for j in (0, 16): path_tube([tuple(V[i, j]) for i in range(0, 61, 3)], .042, red).parent = e
    path_tube([(-2.8, 0, 1.2), (-3.0, 0, 1.6), (-2.85, 0, 2.0), (-2.5, 0, 2.05)], .05, red).parent = e; path_tube([(2.8, 0, .85), (3.05, 0, 1.12), (3.05, 0, 1.4)], .05, red).parent = e
    for x in (-1.6, -.5, .6, 1.6): box((.22, 1.15, .05), (x, 0, .36), wd, .01).parent = e
    box((4.2, .86, .04), (0, 0, .02), wd, .01).parent = e
    for sg in (-1, 1):  # the painted eye
        i = 53; p, n_ = Vector(V[i, 3 if sg < 0 else 13]), Vector((.42, sg, .05)).normalized(); rot_ = n_.to_track_quat("Z", "Y")
        for rad, c, off in ((.115, (.75, .70, .60), .035), (.062, (.02, .02, .02), .040)): d = lathe([(rad, 0), (rad * .7, .010), (.001, .012)], mat("eyepaint", c, .6), 28); d.location, d.rotation_mode, d.rotation_quaternion = p + n_ * off, "QUATERNION", rot_; d.scale = (1.5, 1, 1); d.parent = e
    if D:  # rides the waves
        for t in np.arange(0, D + .5, .25): e.location = Vector(at) + Vector((0, 0, .035 * math.sin(t * 2.1))); e.rotation_euler = (.035 * math.sin(t * 1.7 + 1), .022 * math.sin(t * 2.3), turn); e.keyframe_insert("location", frame=frame(t)); e.keyframe_insert("rotation_euler", frame=frame(t))
    return e


def aboard(e, f, at, turn=0, tilt=(0, 0), s=1):
    f.move(at, turn, s, tilt); f.root.parent = e; return f


# ---------- fire ----------
def fire(at, s, D, power=60, tongues=9, seed=3):
    r = np.random.default_rng(seed); m = bpy.data.materials.new("fire"); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear()
    o, mx, tr, em, lw, co, sx, ra = [n.new("ShaderNode" + k) for k in ("OutputMaterial", "MixShader", "BsdfTransparent", "Emission", "LayerWeight", "TexCoord", "SeparateXYZ", "ValToRGB")]
    lw.inputs["Blend"].default_value = .35; l.new(lw.outputs["Facing"], mx.inputs[0]); l.new(em.outputs[0], mx.inputs[1]); l.new(tr.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], o.inputs[0]); l.new(co.outputs["Generated"], sx.inputs[0]); l.new(sx.outputs["Z"], ra.inputs[0]); l.new(ra.outputs[0], em.inputs[0])
    ra.color_ramp.elements[0].color, ra.color_ramp.elements[1].color = (1, .40, .06, 1), (1, .09, .008, 1); em.inputs[1].default_value = 1.5
    T = np.arange(0, D + .3, .1); S = np.linspace(0, 1, 14); a = np.linspace(0, TAU, 13)
    for i in range(tongues):
        b = r.normal(0, .16, 2) * s; h0, ph, w0 = s * r.uniform(.45, 1), r.uniform(0, 9), s * r.uniform(.07, .13)
        def shape_(t):
            h = h0 * (1 + .28 * math.sin(t * 11 + ph) + .16 * math.sin(t * 19 + 2 * ph)); w = w0 * np.sin(np.pi * np.clip(S, .02, 1) ** .55) + .001; cx = b[0] * (1 - .6 * S) + s * .10 * S ** 1.5 * np.sin(5 * S - t * 9 + ph); cy = b[1] * (1 - .6 * S) + s * .08 * S ** 1.5 * np.cos(4 * S - t * 8 + ph)
            return np.stack([cx[:, None] + w[:, None] * np.cos(a), cy[:, None] + w[:, None] * np.sin(a), (S * h)[:, None].repeat(13, 1)], -1)
        q = grid(shape_(0), m, "flame"); q.location = at; q.visible_shadow = False; soft(q, [(t, shape_(t)) for t in T])
    d = bpy.data.lights.new("l", "POINT"); d.color, d.shadow_soft_size = (1, .50, .18), .12 * s; k = link(bpy.data.objects.new("l", d)); k.location = Vector(at) + Vector((0, -.05, .45 * s))
    for t in T: d.energy = power * r.uniform(.78, 1.15); d.keyframe_insert("energy", frame=frame(t))
    return k


# ---------- carved stone, papyrus ----------
def letters(rows, w, h, size, step=None, wobble=0, font=FONT, seed=2):
    """Greek capitals on a black picture. step sets one letter per square of a grid, as on official stones."""
    r = np.random.default_rng(seed); im = Image.new("L", (w, h)); d = ImageDraw.Draw(im); f = ImageFont.truetype(font, size); y = h * .09
    for row in rows:
        x = w * .09
        for c in row: d.text((x + r.normal(0, wobble), y + r.normal(0, wobble)), c, 255, f); x += step or f.getlength(c) + size * .10 + r.normal(0, wobble)
        y += (step or size * 1.0) * (1.12 if step else 1.32)
    return im


def carved(rows, w, h, t, px, size, step, m, depth=.010, seed=2):
    """A stone slab standing on z=0 with letters cut into its -Y face."""
    from mathutils import noise
    nx, nz = px, int(px * h / w); L = np.asarray(letters(rows, nx, nz, size, step, .8, seed=seed).filter(ImageFilter.GaussianBlur(px / 640)), "f4") / 255; u, v = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(-1, 1, nz)); wob = np.array([[noise.fractal(Vector((a * 3, b * 4, seed)), 1, 2, 5) for a in u[0, ::4]] for b in v[::4, 0]]).repeat(4, 0).repeat(4, 1)[:nz, :nx]
    edge = np.clip((1 - np.maximum(np.abs(u), 1 - (1 - np.abs(v)) * h / w)) * 30, 0, 1) ** .5; y = -t / 2 * (.96 + .04 * edge) - wob * .004 + L * depth; P = np.stack([u * w / 2, y, (1 - v) * h / 2], -1); o = grid(P[::-1], m, "carved"); box((w * .995, t * .9, h * .995), (0, t * .03, h / 2), m, .004).parent = o; return o
