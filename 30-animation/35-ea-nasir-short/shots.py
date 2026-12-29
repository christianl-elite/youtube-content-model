"""The shots of the Ea-nasir short. Each function builds one shot that lasts D seconds; SHOTS ties it to the words it starts on."""
from motion import *

NANNI = {**H.MAN, U + "old-averagemuscle-averageweight": .75, U + "young-averagemuscle-averageweight": .25, "nose_nose-hump-incr": .9, "x:eyebrows-left-down": .5, "x:eyebrows-right-down": .5}
CROSS = {**NANNI, "x:eyebrows-left-down": 1.0, "x:eyebrows-right-down": 1.0, "x:eye-left-slit": .3, "x:eye-right-slit": .3}
OCHRE, RED = (.20, .11, .035), (.33, .025, .018)


def merchant(pose, **k):
    return robed(MERCHANT, pose, RED, .019, **k)


def nanni(pose, targets=NANNI, **k):
    return robed(targets, pose, OCHRE, .026, hm=hair_mat(.10, .05), eyes="blackbrown", skin="old_caucasian_male", **k)


def wood(c=(.10, .05, .025)):
    return mat("table", c, .6, bump=.6, scale=22, stretch=(1, 9, 1))


def good_copper():
    return mat("fine", (.70, .20, .075), .27, 1, bump=.25, scale=40, vary=.18)


def bad_copper():
    return mat("bad", (.13, .075, .05), .85, .35, bump=1, scale=22, vary=.5, dirt=((.05, .075, .055), -.09, 1.5))


# ---------- a letter that writes itself ----------
def signs(z, rows):
    """Splits the height map into its signs, in reading order."""
    h, w = z.shape; u = h / rows; out = []
    for r in range(rows):
        a, b = int(r * u) + 3, int((r + 1) * u); ink = z[a:b].max(0) > .02; x = 0
        while x < w:
            if ink[x]:
                e = x
                while e < w and ink[e:e + 4].any(): e += 1
                out.append((a, b, x, e)); x = e
            x += 1
    return out


def written(w, h, t, rows, seed, first, last, times, res=640, m=None):
    """A tablet where signs first..last are pressed in one after the other at the given times; earlier ones are there already."""
    real = stage.cuneiform; nx, nz = res, int(res * h / w); full = real(nx, nz, rows, seed); S = signs(full, rows); base = full.copy()
    for a, b, x, e in S[first:]: base[a:b, x:e] = 0
    stage.cuneiform = lambda *_: base
    o = tablet(w, h, t, rows, m, res, False, seed); stage.cuneiform = real
    k = np.array([.25, .5, .25]); o.shape_key_add(name="base"); co = np.zeros(len(o.data.vertices) * 3, "f4"); o.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    for (a, b, x, e), at in zip(S[first:last], times):
        d = np.zeros_like(full); d[a:b, x:e] = full[a:b, x:e]
        d = np.apply_along_axis(np.convolve, 0, np.apply_along_axis(np.convolve, 1, d, k, "same"), k, "same")
        q = co.copy(); q[:nx * nz, 1] += d.ravel() * w * .017
        s = o.shape_key_add(name="s"); s.data.foreach_set("co", q.ravel())
        for tt, v in ((max(at - .001, 0), 0), (at + .13, 1)): s.value = v; s.keyframe_insert("value", frame=frame(tt))
    return o, S


# ---------- the city ----------
def palm(at, h, m1, m2, seed):
    r = np.random.default_rng(seed); lean = r.uniform(-.12, .12, 2); top = Vector(at) + Vector((lean[0] * h, lean[1] * h, h))
    path_tube([Vector(at), Vector(at).lerp(top, .5) + Vector((-lean[0], 0, 0)), top], .045 * h ** .5, m1)
    V, F = [], []
    for i in range(22):
        a, L, up = r.uniform(0, 6.28), h * r.uniform(.30, .42), r.uniform(-.1, .75); d = Vector((math.cos(a), math.sin(a), 0)); side = Vector((-d.y, d.x, 0))
        for k in range(12):  # leaflets on both sides of a drooping rib
            s, e = k / 12, (k + .55) / 12; p, q = [top + d * L * j + Vector((0, 0, L * (up * j - 1.15 * j * j))) for j in (s, e)]; wd = L * .20 * math.sin(min(.25 + s * 2.6, 3.0))
            for sg in (-1, 1):
                n = len(V); V += [p, q, q + side * wd * sg + d * L * .08 - Vector((0, 0, wd * .5))]; F.append((n, n + 1, n + 2))
    mesh("fronds", V, F, m2, False)


def ziggurat(at, s, m, ruin=False):
    x, y, z = at
    tiers = ((6.2, 4.4, 1.25), (4.4, 3.0, .8), (2.4, 1.7, .75))[:1 if ruin else 3]; b = z
    for w, d, h in tiers:
        V = [(sx * w / 2 * k, sy * d / 2 * k, hh) for k, hh in ((1, 0), (.93, h)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        o = mesh("tier", V, [(3, 2, 1, 0), (4, 5, 6, 7)] + [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)], m, False); o.location, o.scale = (x, y, b), (s,) * 3
        q = o.modifiers.new("b", "BEVEL"); q.width, q.segments = .03, 2
        for i in np.linspace(-w / 2 + .25, w / 2 - .25, int(w * 2.2)):  # buttresses
            p = box((.16 * s, .14 * s, h * .97 * s), (x + i * .96 * s, y - d * .482 * s, b + h * .48 * s), m, .01 * s); p.rotation_euler = (math.radians(-math.degrees(math.atan(d * .035 / h))), 0, 0)
        b += h * s
    h = tiers[0][2]
    for i in range(16):  # the great stairs
        box((.7 * s, .13 * s, h * s * (1 - i / 16)), (x, y - (2.2 + .11 * i) * s, z + h * s * (1 - i / 16) / 2), m, .004 * s)
        if i % 2 == 0:
            for sg in (-1, 1): box((.09 * s, .24 * s, h * s * (1 - i / 16) + .1 * s), (x + sg * .40 * s, y - (2.2 + .11 * i) * s, z + h * s * (1 - i / 16) / 2), m, .004 * s)


def boat(at, turn, s=1, load=True, crew=1):
    e = bpy.data.objects.new("boat", None); bpy.context.scene.collection.objects.link(e); reed = mat("reeds", (.30, .20, .09), .9, bump=1, scale=26, stretch=(.15, 3, 3)); V, F, n, k = [], [], 40, 14; made = []
    for i in range(n + 1):
        t = i / n * 2 - 1; w = .62 * max(1 - abs(t) ** 2.6, 0) ** .6 + .02; z0 = .95 * abs(t) ** 3.2
        for j in range(k):
            a = math.pi * j / (k - 1); V.append((t * 2.3, -w * math.cos(a), z0 + .34 - .42 * math.sin(a) * (1 - .4 * abs(t))))
    F = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n) for j in range(k - 1)]
    h = mesh("hull", V, F, reed); q = h.modifiers.new("t", "SOLIDIFY"); q.thickness = .07; made.append(h)
    for sd in (0, k - 1): made.append(path_tube([V[i * k + sd] for i in range(0, n + 1, 2)], .055, reed))
    if load:
        c = copper()
        for i, (x, y, z) in enumerate(((-.5, -.15, .12), (-.2, .1, .13), (.1, -.12, .12), (-.35, .0, .24), (.0, .02, .25), (.45, .1, .12))): made.append(ingot((x, y, z), c, 1.5, i))
    for i in range(crew):
        f = robed(LEAN, {**STAND, "neck01": (6, 0, 0)}, ((.16, .10, .06), (.10, .08, .07))[i % 2], 0).move((-1.2 + 2.2 * i, 0, .2), math.pi / 2 * (1 - 2 * i)); made.append(f.root)
    for o in made: o.parent = e
    e.location, e.rotation_euler, e.scale = at, (0, 0, turn), (s,) * 3
    return e


def city(seed=4):
    world((.10, .15, .30), (1.0, .46, .17), .75, .515, .16); r = np.random.default_rng(seed)
    b = [plaster(c) for c in ((.34, .21, .12), (.42, .27, .16), (.28, .17, .10))]
    ground(160, plaster((.20, .13, .075)), .25, .12, 300, (0, 86, .0))
    water = mat("river", (.02, .05, .06), .05, bump=.16, scale=5, stretch=(1, 2.6, 1)); box((160, 40, .1), (0, -12, -.12), water, 0)
    ziggurat((2.6, 52, .3), 6.6, plaster((.36, .22, .125)))
    for i in range(130):
        x, y = r.uniform(-34, 34), 9.5 + 26 * r.random() ** 1.3
        w, d, h = r.uniform(2, 4.2), r.uniform(2, 3.5), r.uniform(1.7, 3.3) + (r.random() < .25) * 1.4; m = b[i % 3]
        o = box((w, d, h), (x, y, h / 2), m, .05); p = [box((w + .02, .16, .22), (x, y - d / 2 + .08, h + .1), m, .02)]
        if y < 26:
            dx = r.uniform(-w / 3, w / 3); box((.62, .08, 1.35), (x + dx, y - d / 2 - .01, .68), mat("glow", (1, .42, .12), .9, emit=r.choice([.02, .02, .9, 1.6])), 0)
            for q in np.linspace(-w / 2 + .2, w / 2 - .2, 5): path_tube([(x + q, y - d / 2 - .22, h - .28), (x + q, y - d / 2 - .1, h - .28), (x + q, y - d / 2 + .1, h - .28), (x + q, y - d / 2 + .2, h - .28)], .045, b[2])
    t, l = mat("trunk", (.13, .085, .05), .9, bump=1, scale=30), mat("leaf", (.05, .075, .03), .7)
    for i, (x, y) in enumerate(((-6.2, 8.2), (-5.2, 8.9), (6.4, 8.4), (-11, 9), (9.2, 8.7), (13, 8.5), (-2.6, 8.8), (2.4, 9))): palm((x, y, 0), r.uniform(4.2, 6.4), t, l, i)
    box((60, 1.1, .5), (0, 8.0, .05), b[0], .08)  # the quay
    light("SUN", (-9, -5, 3.4), (0, 0, 0), 4.2, (1, .54, .25), 1.2)


def desert(sun=(-24, 190, 21), color=(1, .72, .38)):
    world((.30, .26, .34), (1.0, .42, .14), 1.0, .54, .16)
    if sun: bpy.ops.mesh.primitive_uv_sphere_add(radius=9, location=sun); bpy.context.object.data.materials.append(mat("sun", color, emit=9))
    ground(160, sand(), 1.3, .09, 460, (0, 55, -.45), .006)


# ---------- walking ----------
def stride(swing, lift=0, extra={}):
    """One moment of a walk; swing runs from -1 (right foot ahead) to 1 (left foot ahead)."""
    return {"upperleg01.L": (-22 * swing - max(-lift, 0) * 16, 0, 0), "lowerleg01.L": (6 + 10 * max(-swing, 0) + 42 * max(-lift, 0), 0, 0), "upperleg01.R": (22 * swing - max(lift, 0) * 16, 0, 0), "lowerleg01.R": (6 + 10 * max(swing, 0) + 42 * max(lift, 0), 0, 0),
            "upperarm01.L": (14 * swing, 0, -34), "upperarm01.R": (-14 * swing, 0, 34), "neck01": (6, 0, 0), "spine03": (4, 0, 0), **extra}


def walker(D, color, at, heading, speed=1.15, scale=1, phase=0, build=None, extra={}):
    """heading is the walking direction in radians, 0 being toward -Y."""
    n = int(D / .27) + 3; cyc = [stride(1, 0, extra), stride(0, 1, extra), stride(-1, 0, extra), stride(0, -1, extra)]
    f = moving(build or (lambda p: robed(LEAN, p, color, 0)), [cyc[(i + phase) % 4] for i in range(n)], [i * .27 for i in range(n)])
    f.move(at, heading, scale); d = Vector((math.sin(heading), -math.cos(heading), 0)) * speed * scale; p = Vector(at)
    g = bpy.data.objects["ground"]; land = BVHTree.FromObject(g, bpy.context.evaluated_depsgraph_get()); steps = [p + d * i * .27 for i in range(n)]
    for i, q in enumerate(steps): q.z = land.ray_cast(q - g.location + Vector((0, 0, 9)), Vector((0, 0, -1)))[0].z + g.location.z - .03 + .025 * scale * ((i + phase) % 2)  # feet on the sand
    key(f.root, "location", list(zip([i * .27 for i in range(n)], steps)))
    return f


# ---------- shots ----------
def s01a(D):
    C.copper_monolith_close(False); cam(D, ((.22, -3.9, 1.0), (0, 0, 1.95)), ((.05, -2.9, 1.28), (0, 0, 1.74)), 34, (0, -.6, 1.6), 2.8)


def s01b(D):
    world((.02, .015, .012), (.05, .025, .012), 1); light("SPOT", (0, 3.2, .2), (0, 9, 3.2), 6000, (1, .33, .08), 1, angle=100); box((60, .2, 30), (0, 9, 10), plaster((.30, .16, .09)), 0)
    tablet(2.4, 4.3, .8, 15, res=620).location = (0, 1.5, 0)
    f = moving(merchant, [{**STAND, "head": (8, -16, 0)}, {**STAND, "head": (-2, 3, 0)}], [0, D]).move((0, -.5, 0))
    light("AREA", (.6, -2.8, 1.9), (0, -.5, 1.6), 38, (1, .8, .6), .5); light("AREA", (-2.4, -2.6, 2.9), (0, 0, 1.4), 170, (1, .72, .45), 1.2); light("AREA", (2.4, .3, 2.6), (0, -.4, 1.4), 120, (1, .45, .18), .8)
    cam(D, ((-.22, -1.95, 1.50), (0, -.5, 1.60)), ((-.10, -1.70, 1.52), (0, -.5, 1.60)), 48, (0, -.62, 1.6), 2.8)


def s02a(D):
    C.copper_doorway(False); cam(D, ((.45, -3.7, 1.35), (0, 0, 1.34)), ((.12, -2.8, 1.42), (0, 0, 1.36)), 40, (0, -.8, 1.5), 4)


def s02b(D):
    city(); boat((.35, 5.6, .0), .10, 1.0, True, 0); c = copper()
    for i, (x, y, z) in enumerate(((-.5, 7.6, .4), (-.15, 7.62, .4), (.22, 7.6, .4), (-.32, 7.6, .52), (.05, 7.6, .52))): ingot((x, y, z), c, 1.35, i)
    light("AREA", (-2.4, 2.6, 2.6), (.2, 5.6, .5), 200, (1, .66, .38), 1.2)
    cam(D, ((-.9, 2.0, 1.55), (.15, 5.8, .75)), ((-.45, 2.4, 1.45), (.15, 5.8, .75)), 38, (.2, 5.5, .5), 5)


def s02c(D):
    city(); boat((-1.6, 1.5, .0), .5, 1, False, 1); boat((3.6, 5.2, .0), -.12, 1, True, 1)
    cam(D, ((-1.0, -9.5, 3.0), (.8, 20, 4.6)), ((.6, -7.8, 4.4), (1.4, 20, 4.6)), 31, (0, 14, 3), 11)


def portrait_room(c=(.16, .19, .22)):
    world((.02, .028, .04), (.015, .015, .02), 1); box((9, .2, 6), (0, 1.9, 2), plaster(c), 0)


def s03a(D):
    portrait_room()
    moving(nanni, [{**STAND, "head": (6, 26, 0), "neck01": (2, 6, 0)}, {**STAND, "head": (0, 6, 0)}], [0, D]).move()
    light("AREA", (-1.5, -1.4, 2.1), (0, 0, 1.5), 42, (1, .80, .58), .5); light("AREA", (1.4, .9, 2.0), (0, 0, 1.5), 34, (.45, .62, 1), .5); light("SPOT", (-2.4, -.6, 3.4), (.7, 1.8, 1.7), 260, (1, .72, .45), .1, angle=34)
    cam(D, ((.20, -1.75, 1.50), (0, 0, 1.47)), ((.08, -1.50, 1.52), (0, 0, 1.50)), 50, (0, -.12, 1.55), 2.8)


def s03b(D):
    world((.02, .02, .025), (.03, .02, .015), 1); box((4, 4, .1), (0, 0, -.05), cloth("cloth", (.03, .035, .06), 2), .0)
    c = good_copper(); o = ingot((0, 0, .058), c, 1.0); subdiv(o, 1); key(o, "rotation_euler", [(0, (0, 0, .0)), (D, (0, 0, .45))])
    for i, (x, y) in enumerate(((.30, .24), (-.29, .30), (.02, .46))): ingot((x, y, .058), c, 1.0, i + 1)
    l = light("AREA", (-.9, .5, .7), (0, 0, .05), 6.5, (1, .82, .6), .22); key(l, "location", [(0, (-1.0, .5, .55)), (D, (.7, .6, .8))]); light("AREA", (0, -.8, 1.0), (0, 0, 0), 3, (.5, .65, 1), .5); light("AREA", (.2, 1.2, .5), (0, 0, 0), 5, (1, .6, .35), .6)
    cam(D, ((-.10, -.74, .52), (0, .06, .04)), ((.04, -.62, .46), (0, .05, .04)), 50, (0, -.08, .06), 4)


def reed_mat(x=0, y=0):
    m = mat("reed", (.38, .27, .13), .85, bump=.8, scale=60, stretch=(.1, 1, 1))
    for i in range(46): path_tube([(x + q, y - .62 + i * .027, .012 + .004 * math.sin(q * 24 + i * math.pi)) for q in np.linspace(-.75, .75, 24)], .014, m)


def s04a(D):
    world((.02, .02, .025), (.04, .025, .015), 1); ground(6, plaster((.22, .14, .085)), .01, 3); reed_mat(); c = bad_copper()
    drops = ((-.20, .14, .055, .12, .3), (.19, .05, .06, .48, 1.4), (-.05, -.20, .055, .86, 2.2), (.02, .06, .118, 1.30, 3.3))
    for x, y, z, t, a in drops:
        o = ingot((x, y, z), c, 1.12, a); o.scale = tuple(np.array(o.scale) * RNG.uniform(.85, 1.1, 3)); P, R = [], []
        for q in np.arange(0, D + .2, .0333):  # fall, one low bounce, settle
            u = q - t; h = max(-4.9 * u * u, 0) if u >= 0 else 4.9 * u * u
            if 0 <= u < .16: h = 4.9 * u * (.16 - u) * 1.6
            P.append((q, (x, y, z + (min(h, 1.6))))); s = max(0, min(1, (.16 - u) / .5)) if u < .16 else 0; R.append((q, (.55 * s, .4 * s, a + .5 * s)))
        key(o, "location", P); key(o, "rotation_euler", R)
    light("AREA", (-1.0, .5, 1.1), (0, 0, 0), 22, (1, .74, .48), .3); light("AREA", (1.0, .9, .9), (0, 0, 0), 12, (.5, .65, 1), .4)
    cam(D, ((.12, -.98, .62), (0, .02, .10)), ((.02, -.86, .58), (0, .02, .08)), 45, (0, -.05, .08), 5)


def door_scene(poses, D, reach=False):
    C.world((.012, .02, .035), (.01, .012, .02), 1); w = plaster(); W, Q = 9, .5
    for sz, at in (((W, Q, 6), (-W / 2 - .62, 0, 3)), ((W, Q, 6), (W / 2 + .62, 0, 3)), ((1.3, Q, 4), (0, 0, 4.25))): box(sz, at, w, .03)
    box((1.7, .56, .16), (0, 0, 2.3), mat("wood", (.12, .06, .03), .8, bump=.7, scale=30, stretch=(1, 6, 6)), .02); box((14, .1, 5), (0, 3.2, 2), mat("room", (1, .55, .22), .9, emit=.8), 0); ground(12, plaster((.25, .16, .10)), .03)
    f = moving(merchant, poses, [D * i / (len(poses) - 1) for i in range(len(poses))]).move((0, -.5, 0)); c = copper()
    for i, (x, y, z) in enumerate(((.95, -.75, .08), (1.25, -.6, .08), (1.1, -.68, .19), (-1.05, -.7, .08))): ingot((x, y, z), c, 1.15, i)
    light("AREA", (0, 1.4, 2.3), (0, -1, 1), 160, (1, .62, .30), 1); light("AREA", (-1.6, -2.3, 2.3), (0, -.6, 1.4), 70, (1, .70, .45), .6); light("AREA", (2.3, -1.6, 2.2), (0, -.5, 1.5), 26, (.45, .6, 1), 1)
    return f


def s04b(D):
    door_scene([{**STAND, "head": (6, -4, 0)}, {**STAND, "head": (-2, 6, 0)}], D)
    robed(LEAN, {**STAND, "neck01": (8, 0, 0)}, (.13, .09, .06), 0).move((.50, -1.75, 0), math.pi - .25)
    cam(D, ((.78, -3.05, 1.60), (.05, 0, 1.38)), ((.58, -2.9, 1.60), (.05, 0, 1.40)), 42, (0, -.6, 1.55), 3.5)


def s05a(D):
    door_scene([{**STAND, "head": (4, -14, 0)}, {**STAND, "head": (0, -4, 0)}, {**STAND, "head": (4, -8, 0)}], D)
    cam(D, ((-.62, -1.85, 1.52), (0, -.5, 1.55)), ((-.44, -1.62, 1.54), (0, -.5, 1.57)), 50, (0, -.62, 1.57), 2.8)


def s05b(D):
    door_scene([{**STAND, "head": (0, 20, 0)}, {**STAND, "head": (3, 8, 3)}], D)
    cam(D, ((.75, -1.55, 1.50), (0, -.5, 1.56)), ((.62, -1.35, 1.52), (0, -.5, 1.57)), 52, (0, -.6, 1.57), 2.8)


def s05c(D):
    door_scene([{**STAND, "head": (6, -2, 0)}, {**STAND, "head": (-7, 0, 0)}], D)
    cam(D, ((-.03, -1.28, 1.56), (0, -.5, 1.58)), ((0, -1.12, 1.57), (0, -.5, 1.585)), 56, (0, -.62, 1.59), 2.8)


def s06a(D):
    desert()
    for i, (x, y, c) in enumerate(((-.55, 1.2, (.16, .11, .075)), (.55, .2, (.11, .085, .075)), (-.05, 2.6, (.19, .14, .09)))): walker(D, c, (x, y, -.02), math.pi, 1.1, 1, i)
    light("SUN", (-3, 22, 4), (0, 0, 1), 6, (1, .66, .36), 1.2); light("AREA", (-3, -3, 3), (0, 1, 1), 110, (1, .75, .55), 2)
    cam(D, ((.5, -3.4, .75), (0, 2, 1.05)), ((.3, -2.2, .85), (0, 3, 1.05)), 34, (0, 1.6, 1), 5)


def s06b(D):
    desert((26, 190, 14)); r = np.random.default_rng(8); dark = mat("shaft", (.03, .02, .015), .8); br = mat("point", (.35, .2, .09), .4, 1)
    for i in range(3): walker(D, (.05, .035, .03), (-3.6 - i * 1.5, 24 + i * .7, -.15), math.pi / 2, 1.2, 1.0, i)
    for i in range(6):  # spears of whoever is watching them pass
        x, y, h, k = r.uniform(-.85, .95), r.uniform(-.2, .8), r.uniform(1.75, 2.35), r.uniform(-.10, .10); path_tube([(x - k * .8, y, -1.6), (x + k * .5, y, h * .5), (x + k, y, h)], .013, dark)
        mesh("tip", [(x + k - .035, y, h + .04), (x + k + .035, y, h + .04), (x + k * 1.12, y, h + .27), (x + k, y - .012, h + .08), (x + k, y + .012, h + .08), (x + k, y, h - .05)], [(0, 3, 2), (3, 1, 2), (1, 4, 2), (4, 0, 2), (0, 5, 3), (5, 1, 3), (1, 5, 4), (5, 0, 4)], br, False)
    for x, y, a in ((-.62, .2, .5), (.70, .45, -.4)): robed(LEAN, {**STAND, "head": (0, 0, 0)}, (.025, .02, .02), 0).move((x, y, -.62), math.pi + a)
    light("SUN", (3, 22, 3), (0, 0, 1), 5, (1, .60, .32), 1.2)
    cam(D, ((-.35, -3.4, 1.35), (-.2, 24, 1.9)), ((.15, -2.9, 1.35), (.6, 24, 1.9)), 38, (0, 24, 1), 5)


def s06c(D):
    C.copper_messenger(False); old = next(o for o in bpy.context.scene.objects if o.name.startswith("root")); s = bpy.data.objects["sack"]
    for o in [*old.children, old]: bpy.data.objects.remove(o)
    grip = H.curl(H.shape(LEAN), "R", (60, 65, 40), (10, 20, 20)) | {"neck01": (16, 0, 0), "spine03": (5, 0, 0)}
    f = walker(D, None, (0, 0, 0), math.pi, .8, 1, 0, lambda p: robed(LEAN, p, (.16, .11, .075), 0, reach=(("R", (-3.4, 1.4, .8), (-1, -.4, -.5)),)), grip)
    s.parent = f.root; s.matrix_parent_inverse = Matrix.Rotation(math.pi, 4, "Z").inverted()
    cam(D, ((.45, -2.7, .85), (.2, 0, .95)), ((.15, -2.1, .75), (.12, 1.6, 1.0)), 37, (0, .8, 1), 5)


def hand_scene(D, presses, a, b, lens=52, seed=9):
    """A hand presses signs into wet clay. presses are the seconds when the reed goes in."""
    world((.03, .035, .045), (.02, .015, .012), 1); s = 1.7; w, h = .62 * s, 1.0 * s
    wet = mat("wet", (.34, .21, .12), .42, bump=.3, scale=55, vary=.15, coat=.15); rows = 11; S = signs(cuneiform(640, int(640 * h / w), rows, seed), rows)
    first = next(i for i, q in enumerate(S) if q[0] > 640 * h / w * .47 and q[2] > 640 * .30)
    t, S = written(w, h, .16 * s, rows, seed, first, first + len(presses), presses, 640, wet)
    t.rotation_euler = (math.radians(-38), 0, math.radians(6)); t.location = (-.02, .05, -.62 * s + .08); bpy.context.view_layer.update()
    n = Vector(t.data.vertices[0].co)
    def spot(q):
        y, x = (q[0] + q[1]) / 2, (q[2] + q[3]) / 2; return t.matrix_world @ t.data.vertices[int(y) * 640 + int(x)].co
    P = [spot(q) for q in S[first:first + len(presses)]]; before = set(bpy.context.scene.objects); f = writer(P[0]); bpy.data.materials["robe"].node_tree.nodes["Bump"].inputs["Strength"].default_value = .08; out = Vector((.25, -.55, .75)).normalized()
    new = [o for o in bpy.context.scene.objects if o not in before and o.parent is None]; M0 = [o.matrix_world.copy() for o in new]; K = []
    for i, (p, at) in enumerate(zip(P, presses)): K += [(max(at - .16, 0), p + out * .045), (at + .02, p - out * .004), (at + .12, p), (at + .24, p + out * .045)]
    for o, m in zip(new, M0):
        l0 = m.to_translation(); st = {round(q, 3): l0 + (v - P[0]) for q, v in K}; key(o, "location", sorted(st.items()))
    light("AREA", (-1.2, -.3, .75), (0, 0, 0), 38, (1, .74, .48), .25); light("AREA", (1.0, .8, 1.0), (0, 0, .1), 18, (.5, .65, 1), .5)
    c = sum(P, Vector()) / len(P); cam(D, (c + Vector(a), c), (c + Vector(b), c), lens, c, 4)


def s07(D): hand_scene(D, [.35 + .52 * i for i in range(int((D - .4) / .52) + 1)], (-.05, -.86, .60), (-.12, -.66, .50))


def s08a(D):
    world((.03, .035, .045), (.02, .015, .012), 1); rows, seed, w, h = 9, 21, 1.0, 1.5
    S = signs(cuneiform(640, 960, rows, seed), rows); a = next(i for i, q in enumerate(S) if q[0] > 960 * .33); n = int(D / .20)
    t, _ = written(w, h, .22, rows, seed, a, a + n, [.05 + .20 * i for i in range(n)], 640, mat("wet", (.36, .225, .13), .45, bump=.3, scale=55, vary=.15, coat=.12)); t.location = (0, 0, -.75)
    light("AREA", (-1.1, -.55, .75), (0, 0, .05), 34, (1, .70, .42), .2); light("AREA", (1.2, -.4, -.3), (0, 0, 0), 5, (.45, .6, 1), .5)
    cam(D, ((-.30, -1.12, .10), (-.08, 0, .13)), ((.12, -.98, .02), (.04, 0, .05)), 46, (0, -.1, .1), 5)


def s08b(D):
    portrait_room((.17, .10, .07))
    moving(lambda p: nanni(p, CROSS), [{**STAND, "head": (12, 8, 0)}, {**STAND, "head": (-2, 0, 0)}, {**STAND, "head": (1, -3, 0)}], [0, D * .45, D]).move()
    light("AREA", (-1.0, -1.2, 1.35), (0, 0, 1.55), 24, (1, .62, .32), .35); light("AREA", (1.4, .8, 2.0), (0, 0, 1.55), 34, (.45, .6, 1), .5)
    cam(D, ((-.10, -1.18, 1.52), (0, 0, 1.545)), ((-.02, -.96, 1.53), (0, 0, 1.55)), 54, (0, -.13, 1.55), 2.8)


HOLD = (("L", (1.15, 3.3, 3.9), (.7, -.6, -.5)), ("R", (-1.15, 3.3, 3.9), (-.7, -.6, -.5)))


def s09a(D):
    portrait_room((.20, .15, .10)); v = H.shape(NANNI); grip = H.curl(v, "L", (12, 18, 14)) | H.curl(v, "R", (12, 18, 14))
    tilt = [{**grip, "neck01": (14, 8, 0), "head": (12, 6, 0)}, {**grip, "neck01": (18, -4, 0), "head": (12, -10, 0)}]
    f = moving(lambda p: nanni(p, reach=HOLD), tilt, [0, D]).move()
    o = ingot((0, -.50, 1.24), copper(), 1.2); key(o, "rotation_euler", [(0, (.12, .05, 0)), (D, (-.05, -.08, .25))])
    for i in range(7): ingot((-.9 + i * .3, 1.2, .95 + .02 * (i % 2)), bad_copper() if i % 3 else copper(), 1.0, i)
    box((3, .5, .08), (0, 1.2, .87), wood(), .01); light("AREA", (-1.2, -1.5, 2.1), (0, -.2, 1.35), 44, (1, .78, .52), .4); light("AREA", (1.5, .6, 2.0), (0, 0, 1.4), 30, (.45, .6, 1), .5)
    cam(D, ((.55, -1.95, 1.62), (0, -.15, 1.36)), ((.25, -1.75, 1.66), (0, -.15, 1.38)), 46, (0, -.3, 1.4), 3.5)


def s09b(D):
    world((.02, .02, .025), (.04, .025, .015), 1); box((2.6, 1.4, .08), (0, 0, .96), wood(), .012); box((9, .2, 6), (0, 1.9, 2), plaster((.20, .15, .10)), 0); ground(8, plaster((.2, .13, .08)), .01)
    good, bad = copper(), bad_copper(); T0, T1 = .25, min(1.05, D * .7)
    ends = ((-1.3, 2.75, 4.3), (-4.5, 2.75, 4.0)); base = H.curl(H.shape(NANNI), "R", (10, 12, 8), (4, 4, 4), (0, 0, -18))
    n = 5; poses = [H.reach(H.shape(NANNI), {**base, "spine03": (12, 0, 0), "neck01": (16, 0, 0), "head": (8, 6 - 8 * i, 0)}, "R", np.array(ends[0]) * (1 - i / 4) + np.array(ends[1]) * i / 4, (-.8, -.4, -.5)) for i in range(n)]
    f = moving(nanni, poses, [T0 + (T1 - T0) * i / 4 for i in range(n)]).move((0, .62, 0))
    o = ingot((-.30, .16, 1.058), bad, 1.1); key(o, "location", [(0, (-.30, .16, 1.058)), (T0 + .08, (-.30, .16, 1.058)), (T1, (-.62, .16, 1.058)), (D, (-.64, .16, 1.058))]); ingot((.16, .12, 1.058), good, 1.05, 1); ingot((.46, .20, 1.058), good, 1.05, 2)
    light("AREA", (.9, -.9, 2.0), (0, 0, 1.0), 34, (1, .76, .48), .3); light("AREA", (-1.4, .6, 1.8), (0, 0, 1.0), 16, (.45, .6, 1), .5)
    cam(D, ((-.02, -1.45, 1.62), (-.20, .2, 1.20)), ((-.18, -1.30, 1.58), (-.27, .2, 1.18)), 42, (-.3, .1, 1.08), 4)


def lamp(at):
    x, y, z = at; c = mat("lamp", (.30, .15, .08), .8, bump=.4); o = ingot((x, y, z + .03), c, .55); o.scale = (.075, .055, .06)
    fl = mat("flame", (1, .50, .12), emit=22); V = [(x + .062 + .008 * math.sin(math.pi * s) * math.cos(a), y + .008 * math.sin(math.pi * s ** .7) * math.sin(a), z + .035 + .055 * s) for s in np.linspace(0, 1, 9) for a in np.linspace(0, 6.2832, 10, endpoint=False)]
    q = np.arange(90).reshape(9, 10); mesh("flame", V, np.stack([q[:-1], np.roll(q, -1, 1)[:-1], np.roll(q, -1, 1)[1:], q[1:]], -1).reshape(-1, 4), fl)
    d = bpy.data.lights.new("l", "POINT"); d.energy, d.color, d.shadow_soft_size = 3.2, (1, .55, .22), .015; l = bpy.data.objects.new("l", d); l.location = (x + .07, y, z + .10); bpy.context.scene.collection.objects.link(l)
    r = np.random.default_rng(2); [(setattr(d, "energy", 3.2 * r.uniform(.86, 1.1)), d.keyframe_insert("energy", frame=frame(i * .16))) for i in range(40)]


def letter(at=(0, 0, 0), s=.12, seed=21, rows=13, flat=True, m=None, crack=False, turn=0):
    t = tablet(1, 1.9, .42, rows, m, 520, crack, seed); t.scale = (s,) * 3; t.location = at
    t.rotation_euler = (math.radians(-90) if flat else 0, 0, turn); return t


def s10a(D):
    world((.012, .015, .025), (.02, .014, .01), 1); box((3, 1.6, .08), (0, 0, -.04), wood(), .01); box((9, .2, 6), (0, 1.6, 1.5), plaster((.15, .10, .07)), 0)
    t = letter((-.02, -.16, .038), .17, turn=.22); lamp((-.24, .20, 0)); path_tube([(.17, -.1, .006), (.19, .02, .006), (.21, .12, .006), (.23, .2, .006)], .005, mat("reed", (.52, .36, .14), .55, bump=.4, scale=60))
    light("AREA", (.9, .4, .8), (0, 0, 0), 5, (.4, .55, 1), .4); light("AREA", (-.8, -.5, .8), (0, 0, 0), 9, (1, .66, .38), .3)
    cam(D, ((.12, -.70, .62), (0, .02, .02)), ((-.02, -.60, .50), (0, .02, .03)), 46, (0, -.03, .05), 4)


def s10b(D):
    world((.012, .016, .03), (.015, .012, .012), 1); box((1.7, .8, .07), (0, 0, .72), wood(), .01); [box((.07, .07, .7), (x, y, .35), wood(), .01) for x in (-.75, .75) for y in (-.3, .3)]
    ground(10, plaster((.18, .115, .07)), .012); w = plaster((.20, .13, .085)); box((9, .3, 1.5), (0, 1.7, .75), w, .03); box((9, .3, 2), (0, 1.7, 3.3), w, .03); [box((4.1, .3, 1), (s * 2.55, 1.7, 1.9), w, .03) for s in (-1, 1)]
    box((3, .1, 3), (0, 3.2, 2), mat("dusk", (.10, .20, .42), .9, emit=.8), 0); letter((0, -.10, .775), .16, turn=.1)
    light("AREA", (0, 2.6, 2.6), (0, -.1, .7), 70, (.45, .62, 1), .7); light("AREA", (-1.4, -1.6, 1.8), (0, 0, .8), 5, (1, .55, .28), .4)
    cam(D, ((.12, -1.55, 1.42), (0, .2, .93)), ((.04, -2.0, 1.48), (0, .2, .96)), 36, (0, -.1, .8), 5)


def ruins(D, seed=6, n=26):
    r = np.random.default_rng(seed); b = plaster((.40, .27, .165))
    for i in range(n):
        x, y = r.uniform(-9, 9), r.uniform(3, 26); w, h = r.uniform(1, 3.4), r.uniform(.4, 1.7) * (1 if y > 6 else .5); a = r.choice([0, math.pi / 2]) + r.normal(0, .05)
        k = 14; V = []; q = np.linspace(-w / 2, w / 2, k); top = h * (.45 + .55 * np.abs(np.interp(np.arange(k), np.arange(0, k + 3, 3), r.uniform(0, 1, len(np.arange(0, k + 3, 3)))))) + r.uniform(-.03, .03, k)
        for sg in (-.24, .24): V += [(x_, sg, -.6) for x_ in q] + [(x_, sg * .8, t_) for x_, t_ in zip(q, top)]
        F = [(j, j + 1, j + 1 + k, j + k) for j in range(k - 1)] + [(2 * k + j + 1, 2 * k + j, 3 * k + j, 3 * k + j + 1) for j in range(k - 1)] + [(k + j, k + j + 1, 3 * k + j + 1, 3 * k + j) for j in range(k - 1)] + [(0, k, 3 * k, 2 * k), (k - 1, 3 * k - 1, 4 * k - 1, 2 * k - 1)]
        o = mesh("ruin", V, F, b, False); o.location, o.rotation_euler = (x, y, 0), (0, 0, a); m = o.modifiers.new("b", "BEVEL"); m.width, m.segments = .04, 2


def s11a(D):
    """Centuries pass: the sun crosses the sky over the buried city."""
    world((.16, .30, .55), (.85, .68, .46), .75, .52, .18); ground(120, sand((.50, .33, .18)), 1.0, .11, 440, (0, 40, -.25), .008); ruins(D, 6, 30)
    ziggurat((2, 60, -.5), 3.2, plaster((.42, .28, .17)), True); l = light("SUN", (-9, 2, 2), (0, 0, 0), 4.6, (1, .80, .56), .6); K = []
    for i in range(13):
        a = math.radians(14 + 152 * i / 12); K.append((D * i / 12, (Vector((0, 0, 0)) - Vector((-math.cos(a) * 9, -3.5, math.sin(a) * 7))).to_track_quat("-Z", "Y").to_euler()))
    key(l, "rotation_euler", K); cam(D, ((-.6, -4.6, 1.5), (0, 12, .9)), ((.5, -3.6, 1.25), (.3, 12, .9)), 32, (0, 6, .5), 8)


def house(m):
    """Low excavated mudbrick rooms seen from above: (size, place) walls."""
    for wall, ((w, d), (x, y)) in enumerate((((5.2, .42), (0, 2.3)), ((.42, 4.6), (-2.4, 0)), ((.42, 4.6), (2.4, 0)), ((1.5, .42), (-1.65, -2.2)), ((2.1, .42), (1.35, -2.2)), ((.36, 1.9), (.45, 1.25)), ((1.4, .36), (1.5, -.35)))):
        n, r = max(1, round(w / .34)), max(1, round(d / .34)); core = plaster((.25, .16, .095)); box((w * .97, d * .93, .78), (x, y, .39 - .003 * wall), core, 0)  # two tops at one height would turn black where walls meet
        for k in range(11):  # courses overlap by half a brick along the wall
            for i in range(n + (k % 2 if w > d else 0)):
                for j in range(r + (k % 2 if d >= w else 0)):
                    if k > 7 and RNG.random() < (k - 7) * .20: continue
                    u, v = (i + .5 - .5 * (k % 2 and w > d)) / n, (j + .5 - .5 * (k % 2 and d >= w)) / r
                    o = box((w / n * .965, d / r * .965, .092), (x - w / 2 + u * w + RNG.normal(0, .008), y - d / 2 + v * d + RNG.normal(0, .008), k * .1 + .05 - .003 * wall), m, .014, 2); o.rotation_euler = (0, 0, RNG.normal(0, .02))


def s11b(D):
    world((.30, .42, .62), (.90, .76, .56), .55, .5, .3); house(plaster((.40, .255, .15))); ground(7, plaster((.30, .195, .12)), .03, 1.4, 160)
    from mathutils import noise
    n = 240; g = np.linspace(-4.2, 4.2, n); X, Y = np.meshgrid(g, g); N_ = np.array([[noise.fractal(Vector((x * .8, y * .8, 4)), 1, 2, 5) for x in g] for y in g])
    lo = np.where((np.abs(X) < 2.75) & (np.abs(Y) < 2.65), -.35, .98 - .12 * N_); k = np.hanning(17); k /= k.sum(); lo = np.apply_along_axis(np.convolve, 0, np.apply_along_axis(np.convolve, 1, lo, k, "same"), k, "same"); edge = np.maximum(np.abs(X), np.abs(Y)) > 3.4; lo[edge] = (.98 - .12 * N_)[edge]
    hi = 1.22 + .10 * N_; Y[0] -= 2; q = np.arange(n * n).reshape(n, n); o = mesh("sand", np.stack([X, Y, hi], -1).reshape(-1, 3), np.stack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]], -1).reshape(-1, 4), sand((.52, .35, .20)))  # the near row is pulled back so the ground fills the first frames
    o.shape_key_add(name="base"); late = .5 + .5 * np.sin(X * 1.1 + 1) * np.cos(Y * .9)
    for i in range(6):  # the sand sinks unevenly, like water leaving a basin
        s = np.clip((i + 1) / 6 * 1.7 - .7 * late, 0, 1); s = s * s * (3 - 2 * s); z = hi * (1 - s) + np.minimum(lo, hi) * s
        kf = o.shape_key_add(name="k"); kf.data.foreach_set("co", np.stack([X, Y, z], -1).astype("f4").ravel()); T = [D * .80 * j / 6 for j in range(7)]
        for j, t in enumerate(T): kf.value = float(j == i + 1); kf.keyframe_insert("value", frame=frame(t))
    [setattr(z, "interpolation", "LINEAR") for l in o.data.shape_keys.animation_data.action.layers for st in l.strips for b in st.channelbags for c in b.fcurves for z in c.keyframe_points]
    letter((-1.0, .5, .09), .16, turn=.5, crack=True); light("SUN", (-5, -3, 5.5), (0, 0, 0), 4.6, (1, .82, .58), .8)
    cam(D, ((1.0, -5.6, 5.6), (0, -.1, .3)), ((.2, -4.6, 4.6), (-.1, .1, .2)), 34, (0, 0, .5), 8)


def dirt():
    return mat("dirt", (.27, .175, .105), .97, bump=1, scale=45, vary=.25)


TABLETS = (((0, 0, .02), .16, 21, .12), ((.42, .30, .015), .13, 31, -.5), ((-.40, .36, .01), .14, 41, .7), ((.12, .72, .01), .12, 51, 1.3), ((-.55, -.12, .005), .11, 61, -.9), ((.62, -.14, .0), .12, 71, .4), ((-.22, .98, .0), .12, 81, -.3), ((.66, .84, .0), .13, 91, .9))


def dig():
    world((.02, .025, .035), (.02, .016, .012), 1); ground(5, dirt(), .05, 2.2, 340); r = np.random.default_rng(1); m = plaster((.33, .22, .13))
    for _ in range(170):
        x, y, s = r.uniform(-1.3, 1.3), r.uniform(-.8, 1.8), r.uniform(.006, .035)
        if min((x - q[0][0]) ** 2 + (y - q[0][1]) ** 2 for q in TABLETS) > .035: o = ingot((x, y, .01), m, s / .13, r.uniform(0, 6)); o.scale = (s, s * r.uniform(.6, 1), s * 1.4)
    out = []
    for at, s, seed, turn in TABLETS:
        t = letter((at[0] + math.sin(turn) * s * .95, at[1] - math.cos(turn) * s * .95, at[2] + .018), s, seed, 11, crack=seed != 31, turn=turn); t.rotation_euler = (math.radians(-88), math.radians(3 * (-1) ** seed), turn); out.append(t)
    return out


def s12a(D):
    dig(); l = light("SPOT", (-.7, -.5, 1.3), (0, 0, 0), 60, (1, .80, .55), .05, angle=24)
    key(l, "rotation_euler", [(D * i / 8, (Vector((-.45 + .45 * min(1, i / 4), .1 * (1 - min(1, i / 4)), 0)) - l.location).to_track_quat("-Z", "Y").to_euler()) for i in range(9)]); light("AREA", (1, 1, 1.2), (0, 0, 0), 4, (.45, .6, 1), .6)
    cam(D, ((.10, -.66, .60), (0, .0, .02)), ((.02, -.52, .50), (0, .0, .03)), 48, (0, -.02, .05), 4)


def s12b(D):
    dig(); l = light("SPOT", (-.9, -.6, 1.9), (0, 0, 0), 150, (1, .80, .55), .05, angle=20); key(l.data, "spot_size", [(0, math.radians(20)), (D * .8, math.radians(74)), (D, math.radians(78))]); light("AREA", (1.2, 1.4, 1.4), (0, .3, 0), 7, (.45, .6, 1), .7)
    cam(D, ((.02, -.55, .75), (0, .05, .02)), ((.08, -.95, 1.55), (.03, .28, .0)), 40, (0, .1, .03), 6)


def lit(D, i, a, b):
    t = dig()[i]; bpy.context.view_layer.update(); c = Vector(TABLETS[i][0]); l = light("SPOT", c + Vector((-.5, .45, .9)), c, 0, (1, .78, .50), .04, angle=22); key(l.data, "energy", [(0, 1), (.35, 48), (D, 54)]); light("AREA", (1, 1, 1.2), c, 3, (.45, .6, 1), .6)
    cam(D, (c + Vector(a), c), (c + Vector(b), c), 50, c, 4)


def s13a(D): lit(D, 1, (-.18, -.52, .55), (-.05, -.44, .48))
def s13b(D): lit(D, 2, (.22, -.56, .50), (.08, -.46, .48))


def s14(D):
    world((.015, .018, .025), (.012, .010, .008), 1); t = tablet(1, 1.7, .3, 13, None, 900, True, 21); t.location = (0, 0, -.85); u = 1.7 / 13; z = .85 - 7.5 * u
    l = light("AREA", (-1.0, -.42, z + .55), (0, 0, z), 13, (1, .74, .46), .14); light("AREA", (1.1, -.5, z - .4), (0, 0, z), 2.5, (.4, .55, 1), .4)
    s = light("SPOT", (-.9, -1.3, z + .1), (-.5, 0, z), 26, (1, .80, .52), .02, angle=8); key(s, "rotation_euler", [(D * i / 8, (Vector((-.45 + .80 * i / 8, 0, z)) - s.location).to_track_quat("-Z", "Y").to_euler()) for i in range(9)])
    cam(D, ((-.10, -1.45, z - .12), (0, 0, z + .02)), ((.02, -.62, z - .04), (.03, 0, z)), 46, (.02, -.13, z), 4)


def s15(D):
    world((.015, .017, .022), (.012, .012, .014), 1); sv = mat("silver", (.78, .77, .74), .22, 1, bump=.35, scale=55, vary=.12, dirt=((.05, .045, .04), -.02, 1.4)); from mathutils import noise
    G = np.linspace(-.9, .9, 220); V = [(x, y, .035 * noise.fractal(Vector((x * 2.6, y * 2.6, 7)), 1, 2, 3) - .05 * math.exp(-(x * x + y * y) / .03)) for y in G for x in G]; q = np.arange(220 * 220).reshape(220, 220)
    mesh("cloth", V, np.stack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]], -1).reshape(-1, 4), mat("dark", (.030, .018, .035), .92, bump=.3, scale=220, vary=.18))
    path_tube([(.062 * (1 + .03 * math.sin(a * 3)) * math.cos(a), .062 * math.sin(a), -.020 + .0029 * a + .0015 * math.sin(a * 1.7)) for a in np.linspace(0, 6.2832 * 2.3, 60)], .0085, sv)  # silver was carried as coils and cut by weight
    for i, (x, y, a) in enumerate(((.105, -.05, .6), (-.10, -.075, 2.0), (.02, -.115, 1.1))): o = box((.034, .017, .012), (x, y, .004), sv, .003); o.rotation_euler = (.15, .1, a)
    l = light("AREA", (-.5, .3, .35), (0, 0, 0), 3.2, (1, .86, .68), .10); key(l, "location", [(0, (-.55, .2, .3)), (D, (.35, .42, .42))]); light("AREA", (.4, -.4, .5), (0, 0, 0), 1.0, (.45, .62, 1), .25); light("AREA", (0, .6, .25), (0, 0, 0), 2.2, (1, .7, .45), .3)
    cam(D, ((.06, -.36, .27), (0, 0, .01)), ((-.02, -.26, .20), (0, 0, .015)), 48, (0, -.03, .015), 5)


def halves(D, up):
    """His face with one side in the dark; up brings the other side out."""
    world((.004, .005, .008), (.004, .004, .005), 1)
    moving(merchant, [{**STAND, "head": (3, 5 if up else -5, 0)}, {**STAND, "head": (-1, 0, 0)}], [0, D]).move()
    a = light("AREA", (-1.25, -.35, 1.75), (0, -.05, 1.56), 26, (1, .52, .26), .3); b = light("AREA", (1.25, -.35, 1.75), (0, -.05, 1.56), .01, (.62, .78, 1), .3)
    if up: key(b.data, "energy", [(0, .01), (D * .2, .5), (D * .65, 30), (D, 32)]); key(a.data, "energy", [(0, 26), (D, 20)])


def s16a(D): halves(D, False); cam(D, ((.02, -1.12, 1.55), (0, 0, 1.555)), ((.0, -.98, 1.55), (0, 0, 1.555)), 54, (0, -.13, 1.56), 2.8)
def s16b(D): halves(D, True); cam(D, ((.0, -.98, 1.55), (0, 0, 1.555)), ((-.02, -.80, 1.555), (0, 0, 1.56)), 54, (0, -.13, 1.56), 2.8)


def s17a(D):
    world((.008, .010, .014), (.008, .007, .006), 1); t = letter((0, 0, 0), .5, 21, 13, False, crack=True); t.location = (0, 0, -.475)
    e = bpy.data.objects.new("turn", None); bpy.context.scene.collection.objects.link(e); t.parent = e; key(e, "rotation_euler", [(0, (0, 0, .25)), (D, (0, 0, 1.32))])
    light("AREA", (-1.2, -.7, .7), (0, 0, 0), 24, (1, .72, .45), .3); light("AREA", (1.2, -.5, .6), (0, 0, 0), 10, (.42, .6, 1), .4)
    cam(D, ((0, -1.75, .05), (0, 0, 0)), ((0, -1.62, .05), (0, 0, 0)), 50, (0, -.1, 0), 5)


def s17b(D):
    world((.42, .48, .56), (.80, .76, .68), .62, .52, .22); ground(140, sand((.44, .31, .19)), .8, .11, 440, (0, 45, -.25), .008); ruins(D, 11, 34); ziggurat((0, 44, -.5), 3.6, plaster((.40, .28, .18)), True)
    light("SUN", (-7, -2, 4), (0, 0, 0), 2.6, (1, .84, .66), 3); cam(D, ((-1.2, -4.2, 2.1), (.2, 14, 1.6)), ((.2, -3.6, 2.5), (.2, 14, 1.6)), 32, (0, 12, 1), 8)


def s17c(D):
    world((.03, .032, .04), (.04, .03, .02), 1); ground(6, plaster((.24, .155, .095)), .012, 3); reed_mat()
    m = bpy.data.materials["reed"]; n, l = m.node_tree.nodes, m.node_tree.links; bc = n["Principled BSDF"].inputs["Base Color"]
    geo, nz = n.new("ShaderNodeNewGeometry"), n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 14, 8; l.new(geo.outputs["Position"], nz.inputs["Vector"])
    for x, y in ((-.21, .15), (.20, .10), (-.03, -.20)):  # green and black stains where the ingots lay
        d, wob, r, mix = [n.new("ShaderNode" + k) for k in ("VectorMath", "Math", "ValToRGB", "Mix")]; d.operation = "DISTANCE"; d.inputs[1].default_value = (x, y, .02); l.new(geo.outputs["Position"], d.inputs[0])
        wob.operation = "MULTIPLY_ADD"; wob.inputs[1].default_value = .07; l.new(nz.outputs["Fac"], wob.inputs[0]); l.new(d.outputs["Value"], wob.inputs[2]); l.new(wob.outputs[0], r.inputs[0]); e = r.color_ramp.elements
        e[0].position, e[1].position, e[0].color, e[1].color = .10, .185, (.45, .45, .45, 1), (0, 0, 0, 1); k = e.new(.155); k.color = (.88, .88, .88, 1)
        mix.data_type = "RGBA"; l.new(r.outputs[0], mix.inputs[0]); l.new(bc.links[0].from_socket, mix.inputs[6]); mix.inputs[7].default_value = (.045, .085, .06, 1); l.new(mix.outputs[2], bc)
    l = light("AREA", (-1.0, .5, 1.1), (0, 0, 0), 20, (1, .74, .48), .3); key(l.data, "energy", [(0, 20), (D, 9)]); light("AREA", (1.0, .9, .9), (0, 0, 0), 10, (.5, .65, 1), .4)
    cam(D, ((.02, -.80, .66), (0, .0, .02)), ((.10, -1.0, .82), (0, .0, .02)), 45, (0, 0, .03), 5)


def s18(D):
    world((.010, .012, .016), (.008, .008, .010), 1); box((9, .2, 6), (0, 2.4, 1.5), plaster((.035, .06, .05)), 0); box((.52, .42, 1.0), (0, 0, .5), mat("plinth", (.05, .05, .055), .45), .008)
    t = letter((0, 0, 1.035), .13, 21, 13, False, crack=True); t.rotation_euler = (math.radians(-9), 0, math.radians(8)); st = mat("mount", (.02, .02, .02), .4, .8); box((.12, .09, .035), (0, .01, 1.0175), st, .004)
    g = bpy.data.materials.new("glass"); g.use_nodes = True; n, l = g.node_tree.nodes, g.node_tree.links; n.clear(); o, mx, tr, gl, fr = [n.new("ShaderNode" + k) for k in ("OutputMaterial", "MixShader", "BsdfTransparent", "BsdfGlossy", "Fresnel")]
    gl.inputs["Roughness"].default_value = .02; fr.inputs[0].default_value = 1.35; l.new(fr.outputs[0], mx.inputs[0]); l.new(tr.outputs[0], mx.inputs[1]); l.new(gl.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], o.inputs[0])
    for sz, at in (((.46, .003, .46), (0, -.18, 1.23)), ((.003, .36, .46), (-.23, 0, 1.23)), ((.003, .36, .46), (.23, 0, 1.23))): box(sz, at, g, 0)
    ed = mat("edge", (.45, .55, .52), .2, emit=.12)
    for x in (-.23, .23): box((.005, .005, .46), (x, -.18, 1.23), ed, 0)
    for y in (1.0, 1.46): box((.465, .006, .006), (0, -.18, y), ed, 0)
    light("SPOT", (-.35, -.6, 2.6), (0, 0, 1.12), 95, (1, .86, .66), .04, angle=17); light("AREA", (.9, .5, 1.7), (0, 0, 1.15), 5, (.45, .7, .75), .4); light("SPOT", (0, 1.2, 3), (0, 2.3, 1.2), 60, (.5, .9, .75), .3, angle=60); light("AREA", (-1.4, -1.8, 1.9), (0, 0, 1.2), 3, (1, .8, .6), .25)
    cam(D, ((.14, -1.10, 1.24), (0, 0, 1.15)), ((.03, -.70, 1.19), (0, 0, 1.145)), 46, (0, -.03, 1.16), 4)


# builder and video frames per rendered key; cuts.py says when each shot starts
SHOTS = {
    "01a": (s01a, 6), "01b": (s01b, 4), "02a": (s02a, 6), "02b": (s02b, 6), "02c": (s02c, 6), "03a": (s03a, 4),
    "03b": (s03b, 4), "04a": (s04a, 2), "04b": (s04b, 5), "05a": (s05a, 5), "05b": (s05b, 5), "05c": (s05c, 4),
    "06a": (s06a, 3), "06b": (s06b, 2), "06c": (s06c, 5), "07": (s07, 2), "08a": (s08a, 3), "08b": (s08b, 4),
    "09a": (s09a, 5), "09b": (s09b, 3), "10a": (s10a, 5), "10b": (s10b, 6), "11a": (s11a, 4), "11b": (s11b, 4),
    "12a": (s12a, 4), "12b": (s12b, 4), "13a": (s13a, 5), "13b": (s13b, 5), "14": (s14, 4), "15": (s15, 4),
    "16a": (s16a, 5), "16b": (s16b, 5), "17a": (s17a, 4), "17b": (s17b, 6), "17c": (s17c, 6), "18": (s18, 5),
}


def plan():
    """[(id, first video frame, end frame, builder, step)]"""
    from cuts import cuts
    return [(sid, a, b, *SHOTS[sid]) for sid, a, b in cuts()]


if __name__ == "__main__":  # cuts and the number of pictures to render
    P = plan(); assert all(b - a >= 20 for _, a, b, _, _ in P), "a shot is shorter than two thirds of a second"
    for s, a, b, _, st in P: print(s, f"{a / 30:6.2f} {(b - a) / 30:.2f}s", len(range(0, b - a + st - 1, st)))
    print("keys", sum(len(range(0, b - a + st - 1, st)) for _, a, b, _, st in P), "of", P[-1][2], "frames")
