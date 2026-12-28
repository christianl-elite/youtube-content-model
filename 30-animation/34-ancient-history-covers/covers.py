"""Renders the ancient history covers. python covers.py OUTDIR tall|wide|both [--draft|--large] [names...]

Tall covers are 720x1280 unless --large asks for 1080x1920, which takes several minutes each on four cores.
"""
import pathlib, sys
from stage import *
import bmesh
from mathutils import Matrix

ROBE = "outfit_mindfront_kimono"
TUNIC = "outfit_wdg_mycenaean_tunic"
U = "macrodetails_universal-male-"
MERCHANT = {**H.MAN, U + "young-averagemuscle-maxweight": .45, U + "old-averagemuscle-averageweight": .55, "nose_nose-hump-incr": .5, "x:eyebrows-left-down": .35, "x:eyebrows-right-down": .35}
LEAN = {**H.MAN, U + "young-averagemuscle-averageweight": 1, "nose_nose-hump-incr": .3}
FIGHTER = {**H.MAN, U + "young-maxmuscle-averageweight": 1, "nose_nose-greek-incr": .8, "chin_chin-width-incr": .5}
STAND = {"upperarm01.L": (0, 0, -32), "upperarm01.R": (0, 0, 32)}
COVERED = lambda x, y, z: (y < 5.0) & (y > -7.2) & (np.abs(x) < 2.6) & ~((np.abs(x) < .75) & (y > 2.6) & (z > 0))


def brow(i="008"):
    return {f"eyebrows_eyebrow{i}": mat("brow", (1, 1, 1), .8, tex=f"{H.A}/textures/eyebrows_eyebrow{i}.png", alpha=True)}


def robed(targets, pose, color, beard=.05, hair=True, reach=(), hm=None, **k):
    f = Figure(targets, pose, {ROBE: cloth("robe", color), **brow()}, reach=reach, cover=COVERED, relax=3, **k)
    hm = hm or hair_mat()
    if beard: f.hair(26000, BEARD, beard, hm, gravity=.9, curl=.0032)
    if hair: f.hair(30000, SCALP, .032, hm, curl=.005)
    return f


def sand(color=(.55, .34, .17)):
    return mat("sand", color, .95, bump=.6, scale=90, vary=.12)


def ingot(at, m, s=1, turn=0):
    """Bun ingot: a flat-topped, rough round cake of copper."""
    from mathutils import noise
    v, f, n, R = [], [], 48, 14
    for i in range(R + 1):
        t = i / R; r, z = (t * 2, .0) if t < .5 else (math.cos((t - .5) * math.pi), -.42 * math.sin((t - .5) * math.pi))
        for j in range(n):
            a = 6.2832 * j / n; w = 1 + .10 * noise.noise(Vector((math.cos(a) * 1.5, math.sin(a) * 1.5, z * 3 + s)))
            v.append((r * w * math.cos(a), r * w * math.sin(a), z + .06 * noise.fractal(Vector((r * w * math.cos(a) * 3, r * w * math.sin(a) * 3, s)), 1, 2, 5)))
    for i in range(R):
        for j in range(n):
            f.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
    o = mesh("ingot", v, f, m); o.scale, o.location, o.rotation_euler = (.13 * s,) * 3, at, (0, 0, turn)
    return o


def copper():
    return mat("copper", (.60, .20, .09), .42, 1, bump=.6, scale=30, vary=.35, dirt=((.06, .10, .08), -.05, 1.2))


def plaster(c=(.42, .27, .16)):
    return mat("plaster", c, .95, bump=.8, scale=14, vary=.18)


def stone(c=(.62, .57, .48)):
    return mat("stone", c, .6, bump=.4, scale=30, vary=.15, dirt=((.22, .18, .13), .0, 1.0))


# ---------- Ea-nasir ----------
def copper_monolith(wide, close=False):
    world((.02, .015, .012), (.05, .025, .012), 1)
    light("SPOT", (0, 3.2, .2), (0, 9, 3.2), 6000, (1, .33, .08), 1, angle=100); box((60, .2, 30), (0, 9, 10), plaster((.30, .16, .09)), 0)
    t = tablet(2.4, 4.3, .8, 15, res=620); t.location = (0, 1.5, 0)
    ground(16, mat("floor", (.10, .055, .03), .8, bump=.5, scale=20), .03)
    if close:
        f = robed(MERCHANT, STAND, (.33, .025, .018)).move((.0 if not wide else -.95, -.5, 0), .12 if wide else 0)
        light("AREA", (.6, -2.8, 1.9), (f.root.location.x, -.5, 1.6), 38, (1, .8, .6), .5); light("AREA", (-2.4, -2.6, 2.9), (0, 0, 1.4), 170, (1, .72, .45), 1.2); light("AREA", (2.4, .3, 2.6), (0, -.4, 1.4), 120, (1, .45, .18), .8)
        light("SPOT", (0, -3.5, 5.5), (0, 1.5, 2.6), 900, (1, .62, .34), .4, angle=62)
        camera((.05, -3.0, 1.25), (0, 0, 1.72), 34, (0, -.6, 1.6), 2.8) if not wide else camera((.1, -2.9, 1.45), (.0, 0, 1.72), 33, (-.9, -.6, 1.6), 2.8)
    else:
        f = robed(MERCHANT, STAND, (.05, .09, .15), beard=0).move((0 if not wide else -1.5, -.9, 0), math.pi)
        light("SPOT", (-1.5, -4, 5.5), (0, 1.5, 2.2), 1500, (1, .60, .30), .3, angle=60); light("AREA", (3, 1, 3), (0, -.8, 1), 90, (1, .4, .15), 1)
        camera((.2, -6.2, .9), (0, 0, 2.0), 36) if not wide else camera((-.3, -5.2, 1.0), (-.2, 0, 1.95), 34)


def copper_monolith_close(wide): copper_monolith(wide, True)


def copper_doorway(wide, close=False):
    world((.012, .02, .035), (.01, .012, .02), 1)
    w = plaster(); W, D = 9, .5
    for sz, at in (((W, D, 6), (-W / 2 - .62, 0, 3)), ((W, D, 6), (W / 2 + .62, 0, 3)), ((1.3, D, 4), (0, 0, 4.25))):
        box(sz, at, w, .03)
    box((1.7, .56, .16), (0, 0, 2.3), mat("wood", (.12, .06, .03), .8, bump=.7, scale=30, stretch=(1, 6, 6)), .02)
    box((4, .1, 4), (0, 3.2, 2), mat("room", (1, .55, .22), .9, emit=1.1), 0)
    ground(12, plaster((.25, .16, .10)), .03)
    f = robed(MERCHANT, H.curl(H.shape(MERCHANT), "L", (12, 18, 14)) | H.curl(H.shape(MERCHANT), "R", (12, 18, 14)) | {"neck01": (6, 0, 0)}, (.30, .035, .02), reach=(("L", (1.25, 2.5, 3.9), (.7, -.6, -.5)), ("R", (-1.25, 2.5, 3.9), (-.7, -.6, -.5)))).move((0, -.5, 0))
    c = copper(); ingot((0, -1.02, 1.16), c, 1.35)
    for i, (x, y, z) in enumerate(((.95, -.75, .08), (1.25, -.6, .08), (1.1, -.68, .19), (-1.05, -.7, .08))): ingot((x, y, z), c, 1.15, i)
    light("AREA", (0, 1.4, 2.3), (0, -1, 1), 160, (1, .62, .30), 1); light("AREA", (-1.8, -2.6, 2.2), (0, -.6, 1.3), 75, (1, .70, .45), .8); light("AREA", (2.5, -2.5, 3), (0, -.5, 1), 40, (.45, .6, 1), 1.5)
    camera((0, -3.3, 1.45), (0, 0, 1.28), 38, (0, -.8, 1.5), 4) if not wide else camera((.35, -2.75, 1.5), (.2, 0, 1.38), 38, (0, -.8, 1.5), 4)


def writer(nib, reed=(.42, -.12, .9), arm=(1, -.45, .12)):
    """A scribe's hand with its reed touching nib. The whole figure turns so that reed and forearm point the given ways."""
    v = H.shape(LEAN)
    pose = H.curl(v, "R", ((40, 42, 18), (48, 50, 25), (60, 62, 35), (68, 68, 38)), (28, 14, 8))
    f = Figure(LEAN, pose, {ROBE: cloth("robe", (.10, .07, .05))}, cover=COVERED, relax=3).move()
    edge = f.at("lowerarm01.R")[0] + .11  # keep the arm only: the turned body would block the tablet
    for o in f.objs:
        b = bmesh.new(); b.from_mesh(o.data)
        bmesh.ops.delete(b, geom=[q for q in b.verts if q.co.x > edge], context="VERTS"); b.to_mesh(o.data)
    tip = (f.w("finger1-3.R", 1) + f.w("finger2-3.R", 1)) / 2; web = f.w("finger2-1.R") * .75 + f.w("finger1-2.R") * .25

    def frame(a, b):
        a = a.normalized(); c = a.cross(b).normalized()
        return Matrix((a, c, a.cross(c))).transposed()
    turn = frame(Vector(reed), Vector(arm)) @ frame(web - tip, f.w("lowerarm01.R") - f.w("wrist.R")).inverted()
    d = Vector(reed).normalized(); nib = Vector(nib)
    f.root.matrix_world = Matrix.Translation(nib + d * .035 - turn @ tip) @ turn.to_4x4()
    path_tube([nib, nib + d * .1, nib + d * .16, nib + d * .24], .0045, mat("reed", (.52, .36, .14), .55, bump=.4, scale=60, stretch=(1, 1, .1)))
    return f


def copper_stylus(wide, close=False):
    world((.03, .035, .045), (.02, .015, .012), 1)
    s = 2.2 if close else 1.7
    t = tablet(.62 * s, 1.0 * s, .16 * s, 13, res=640, seed=9); t.rotation_euler = (math.radians(-38), 0, math.radians(6)); t.location = (-.02, .05, -.62 * s + .08)
    writer((.0, .02, .015))
    light("AREA", (-1.2, -.3, .75), (0, 0, 0), 26, (1, .72, .45), .25); light("AREA", (1.0, .8, 1.0), (0, 0, .1), 14, (.5, .65, 1), .5)
    (camera((-.1, -1.15, .75), (.02, 0, -.02), 48, (.03, -.02, .06), 4) if not wide else camera((-.27, -.95, .62), (-.01, 0, .02), 48, (.03, -.02, .06), 4))


def copper_stylus_close(wide): copper_stylus(wide, True)


def copper_messenger(wide):
    world((.30, .26, .34), (1.0, .42, .14), 1.0, .54, .16)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=9, location=(-24, 190, 21)); bpy.context.object.data.materials.append(mat("sun", (1, .72, .38), emit=9))
    ground(120, sand(), 1.1, .09, 420, (0, 40, -.45), .006)
    v = H.shape(LEAN)
    walk = {"upperleg01.L": (-24, 0, 0), "lowerleg01.L": (12, 0, 0), "upperleg01.R": (18, 0, 0), "lowerleg01.R": (30, 0, 0), "upperarm01.L": (14, 0, -34), "neck01": (14, 0, 0), "spine03": (5, 0, 0)} | H.curl(v, "R", (60, 65, 40), (10, 20, 20))
    f = robed(LEAN, walk, (.16, .11, .075), 0, reach=(("R", (-3.4, 1.4, .8), (-1, -.4, -.5)),)).move((0, 0, 0), math.pi)
    h = Vector(f.at("finger3-1.R")); x, y, z = -h.x, -h.y, h.z
    sk = cloth("sack", (.35, .22, .11), .6); pts = []
    for i in range(24):  # an empty sack hanging from the fist
        s = i / 23; r = .025 + .15 * math.sin(min(s * 2.2, 1.57)) * (1 - .25 * s)
        pts.append([(x + .01 + r * math.cos(a) * (1 + .22 * math.sin(3 * a + 5 * s)), y + .42 * r * math.sin(a) * (1 + .4 * math.sin(5 * a)), z - .02 - .55 * s + .03 * math.sin(2 * a) * s) for a in np.linspace(0, 6.2832, 40, endpoint=False)])
    P = np.array(pts); q = np.arange(24 * 40).reshape(24, 40)
    subdiv(mesh("sack", P.reshape(-1, 3), np.stack([q[:-1], np.roll(q, -1, 1)[:-1], np.roll(q, -1, 1)[1:], q[1:]], -1).reshape(-1, 4), sk), 1)
    light("SUN", (-3, 22, 4), (0, 0, 1), 6, (1, .66, .36), 1.2); light("AREA", (-3, -3, 3), (0, 0, 1), 90, (1, .75, .55), 2)
    camera((.1, -3.0, .7), (.14, 0, 1.0), 36, (0, 0, 1), 5) if not wide else camera((-.25, -2.7, .75), (-.3, 0, 1.05), 33, (0, 0, 1), 5)


def copper_tombstone(wide):
    world((.02, .055, .12), (.50, .24, .12), .9, .50, .3)
    t = tablet(1.0, 2.25, .34, 17, res=560, seed=11); t.rotation_euler = (math.radians(-7), math.radians(8), math.radians(-14)); t.location = (0, 0, -.35)
    ground(60, sand((.42, .26, .14)), .5, .14, 420, (0, 20, -.12), .008)
    b = plaster((.26, .16, .10))
    for i, (x, y, w, h) in enumerate(((-3.6, 9, 2.4, 1.6), (-5.6, 12, 2, 2.6), (3.4, 10, 1.7, 2.3), (5.8, 13, 3, 1.3), (1.6, 14, 1.8, 1.0), (8.5, 12, 1.8, 2.7), (-9, 13, 3, 1.5))):
        box((w, 1.2, h * 2), (x, y, 0), b, .12).rotation_euler = (0, .03 * (-1) ** i, .3 * i)
    light("SUN", (-7, -3, 3), (0, 0, 0), 2.6, (1, .55, .28), 1.5); light("AREA", (3, 2.5, 3), (0, 0, 1), 130, (.35, .55, 1), 1.5)
    camera((.2, -3.5, .55), (.12, 0, .98), 40, (0, 0, 1), 5) if not wide else camera((.5, -3.2, .55), (.35, 0, .95), 36, (0, 0, 1), 5)


# ---------- the statue ----------
def statue(pose=None, patina=0., reach=(), curls=True, targets=None):
    m = bronze(patina)
    f = Figure(targets or FIGHTER, pose or STAND, {}, body=m, level=2, reach=reach)
    v = f.v
    eyes = Figure.__new__(Figure)
    q, w, a = H.fit("eyes_high-poly", v)
    o = mesh("eyes", B(H.skin(q, w, f.mats)), np.split(a["faceVerts"], np.cumsum(a["faceSizes"])[:-1].astype(int)), mat("inlay", (.55, .62, .5), .35, .0, vary=.1)); f.objs.append(o)
    if curls:  # rows of snail curls, as on early classical bronzes
        p, n = f.scalp(9000, SCALP); keep = []
        for i in range(len(p)):
            if all(((p[i] - p[k]) ** 2).sum() > .0145 ** 2 for k in keep): keep.append(i)
        V, F = [], []
        for k in keep:
            z = Vector(n[k]); x = z.orthogonal().normalized(); y = z.cross(x); base = len(V); N, T = 44, 7
            for i in range(N):
                s = i / (N - 1); a_, r = s * 15, .0105 * (1 - s) + .0012; c = Vector(p[k]) + (x * math.cos(a_) + y * math.sin(a_)) * r + z * (.001 + .011 * s)
                out = (x * math.cos(a_) + y * math.sin(a_))
                V += [tuple(c + (out * math.cos(b) + z * math.sin(b)) * .0034) for b in np.linspace(0, 6.2832, T, endpoint=False)]
            F += [(base + i * T + j, base + i * T + (j + 1) % T, base + (i + 1) * T + (j + 1) % T, base + (i + 1) * T + j) for i in range(N - 1) for j in range(T)]
        f.objs.append(mesh("curls", V, F, m))
    c = Figure(FIGHTER if not targets else targets, pose or STAND, {}, body=m) if False else None
    return f


def loincloth(f, m):
    """A short wrapped cloth, so the figure suits every age rating."""
    bv = f.bvh(); c = f.at("root"); rows = []
    for i in range(9):
        z = c[2] + .10 - i * .045; r = []
        for a in np.linspace(0, 6.2832, 120, endpoint=False):
            d = Vector((math.cos(a), math.sin(a), 0)); h = bv.ray_cast(Vector((c[0], c[1], max(z, c[2] - .03))) + d * .22, -d)[0]
            q = max((Vector(h) - Vector((c[0], c[1], max(z, c[2] - .03)))).length if h else .12, .10) * (1 if abs(d.x) < .95 else .95)
            q = min(q, .235); w = 1 + .012 * i + (.004 + .0045 * i) / q * math.sin(a * 17 + .8 * math.sin(a * 3)); r.append((c[0] + d.x * (q * w + .006), c[1] + d.y * (q * w + .006), z + .012 * math.sin(a * 2 + 1) * i / 8))
        rows.append(r)
    P = np.array(rows); q = np.arange(9 * 120).reshape(9, 120)
    o = mesh("cloth", P.reshape(-1, 3), np.stack([q[:-1], np.roll(q, -1, 1)[:-1], np.roll(q, -1, 1)[1:], q[1:]], -1).reshape(-1, 4), m)
    x = o.modifiers.new("t", "SOLIDIFY"); x.thickness = .006; subdiv(o, 1); f.objs.append(o)


def sea(depth=.055):
    world((.02, .30, .34), (.002, .035, .055), .55, .62, .7)
    haze(depth, (.25, .85, .9), (40, 30, 14), (0, 9, 6), .55)


def bubbles(n, lo, hi):
    m = mat("bubble", (.7, 1, 1), .05, 0); m.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = .9
    for _ in range(n):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=RNG.uniform(.003, .011), location=[RNG.uniform(a, b) for a, b in zip(lo, hi)]); bpy.context.object.data.materials.append(m)


def statue_seabed(wide, close=False):
    sea(.05 if close else .045)
    f = statue({"head": (-10, 12, 0), "upperarm01.L": (0, 0, -30), "upperarm01.R": (0, 0, 30)}, .10); 
    if not close: loincloth(f, bronze(.12))
    f.move((0, 0, -.22 if not close else -1.32), 0, tilt=(math.radians(-6), math.radians(5)))
    ground(24, mat("seabed", (.20, .21, .16), .95, bump=.7, scale=40), .16, .5, 300, (0, 6, 0), .006)
    r = stone((.10, .12, .10))
    for i in range(9): ingot((RNG.uniform(-3, 3), RNG.uniform(1.2, 5), .05), r, RNG.uniform(2, 6), i)
    if close:
        light("SPOT", (-.6, -.7, 4.2), (0, 0, .3), 420, (.75, 1, .93), .06, angle=30); light("AREA", (.9, -1.1, .5), (0, 0, .35), 7, (.4, .9, 1), .6); light("AREA", (-1, -.9, .25), (0, 0, .3), 7, (1, .85, .6), .5)
        bubbles(26, (-.35, -.5, .1), (.35, .1, .85))
        c = (f.w("head") + f.w("head", 1)) / 2; o = Vector((c.x, c.y, c.z))
        camera(o + Vector((.03, -.98, .0)), o + Vector((0, 0, -.015)), 50, o + Vector((0, -.1, 0)), 5) if not wide else camera(o + Vector((.05, -.82, .02)), o + Vector((.04, 0, -.01)), 44, o + Vector((0, -.1, 0)), 5)
    else:
        for x in (-.5, .5): light("SPOT", (x, -.6, 7), (x * .3, .1, .6), 900, (.7, 1, .93), .1, angle=16)
        light("AREA", (-1.6, -2.4, 1.6), (0, 0, 1), 40, (.8, 1, .9), 1.2); light("AREA", (2, -1, 1), (0, 0, 1), 20, (.3, .8, 1), 1)
        bubbles(30, (-.8, -.8, .2), (.8, .3, 2.2))
        camera((.15, -2.75, .6), (.09, 0, .82), 40, (0, 0, 1), 6) if not wide else camera((.25, -2.35, .65), (.15, 0, .92), 34, (0, 0, 1), 6)


def statue_face_seabed(wide): statue_seabed(wide, True)


def boxer():
    v = H.shape(FIGHTER)
    fist = H.curl(v, "L", (75, 85, 55), (25, 30, 30)) | H.curl(v, "R", (75, 85, 55), (25, 30, 30))
    return statue({**fist, "upperleg01.L": (-14, 0, 6), "lowerleg01.L": (10, 0, 0), "upperleg01.R": (10, 0, -6)}, 0, (("L", (1.4, 4.2, 4.2), (1, -.7, -.2)), ("R", (-1.3, 5.2, 2.7), (-1, -.7, -.2))))


def statue_toppling(wide, close=False):
    world((.012, .02, .05), (.05, .045, .075), 1)
    f = boxer(); loincloth(f, bronze())
    f.move((-1.05, .25, .75), math.radians(62), 1.22, (math.radians(0), math.radians(0)))
    piv = bpy.data.objects.new("p", None); bpy.context.scene.collection.objects.link(piv); piv.location = (-.75, .25, .72); piv.rotation_euler = (0, math.radians(43), 0)
    f.root.location = (-.35, 0, .03); f.root.parent = piv
    box((1.0, 1.0, .72), (-1.15, .25, .36), stone(), .03); box((1.2, 1.2, .1), (-1.15, .25, .05), stone(), .02)
    v = H.shape(LEAN | {"x:mouth-open": .9, "x:eyebrows-left-up": .8, "x:eyebrows-right-up": .8, "x:eye-left-opened-up": .9, "x:eye-right-opened-up": .9})
    T_ = LEAN | {"x:mouth-open": .9, "x:eyebrows-left-up": .8, "x:eyebrows-right-up": .8, "x:eye-left-opened-up": .9, "x:eye-right-opened-up": .9}
    pose = {"neck01": (-14, 0, 0), "head": (-14, 0, 0), "spine03": (-9, 0, 0), "upperleg01.L": (-34, 0, 8), "lowerleg01.L": (48, 0, 0), "upperleg01.R": (16, 0, -8), "lowerleg01.R": (30, 0, 0)} | H.curl(v, "L", (10, 14, 10), (5, 5, 5)) | H.curl(v, "R", (65, 70, 45), (15, 20, 20))
    man = Figure(T_, pose, {TUNIC: cloth("tunic", (.36, .30, .22)), **brow("006")}, "young_caucasian_male", reach=(("L", (1.9, 7.9, 3.0), (1, -.5, 0)), ("R", (-2.5, 7.0, 1.2), (-1, -.5, 0))))
    hm = hair_mat(.9); man.hair(40000, BEARD, .022, hm, curl=.002); man.hair(30000, SCALP, .035, hm)
    man.move((.80, -.05, -.10), math.radians(-78))
    h = Vector(man.at("finger3-1.R")); h = man.w("finger3-1.R")
    path_tube([h + Vector(q) for q in ((0, 0, -.06), (0, 0, .16), (.1, 0, .42), (.32, -.05, .55), (.55, -.1, .35), (.62, -.15, 0), (.8, -.2, -.25))], .009, mat("leather", (.10, .045, .02), .6))
    ground(20, mat("paving", (.13, .12, .13), .8, bump=.7, scale=16), .02)
    for x in (-3.6, -1.9, 1.9, 3.6):
        path_tube([(x, 5, 0), (x, 5, 2), (x, 5, 5)], .28, stone((.35, .34, .36)))
    light("SPOT", (-2.6, -4.2, 5.2), (0, 0, 1.3), 1500, (.72, .82, 1), .2, angle=48); light("AREA", (2.8, 2.2, 2.4), (0, 0, 1.4), 190, (.55, .68, 1), 1); light("AREA", (2.2, -2.4, .7), (.4, 0, 1.2), 60, (1, .58, .28), .5)
    if close: camera((.45, -3.3, .8), (.30, 0, 1.42), 40, (.4, 0, 1.6), 5) if not wide else camera((.4, -3.0, .9), (.1, 0, 1.45), 34, (.4, 0, 1.6), 5)
    else: camera((.2, -5.6, .6), (0, 0, 1.45), 40) if not wide else camera((.2, -4.9, .7), (0, 0, 1.4), 34)


def statue_toppling_close(wide): statue_toppling(wide, True)


def statue_defendant(wide):
    world((.02, .012, .01), (.03, .015, .01), 1)
    f = statue({**STAND, "head": (6, 0, 0)}); loincloth(f, bronze()); bv = f.bvh()
    for z, t in ((1.38, .03), (1.27, -.03), (1.15, .02), (1.03, -.02)):
        f.band(bv, z, mat("rope", (.42, .30, .16), .95, bump=1, scale=200), 0, .010, (t, .01), (0, 0), .01, thick=.012, far=1.4)
    f.move((0, 0, .5)); box((1.0, .9, .4), (0, 0, .30), stone(), .02); box((1.25, 1.15, .1), (0, 0, .05), stone(), .02)
    ground(20, stone((.30, .24, .18)), .01)
    for x in (-3.2, -1.7, 1.7, 3.2): path_tube([(x, 3.6, 0), (x, 3.6, 2), (x, 3.6, 6)], .33, stone((.42, .33, .25)))
    for i, x in enumerate((-1.0, -.42, .5, 1.1, -1.7, 1.75) if wide else (-.62, .62)):  # the jury, seen from behind
        robed(LEAN, STAND, ((.09, .055, .04), (.12, .09, .06), (.06, .05, .055))[i % 3], 0).move((x, -2.3 - .1 * (i % 2), -.52), math.pi + .1 * (i - 1))
    light("SPOT", (-1.4, -2.6, 6), (0, 0, 1.4), 3200, (1, .78, .5), .3, angle=24); light("AREA", (2.2, 1.2, 2.6), (0, 0, 1.5), 260, (1, .32, .16), 1); light("AREA", (-1.7, -2.0, 1.8), (0, 0, 1.5), 60, (1, .75, .5), .8)
    haze(.035, (1, .8, .6), (12, 9, 7), (0, 1, 3.4))
    camera((.0, -4.1, 1.5), (0, 0, 1.32), 38) if not wide else camera((.1, -3.9, 1.5), (.05, 0, 1.5), 36)


def statue_empty_base(wide):
    world((.42, .50, .55), (.95, .70, .42), .9, .5, .2)
    s = stone((.66, .60, .50))
    box((1.0, .9, .95), (0, 0, .60), s, .025); box((1.25, 1.15, .16), (0, 0, .08), s, .02); box((1.2, 1.1, .14), (0, 0, 1.13), s, .025)
    d = mat("socket", (.02, .03, .025), .9)
    for x in (-.17, .17):
        o = ingot((x, -.05, 1.212), d, .62); o.scale = (.06, .125, .02)
    g = ground(60, mat("dry", (.30, .19, .11), .98, bump=.8, scale=25, vary=.2), .05, .5, 420, (0, 22, 0))
    n, l = g.data.materials[0].node_tree.nodes, g.data.materials[0].node_tree.links
    co, vo, r, bp = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeTexVoronoi"), n.new("ShaderNodeValToRGB"), n.new("ShaderNodeBump")
    vo.feature = "DISTANCE_TO_EDGE"; vo.inputs["Scale"].default_value = 3.2; r.color_ramp.elements[1].position = .07; bp.inputs["Distance"].default_value = .06
    l.new(co.outputs["Object"], vo.inputs["Vector"]); l.new(vo.outputs[0], r.inputs[0]); l.new(r.outputs[0], bp.inputs["Height"]); l.new(bp.outputs[0], n["Principled BSDF"].inputs["Normal"])
    x = n.new("ShaderNodeMix"); x.data_type, x.blend_type = "RGBA", "MULTIPLY"; x.inputs[0].default_value = .85; c = n["Principled BSDF"].inputs["Base Color"]; l.new(c.links[0].from_socket, x.inputs[6]); l.new(r.outputs[0], x.inputs[7]); l.new(x.outputs[2], c)
    N, K = 9000, 7; xy = np.c_[RNG.uniform(-14, 14, N), .9 + 24 * RNG.random(N) ** 2]; lean = RNG.normal(0, .16, (N, 2)); h = RNG.uniform(.4, .85, N); P = np.zeros((N, K, 3))
    for k in range(K):
        s_ = k / (K - 1); P[:, k, :2], P[:, k, 2] = xy + lean * s_ ** 2 * 1.6, h * s_ * (1 - .25 * s_)
    cv = bpy.data.hair_curves.new("wheat"); cv.add_curves([K] * N); cv.points.foreach_set("position", P.astype("f4").ravel()); cv.points.foreach_set("radius", np.tile(np.r_[.0035, .003, .003, .0028, .006, .007, .002], N).astype("f4")); cv.materials.append(mat("straw", (.34, .24, .12), .9)); bpy.context.scene.collection.objects.link(bpy.data.objects.new("wheat", cv))
    light("SUN", (-6, -4, 6), (0, 0, 0), 4.2, (1, .82, .58), 1)
    camera((.5, -3.5, 1.35), (.03, 0, .85), 40, (0, -.4, 1), 6) if not wide else camera((.8, -3.0, 1.45), (.2, 0, .85), 34, (0, -.4, 1), 6)


def statue_net(wide):
    world((.16, .20, .34), (1.0, .42, .16), 1, .52, .22)
    from mathutils import noise
    n = 460; gx, gy = np.linspace(-14, 14, n), np.linspace(-3, 40, n)
    v = [(x, y, .06 * noise.fractal(Vector((x * .8, y * 1.3, 0)), 1, 2, 4) + .03 * noise.noise(Vector((x * 3, y * 5, 2)))) for y in gy for x in gx]
    w = mat("water", (.012, .05, .065), .06, bump=.25, scale=14); i = np.arange(n * n).reshape(n, n)
    mesh("sea", v, np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), w)
    b = H.shape(FIGHTER); up = H.curl(b, "R", ((14, 16, 10), (8, 12, 8), (14, 16, 10), (24, 22, 14)), (-12, -6, 0))
    f = Figure(FIGHTER, up, {}, body=bronze(.02), level=2, reach=(("R", (-2.0, 11.2, .4), (-1, 0, 0)),), cover=lambda x, y, z: x > -2.1)
    s = 3.0; h = Vector(f.at("wrist.R")) * s; f.move((-h.x, -h.y, .72 - h.z), 0, s)
    U_, V_ = 64, 26; P = []
    for a in range(V_ + 1):
        q = a / V_
        for t in range(U_):
            th = 6.2832 * (t + (a % 2) * .5) / U_; r = .15 + 1.5 * q ** 1.4 + .04 * math.sin(th * 7 + q * 9)
            P.append((r * math.cos(th), r * .75 * math.sin(th), .34 + 1.0 * q ** 1.5 + .05 * math.sin(th * 5 + q * 4) * q + (.12 * q * math.sin(th * 2))))
    F = []
    for a in range(0, V_ - 1):
        for t in range(U_):
            o = a % 2; F.append((a * U_ + t, (a + 1) * U_ + (t - (1 - o)) % U_, (a + 2) * U_ + t, (a + 1) * U_ + (t + o) % U_))
    net = mesh("net", P, F, mat("cord", (.40, .30, .17), .9, bump=.6, scale=200)); x = net.modifiers.new("w", "WIREFRAME"); x.thickness, x.use_even_offset = .012, False
    cut = [f_ for f_ in F if all(P[k][1] > -.15 or P[k][2] < .95 for k in f_)]; net.data.clear_geometry(); net.data.from_pydata(P, [], cut)
    m = mat("drops", (.8, .9, 1), .03); m.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = .8
    for _ in range(70):
        a, r = RNG.uniform(0, 6.28), RNG.uniform(.2, .7); bpy.ops.mesh.primitive_uv_sphere_add(radius=RNG.uniform(.004, .012), location=(r * math.cos(a), -.2 + r * .5 * math.sin(a), RNG.uniform(.1, .9))); bpy.context.object.data.materials.append(m)
    light("SUN", (3, 14, 3.4), (0, 0, .5), 4.5, (1, .5, .22), 1.5); light("AREA", (-2.2, -2.6, 2.4), (0, 0, .8), 85, (.8, .85, 1), 1.2); light("AREA", (2.4, .8, 1.6), (0, 0, .8), 90, (1, .5, .25), .8)
    camera((.1, -3.3, .75), (0, 0, .86), 40, (0, 0, .8), 5) if not wide else camera((.25, -2.7, .72), (.2, 0, .82), 32, (0, 0, .8), 5)


# ---------- Zopyrus ----------
ANGRY = {"x:eyebrows-left-down": .9, "x:eyebrows-right-down": .9, "x:eye-left-slit": .25, "x:eye-right-slit": .25}
ZOP = {**H.MAN, U + "young-maxmuscle-averageweight": .6, U + "young-averagemuscle-averageweight": .4, "nose_nose-scale-depth-decr": 1, "nose_nose-trans-backward": .8, **ANGRY}


def zopyrus(pose=STAND, color=(.17, .035, .03), reach=(), beard=.042):
    f = robed(ZOP, pose, color, beard, False, reach, skin="young_caucasian_male", eyes="blackbrown")
    w, bv = cloth("linen", (.60, .52, .40), 1.6), f.bvh()
    v = BASE; k = np.where((np.abs(v[:, 0]) < .15) & (v[:, 1] > 6.75) & (v[:, 1] < 7.05))[0]; tip = f.p[k[np.argmax(v[k, 2])]]
    sel = (v[f.faces][:, :, 1].mean(1) > 7.92 - .25 * (v[f.faces][:, :, 2].mean(1) < 0)) & (np.abs(v[f.faces][:, :, 0].mean(1)) < 1)
    cap = mesh("cap", f.p, f.faces[sel], w); x = cap.modifiers.new("t", "SOLIDIFY"); x.thickness, x.offset = .006, 1; subdiv(cap, 2); f.objs.append(cap)
    h = f.at("head", 0); c = (h[0], h[1] - .055)
    st = cloth("stained", (.60, .52, .40), 1.6); n, l = st.node_tree.nodes, st.node_tree.links
    co, d, r_, m_, nz, ad = [n.new("ShaderNode" + q) for q in ("TexCoord", "VectorMath", "ValToRGB", "Mix", "TexNoise", "Math")]
    d.operation = "DISTANCE"; d.inputs[1].default_value = (tip[0] + .004, tip[1], tip[2] - .006); nz.inputs["Scale"].default_value = 90; ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = .022
    l.new(co.outputs["Object"], d.inputs[0]); l.new(co.outputs["Object"], nz.inputs["Vector"]); l.new(nz.outputs["Fac"], ad.inputs[0]); l.new(d.outputs["Value"], ad.inputs[2]); l.new(ad.outputs[0], r_.inputs[0])
    r_.color_ramp.elements[0].position, r_.color_ramp.elements[1].position = .018, .038; bc = n["Principled BSDF"].inputs["Base Color"]
    m_.data_type = "RGBA"; l.new(r_.outputs[0], m_.inputs[0]); m_.inputs[6].default_value = (.13, .022, .012, 1); l.new(bc.links[0].from_socket, m_.inputs[7]); l.new(m_.outputs[2], bc)
    for dz, wd, tl, k, q in ((-.003, .030, (.003, .0), 0, st), (.006, .024, (-.005, .0), 1, st), (.098, .034, (.004, .004), 0, w), (.108, .032, (-.008, .010), 1, w), (.118, .030, (.006, -.004), 2, w)):
        f.band(bv, tip[2] + dz, q, wd, .004 + .0016 * k, tl, c, .006, start=.9 * k + 1.2, turns=1.05, far=.3)
    return f


def nose_bandaged(wide, gate=False):
    f = zopyrus({**STAND, "head": (5, -7, 0), "neck01": (4, 0, 0)}).move()
    if gate:
        world((.55, .40, .26), (.95, .62, .32), .55, .5, .3)
        w = brick_wall(7.2); w.location = (0, 9, 0)
        light("SUN", (-3, -2.2, 2.6), (0, 0, 0), 3.2, (1, .74, .46), 1); light("AREA", (1.4, .8, 1.9), (0, 0, 1.55), 22, (1, .7, .4), .5)
    else:
        world((.015, .03, .06), (.01, .015, .03), 1)
        light("AREA", (-1.0, -1.1, 2.2), (0, 0, 1.55), 32, (.75, .87, 1), .5); light("AREA", (1.0, .6, 1.8), (0, 0, 1.55), 40, (.25, .5, 1), .5); light("AREA", (.9, -1.0, 1.2), (0, 0, 1.5), 5, (1, .55, .3), .4)
    camera((.0, -1.0, 1.54), (0, 0, 1.54), 52, (0, -.13, 1.55), 5) if not wide else camera((.07, -.80, 1.55), (.07, 0, 1.56), 46, (0, -.13, 1.55), 5)


def nose_bandaged_gate(wide): nose_bandaged(wide, True)


def glazed():
    m = bpy.data.materials.new("glazed"); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links; b = n["Principled BSDF"]; b.inputs["Roughness"].default_value, b.inputs["Coat Weight"].default_value = .38, .5
    co, mp, t, bp, nz, x = [n.new("ShaderNode" + k) for k in ("TexCoord", "Mapping", "TexBrick", "Bump", "TexNoise", "Mix")]
    mp.inputs["Rotation"].default_value = (math.radians(-90), 0, 0); l.new(co.outputs["Object"], mp.inputs[0]); l.new(mp.outputs[0], t.inputs["Vector"]); l.new(co.outputs["Object"], nz.inputs["Vector"])
    t.inputs["Color1"].default_value, t.inputs["Color2"].default_value, t.inputs["Mortar"].default_value = (.012, .09, .30, 1), (.02, .17, .42, 1), (.16, .13, .10, 1)
    t.inputs["Scale"].default_value, t.inputs["Mortar Size"].default_value, t.inputs["Brick Width"].default_value, t.inputs["Row Height"].default_value = 1, .010, .33, .11
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 2.2, 8
    x.data_type, x.blend_type = "RGBA", "OVERLAY"; x.inputs[0].default_value = .55; l.new(t.outputs["Color"], x.inputs[6]); l.new(nz.outputs["Fac"], x.inputs[7]); l.new(x.outputs[2], b.inputs["Base Color"])
    bp.invert = True; bp.inputs["Distance"].default_value = .02; l.new(t.outputs["Fac"], bp.inputs["Height"]); l.new(bp.outputs[0], b.inputs["Normal"])
    return m


def brick_wall(height=6.0, door=1.25, tall=3.0, width=26, thick=1.6):
    """Glazed blue wall with an arched gate, stepped battlements and gold bands. Returns its parent."""
    e = bpy.data.objects.new("wall", None); bpy.context.scene.collection.objects.link(e); g = glazed(); au = mat("gold", (.62, .38, .10), .45, .25, bump=.3); made = []
    pts = [(-width / 2, 0), (-door, 0), (-door, tall)] + [(-door * math.cos(a), tall + door * math.sin(a)) for a in np.linspace(.1, math.pi - .1, 24)] + [(door, tall), (door, 0), (width / 2, 0), (width / 2, height), (-width / 2, height)]
    k = len(pts); V = [(x, y, z) for y in (0, thick) for x, z in pts]
    made.append(mesh("wall", V, [tuple(range(k))[::-1], tuple(range(k, 2 * k))] + [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)], g, False))
    for x in np.arange(-width / 2 + .4, width / 2, 1.1):
        made += [box((.72, thick * .5, .42), (x, thick * .25, height + .21), g, .01), box((.38, thick * .5, .34), (x, thick * .25, height + .55), g, .01)]
    for z in (height - .35, height - .75): made.append(box((width, .05, .07), (0, -.01, z), au, .01))
    for x in np.arange(-width / 2 + .3, width / 2, .42): made.append(ingot((x, -.02, height - .55), au, .8)); made[-1].rotation_euler = (math.radians(90), 0, 0); made[-1].scale = (.10, .10, .05)
    A_ = [(-(door + .12) * math.cos(a), -.02, tall + (door + .12) * math.sin(a)) for a in np.linspace(0, math.pi, 30)]
    made.append(path_tube([(-door - .12, -.02, 0), (-door - .12, -.02, tall * .6)] + A_ + [(door + .12, -.02, tall * .6), (door + .12, -.02, 0)], .06, au))
    for o in made: o.parent = e
    return e


def crowd(n, y, gap, colors=((.05, .045, .05), (.07, .05, .04), (.04, .05, .07)), z=0, rows=1):
    src = [robed(LEAN, {**STAND, "head": (0, a, 0)}, c, 0) for a, c in zip((8, -10, 0), colors)]
    for r in range(rows):
        for i in range(n):
            s = src[(i + r) % 3]; e = bpy.data.objects.new("r", None); bpy.context.scene.collection.objects.link(e)
            for o in s.objs:
                c = o.copy(); bpy.context.scene.collection.objects.link(c); c.parent = e
            e.location = ((i - (n - 1) / 2 + .5 * (r % 2)) * gap + RNG.uniform(-.05, .05), y - r * .8, z + RNG.uniform(-.05, .05)); e.rotation_euler = (0, 0, math.pi + RNG.uniform(-.15, .15))
    for s in src:
        for o in s.objs: o.hide_render = True


def nose_seven_thousand(wide, close=False):
    world((.30, .34, .42), (1.0, .58, .28), .7, .5, .25)
    brick_wall(5.6, 1.15, 2.4).location = (0, 1.6, 0); box((3.4, .1, 6), (0, 4.6, 2.4), mat("in", (1, .6, .25), .9, emit=1.6), 0)
    ground(40, sand((.42, .27, .15)), .04, .4, 200)
    f = zopyrus({**STAND, "head": (8, 0, 0)}).move((0, .3 if close else .9, .55), 0, 1.15 if close else 1)
    box((2.0, 1.6, .55), (0, .8, .275), stone((.45, .35, .24)), .03)
    crowd(7 if wide else 5, -1.9 if close else -1.6, .62, rows=1 if close else 2, z=-.35 if close else -.25)
    light("SUN", (-5, -4, 5), (0, 0, 0), 2.6, (1, .72, .45), 1.5); light("AREA", (-1.4, -1.4, 3.4), (0, .4, 1.9), 90, (1, .82, .62), .8)
    if close: camera((0, -3.3, 1.75), (0, 0, 1.72), 44, (0, .2, 2), 6) if not wide else camera((.1, -2.9, 1.85), (.05, 0, 1.9), 38, (0, .2, 2), 6)
    else: camera((0, -4.8, 1.9), (0, 0, 1.72), 40) if not wide else camera((0, -4.2, 1.9), (0, 0, 1.85), 34)


def nose_seven_thousand_close(wide): nose_seven_thousand(wide, True)


def nose_gate_ajar(wide):
    world((.01, .02, .05), (.03, .05, .11), 1, .5, .4)
    brick_wall(6.2, 1.35, 3.1).location = (0, 0, 0); wd = mat("cedar", (.13, .06, .03), .7, bump=.7, scale=18, stretch=(6, 6, .6)); br = bronze()
    for s_ in (-1, 1):
        e = bpy.data.objects.new("leaf", None); bpy.context.scene.collection.objects.link(e); e.location = (s_ * 1.33, .75, 0); e.rotation_euler = (0, 0, s_ * math.radians(-28))
        z_ = [(0, 0), (1.33, 0)] + [(1.33 - 1.33 * (1 - math.sin(a)) if 0 else 1.33 * math.sin(a), 3.1 + 1.33 * math.cos(a)) for a in np.linspace(0, math.pi / 2, 14)][::1]
        q = [(1.33, 0), (1.33, 4.40)] + [(1.33 - 1.33 * math.sin(a), 3.1 + 1.33 * math.cos(a)) for a in np.linspace(.12, math.pi / 2, 14)] + [(0, 0)]; k = len(q)
        o = mesh("leaf", [(-s_ * x, y, z) for y in (0, .12) for x, z in q], [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)], wd, False); o.parent = e
        for z in (.4, 1.3, 2.2, 3.0): b = box((1.3, .16, .11), (-s_ * .665, .06, z), br, .01); b.parent = e
    ground(40, mat("road", (.11, .10, .10), .75, bump=.7, scale=12), .02, .4, 200)
    robed(LEAN, {**STAND, "neck01": (4, 0, 0)}, (.02, .018, .02), 0).move((0, -.75, 0), math.pi)
    light("AREA", (0, 3.2, 2.0), (0, -1, 1.2), 900, (1, .62, .28), 1.6); light("SPOT", (0, 3.6, 2.6), (0, -3, 0), 1500, (1, .62, .28), .3, angle=50); light("AREA", (-5, -6, 6), (0, 0, 2.5), 330, (.35, .5, 1), 3)
    haze(.03, (1, .8, .6), (10, 9, 5.5), (0, 1, 2.8))
    camera((0, -5.2, 1.1), (0, 0, 2.1), 38) if not wide else camera((.2, -4.3, 1.0), (.1, 0, 1.85), 32)


def nose_blade(wide):
    world((.02, .02, .025), (.02, .015, .012), 1)
    box((3, 3, .1), (0, 0, -.05), mat("table", (.10, .05, .025), .6, bump=.6, scale=22, stretch=(1, 9, 1)), .01)
    n = 60; V = []
    for i in range(n + 1):  # curved single-edged bronze blade
        s = i / n; x = -.16 + .42 * s; c = .05 * math.sin(s * 1.5) ** 2; w = .030 * (1 - s ** 5) + .012 * math.sin(s * 3.14)
        V += [(x, c - w * .55, .012), (x, c + w * .25, .0165), (x, c + w * .75, .016), (x, c + w * .25, .0115)]
    q = np.arange(4 * (n + 1)).reshape(-1, 4); sb = mat("blade", (.62, .40, .16), .22, 1, bump=.15, scale=120, vary=.2)
    mesh("blade", V, np.stack([q[:-1], np.roll(q, -1, 1)[:-1], np.roll(q, -1, 1)[1:], q[1:]], -1).reshape(-1, 4), sb)
    path_tube([(-.155, .004, .017), (-.22, .0, .02), (-.30, -.008, .019), (-.325, -.012, .018)], .0165, mat("bone", (.55, .45, .30), .5, bump=.3, scale=60, stretch=(.2, 3, 3)))
    for x in (-.17, -.31): path_tube([(x, y, .018 + .018 * math.cos(y * 80)) for y in np.linspace(-.02, .02, 7)], .003, sb)
    K = 16  # locks of shaved hair around the blade
    P = []
    for c in range(70):
        cx, cy = RNG.normal(.06, .17), RNG.normal(-.03, .13); a, b = RNG.uniform(0, 6.28), RNG.uniform(.02, .05)
        if abs(cy - .02) < .045 and -.34 < cx < .28: cy += .11 * (1 if c % 2 else -1)
        for _ in range(110):
            o_, r_ = RNG.normal(0, .0028, 2), RNG.uniform(.7, 1.35); P.append([(cx + o_[0] + b * r_ * math.cos(a + s * 3.6) * (1 + .3 * s), cy + o_[1] + b * r_ * math.sin(a + s * 3.6), .002 + .006 * abs(o_[0]) * 100 * .3 + .004 * math.sin(s * 3)) for s in np.linspace(0, 1, K)])
    cv = bpy.data.hair_curves.new("locks"); cv.add_curves([K] * len(P)); cv.points.foreach_set("position", np.array(P, "f4").ravel()); cv.points.foreach_set("radius", np.full(len(P) * K, .00013, "f4")); cv.materials.append(hair_mat()); bpy.context.scene.collection.objects.link(bpy.data.objects.new("locks", cv))
    ln = cloth("linen", (.55, .47, .36), 2.5); from mathutils import noise
    g = [[(-.45 + .9 * i / 80, .19 + .085 * j / 14 + .02 * math.sin(i * .12), .006 + .012 * abs(noise.fractal(Vector((i * .09, j * .22, 1)), 1, 2, 3))) for j in range(15)] for i in range(81)]; G_ = np.array(g).reshape(-1, 3); i = np.arange(81 * 15).reshape(81, 15)
    o = mesh("strip", G_, np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4), ln); subdiv(o, 1)
    light("AREA", (-.7, .7, .55), (0, 0, 0), 9, (1, .70, .42), .25); light("AREA", (.8, .5, .8), (0, 0, 0), 7, (.5, .7, 1), .4); light("AREA", (.05, .75, .75), (0, 0, 0), 9, (1, .85, .65), .8)
    c = camera((.0, -.30, .82), (.0, .015, 0), 42, (0, 0, .015), 5) if not wide else camera((.02, -.50, .42), (.02, .03, 0), 42, (0, 0, .015), 5)
    if not wide:  # turn the scene so the blade fills the tall frame
        c.rotation_euler.rotate_axis("Z", math.radians(-62)); c.data.lens = 46


def nose_king(wide):
    world((.02, .012, .03), (.03, .015, .03), 1)
    seat = {"upperleg01.L": (-82, 0, 6), "upperleg01.R": (-82, 0, -6), "lowerleg01.L": (80, 0, 0), "lowerleg01.R": (80, 0, 0), "spine03": (9, 0, 0), "neck01": (16, 0, 0), "head": (14, 0, 0)}
    v = H.shape(MERCHANT); fist = H.curl(v, "L", (10, 14, 10), (5, 8, 8)) | H.curl(v, "R", (22, 26, 18), (5, 10, 10))
    f = robed(MERCHANT, seat | fist, (.045, .03, .16), .075, reach=(("L", (.55, 5.75, 3.35), (1, -.7, .2)), ("R", (-2.3, 1.9, 3.4), (-1, 0, -.6))))
    au = mat("gold", (.80, .50, .14), .28, 1, bump=.2, scale=50); h = f.at("head", 1); b = f.at("head", 0); ax = (Vector(h) - Vector(b)).normalized(); o = Vector(b) + ax * .098
    x = ax.orthogonal().normalized(); y = ax.cross(x); V, F, n = [], [], 96
    for i in range(n):
        a = 6.2832 * i / n; d = x * math.cos(a) + y * math.sin(a); top = .105 if (i // 6) % 2 else .070
        for r, t in ((.094, 0), (.104, top), (.098, top), (.088, 0)): V.append(tuple(o + d * r * 1.0 + ax * t))
    F = [(i * 4 + k, ((i + 1) % n) * 4 + k, ((i + 1) % n) * 4 + (k + 1) % 4, i * 4 + (k + 1) % 4) for i in range(n) for k in range(4)]; f.objs.append(mesh("crown", V, F, au, False))
    f.move((0, 0, -.40)); wd = mat("throne", (.10, .045, .025), .5, bump=.4, scale=20, stretch=(3, 3, .4)); z = f.at("root")[2] - .40
    box((.95, .75, .12), (0, .08, z - .20), wd, .02); box((.95, .10, 1.55), (0, .42, z + .45), wd, .02)
    for s_ in (-1, 1):
        box((.09, .09, 1.95), (s_ * .5, .42, z + .1), au, .02); box((.10, .72, .07), (s_ * .5, .06, z + .13), au, .02); box((.08, .08, z + .1), (s_ * .5, -.25, (z + .1) / 2), au, .02)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.075, location=(s_ * .5, .42, z + 1.13)); bpy.context.object.data.materials.append(au)
    for q in (-.3, 0, .3): box((.17, .03, 1.2), (q, .355, z + .5), au, .02)
    ground(14, stone((.16, .11, .10)), .0)
    for x_ in (-2.6, -1.5, 1.5, 2.6): path_tube([(x_, 3, 0), (x_, 3, 2), (x_, 3, 6)], .22, stone((.30, .20, .16)))
    light("AREA", (-1.8, -2.2, 2.6), (0, 0, 1.1), 85, (1, .72, .42), .7); light("AREA", (2.2, .6, 2.4), (0, 0, 1.1), 90, (.5, .35, 1), .8); light("AREA", (.3, -1.6, 2.6), (0, -.2, 1.2), 75, (1, .8, .55), .5); light("SPOT", (0, -1, 5), (0, .2, .8), 350, (1, .75, .5), .3, angle=40)
    camera((.15, -3.2, 1.25), (.03, 0, .72), 44, (0, -.3, 1.0), 5) if not wide else camera((.35, -2.0, 1.05), (.18, 0, .86), 38, (0, -.3, 1.0), 5)


COVERS = {k.replace("_", "-"): v for k, v in list(globals().items()) if k.split("_")[0] in ("copper", "statue", "nose") and "_" in k and callable(v)}

if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]; out, kinds, draft = pathlib.Path(a[0]), {"both": ("tall", "wide")}.get(a[1], (a[1],)), "--draft" in sys.argv
    for name in a[2:] or COVERS:
        for kind in kinds:
            reset(); COVERS[name](kind == "wide")
            render(out / f"{'wide-' if kind == 'wide' else ''}{name}.jpg", kind == "wide", 14 if draft else 28, .3 if draft else 1 if kind == "wide" or "--large" in sys.argv else .667)
            print("done", kind, name, flush=True)
