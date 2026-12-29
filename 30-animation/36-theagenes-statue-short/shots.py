"""The shots of the Theagenes short. Each function builds one shot that lasts D seconds; SHOTS ties it to the words it starts on."""
from greek import *


def s01a(D):
    C.statue_face_seabed(False); o = bpy.context.scene.camera.location - Vector((.03, -.98, 0)); cam(D, (o + Vector((.09, -1.05, .02)), o + Vector((0, 0, -.015))), (o + Vector((.0, -.76, .0)), o), 50, o + Vector((0, -.1, 0)), 5)


def s01b(D):
    square(); plinth(); raised()
    cam(D, ((.95, -2.3, 1.35), (0, 0, 2.80)), ((.50, -1.55, 1.75), (0, 0, 2.93)), 46, (0, -.1, 2.9), 4)


def arena(sun=(-5, -4, 4.5)):
    world((.22, .36, .60), (.95, .74, .50), .8, .52, .2); ground(60, sand((.52, .37, .21)), .06, .3, 220, (0, 20, 0)); s = stone((.60, .52, .40))
    for i in range(7): box((44, 1.2, .5 + .5 * i), (0, 13 + 1.2 * i, .25 + .25 * i), s, .03)
    r = np.random.default_rng(3); src = [cast(man({**STAND, "head": (0, a, 0)}, c)) for a, c in ((12, (.42, .10, .05)), (-10, (.55, .48, .36)), (4, (.10, .15, .24)))]
    for i in range(150):
        k, row = src[i % 3], int(r.integers(0, 7)); e = empty((r.uniform(-9, 9), 12.9 + 1.2 * row, .5 + .5 * row), r.normal(0, .15))
        for o in k: link(o.copy(), e)
    light("SUN", sun, (0, 0, 0), 4.6, (1, .82, .58), .8)


def s02a(D):
    arena(); moving(lambda p: athlete(p, True), [{**STAND, "head": (8, 22, 0), "neck01": (4, 4, 0)}, {**STAND, "head": (0, 4, 0)}], [0, D]).move()
    light("AREA", (1.2, -1.6, 1.8), (0, 0, 1.5), 22, (1, .85, .68), .6)
    cam(D, ((.30, -1.60, 1.42), (0, 0, 1.50)), ((.10, -1.22, 1.46), (0, 0, 1.54)), 48, (0, -.12, 1.55), 2.8)


def s02b(D):
    arena(); v = H.shape(FIGHTER); base = {**fists(v), "upperleg01.L": (-22, 0, 8), "lowerleg01.L": (18, 0, 0), "upperleg01.R": (16, 0, -8), "lowerleg01.R": (14, 0, 0), "spine03": (6, 0, 0)}
    def arms(l, r, twist): p = {**base, "spine02": (0, twist, 0), "head": (6, -twist, 0)}; return H.reach(v, H.reach(v, p, "L", l, (.6, -1, 0)), "R", r, (-.6, -1, 0))
    guard = arms((1.3, 5.4, 3.6), (-1.1, 5.2, 2.6), 0); jab = arms((.6, 5.9, 6.2), (-1.0, 5.5, 2.4), -14); cross = arms((1.1, 5.5, 2.6), (-.3, 5.9, 6.4), 20); T = [0, .28, .42, .62, .84, 1.0, 1.25, max(D, 1.4)]
    moving(lambda p: athlete(p), [guard, guard, jab, guard, guard, cross, guard, guard], T).move((0, 0, 0), .30)
    light("AREA", (1.6, -1.8, 1.4), (0, 0, 1.2), 26, (1, .85, .68), .6)
    cam(D, ((-.55, -2.75, 1.05), (.05, 0, 1.22)), ((-.35, -2.35, 1.0), (.05, 0, 1.25)), 40, (0, -.3, 1.4), 4)


def s02c(D):
    """Fourteen hundred crowns, counted: 35 rows of 40."""
    world((.45, .32, .20), (.95, .68, .40), .45); m = marble((.42, .37, .30)); box((400, 400, .2), (0, 190, -.1), m, 0); src = [crown(.095, olive(c)) for c in ((.14, .19, .055), (.19, .20, .05), (.10, .15, .05))]
    for i in range(35):
        for j in range(40):
            e = empty(((j - 19.5) * .27 + RNG.normal(0, .012), i * .27 - .9 + RNG.normal(0, .012), 0), RNG.uniform(0, 6))
            for o in src[(i * 7 + j * 3) % 3]: link(o.copy(), e)
    for q in src:
        for o in q: o.hide_render = True
    light("SUN", (-5, 5, 4), (0, 0, 0), 3.6, (1, .78, .48), 1); light("AREA", (2, -2, 2.5), (0, 1, 0), 60, (.55, .70, 1), 1.5)
    cam(D, ((.12, -1.55, .42), (.0, -.35, .02)), ((.0, -3.6, 3.1), (0, 2.4, .0)), 36, (0, .6, 0), 8)


def s03(D):
    square(False, False); world((.18, .36, .66), (.88, .78, .62), .75, .52, .2); town(2, (0, 15, -.6), 100); plinth(); raised(.12)
    for i, (x, y, t, c) in enumerate(((-1.25, -1.0, 2.5, (.50, .43, .32)), (1.35, -.9, -2.6, (.32, .06, .035)), (1.75, .3, -1.9, (.10, .15, .24)))): man({**STAND, "head": (-16, 0, 0), "neck01": (-8, 0, 0)}, c, beard=.02 * (i % 2)).move((x, y, 0), t)
    cam(D, ((1.5, -6.6, .95), (0, 0, 2.05)), ((.55, -5.4, .85), (0, 0, 2.15)), 34, (0, 0, 2.2), 8)


def s04a(D):
    world((.006, .008, .014), (.008, .007, .008), 1); box((9, .2, 6), (0, 2.2, 2), plaster((.10, .09, .09)), 0)
    moving(hater, [{**STAND, "head": (10, 24, 0), "neck01": (6, 4, 0)}, {**STAND, "head": (4, 6, 0), "neck01": (4, 0, 0)}, {**STAND, "head": (1, 0, 0), "neck01": (4, 0, 0)}], [0, D * .6, D]).move()
    light("AREA", (-1.2, -.8, 1.75), (0, 0, 1.55), 26, (1, .55, .26), .3); light("AREA", (1.4, .7, 2.0), (0, 0, 1.55), 42, (.42, .58, 1), .5)
    cam(D, ((.16, -1.45, 1.47), (0, 0, 1.52)), ((.04, -1.05, 1.51), (0, 0, 1.55)), 52, (0, -.13, 1.55), 2.8)


def s04b(D):
    """The whip slides out of his fist."""
    world((.006, .008, .014), (.008, .007, .008), 1); square(True, False); lights()[0].data.energy = 900
    v = H.shape(HATER); p = {**STAND, **fists(v, r=(74, 82, 52)), "upperarm01.R": (0, 0, 40)}; f = hater(p, hair=False).move(); h, _ = grip(f, p); a = np.array([.10, -.62, .78]); a /= np.linalg.norm(a); lash = mat("leather", (.16, .07, .03), .5, bump=.5, scale=120)
    path_tube([tuple(h + np.array([.0, -.012, .0]) + a * q) for q in (-.14, -.05, .05, .13)], .013, lash)
    top = h + np.array([.0, -.012, .0]) - a * .14; T = np.arange(0, D + .2, 1 / 30)
    def fall(t):  # coils drop out one after the other
        s = np.linspace(0, 1, 150); u = np.clip(t / (D * .7), 0, 1); open_ = np.clip(u * 1.5 - s * .5, 0, 1) ** 2; ang = s * TAU * 4.2; r = .075 * (1 - open_)
        return np.stack([top[0] + r * np.cos(ang) * np.minimum(s * 9, 1) + .02 * np.sin(s * 7 + t * 3) * open_ * np.minimum(s * 9, 1), top[1] + r * .35 * np.sin(ang), top[2] - .09 * np.minimum(s * 9, 1) * (1 - open_) + r * np.sin(ang) * np.minimum(s * 9, 1) - open_ * s * min(top[2] - .02, .95)], -1)
    o = grid(tube(fall(0), np.linspace(.0085, .004, 150)), lash, "whip"); soft(o, [(t, tube(fall(t), np.linspace(.0085, .004, 150))) for t in T[::STEP[0]]])
    light("AREA", (-1.1, -1.0, 1.0), tuple(h), 20, (1, .58, .28), .3)
    c = Vector(h); cam(D, (c + Vector((-.25, -.98, .10)), c + Vector((.03, 0, -.10))), (c + Vector((-.15, -.86, .02)), c + Vector((.02, 0, -.14))), 44, c, 4)


def lash_mat(): return mat("leather", (.13, .06, .028), .55, bump=.5, scale=120)


def s05a(D):
    square(); plinth(); raised(); g = {**fists(H.shape(HATER)), "neck01": (2, 0, 0)}
    f = walker(D, None, (.80, -4.4, 0), math.pi + .16, 1.0, 1, 0, lambda p: man(p, (.30, .24, .17), HATER), g); h = f.at("finger3-1.R"); r = np.random.default_rng(1)
    P = [Vector((h[0], h[1] - .10, h[2] + .02)), Vector((h[0], h[1] + .06, h[2] - .01))] + [Vector((h[0] - .03 + .05 * math.sin(q * 5), h[1] + .10 + q * .85, max(.02, h[2] * (1 - q * 1.9)))) for q in np.linspace(.05, 1, 12)]; o = path_tube(P, .0085, lash_mat()); o.parent = f.root  # the lash drags behind him
    light("AREA", (-1.6, -3.4, 3.4), (0, 0, 2.3), 110, (.75, .85, 1), .6)
    cam(D, ((-.35, -7.4, 1.05), (.30, 0, 1.85)), ((-.25, -6.3, 1.15), (.25, 0, 1.95)), 36, (0, -1, 1.6), 7)


STAGE = (1.62, -.18, 0)  # where he stands to whip it


def off_statue(x):
    k = np.hypot(x[:, 0], x[:, 1]); m = (k < .30) & (x[:, 2] > 1.18); x[m, :2] *= (.30 / (k[m] + 1e-9))[:, None]; b = (np.abs(x[:, 0]) < .64) & (np.abs(x[:, 1]) < .6) & (x[:, 2] < 1.18); x[b, 0] = .64; return x


def whipping(D, times, targets=HATER, end=None):
    """His arm goes back and strikes; returns the figure with its lash."""
    v = H.shape(targets); base = {**fists(v), "upperleg01.L": (-20, 0, 6), "lowerleg01.L": (14, 0, 0), "upperleg01.R": (16, 0, -6), "lowerleg01.R": (10, 0, 0), "neck01": (-10, 0, 0), "head": (-12, 0, 0)}
    def arm(goal, twist, lean, **k): return H.reach(v, {**base, "spine02": (lean, twist, 0), **k}, "R", goal, (-1, -.4, -.3))
    back, up, hit, low = arm((-3.4, 6.6, -2.6), -20, -6), arm((-2.4, 8.8, 1.0), -4, -2), arm((-.6, 6.3, 5.6), 16, 8), arm((.6, 3.4, 4.6), 22, 14); K = {"b": back, "u": up, "h": hit, "l": low}
    poses = [K[q] for q, _ in times]; T = [t for _, t in times]; f = moving(lambda p: hater(p, targets), poses, T).move(STAGE, math.radians(-82)); bpy.context.view_layer.update(); G = [grip(f, p) for p in poses]
    whip(D, between(T, [g[0] for g in G]), between(T, [g[1] for g in G]), lash_mat(), blocked=off_statue); return f


def s05b(D):
    square(); plinth(); raised(math.pi / 2); whipping(D, [("b", 0), ("b", .12), ("u", .28), ("h", .42), ("l", .58), ("l", .74), ("b", max(1.0, D + .05))])
    cam(D, ((1.1, -4.7, .85), (.82, 0, 1.75)), ((1.0, -4.3, .85), (.82, 0, 1.78)), 36, (.8, 0, 1.6), 6)


def s06a(D):
    """The statue leans, holds for a moment and comes down."""
    square(); plinth(); f = raised(math.pi / 2); e = empty((.42, 0, ON_PLINTH)); f.root.parent = e; f.root.location = (-.42, 0, -.01); t0 = D * .40; K = []
    for t in np.arange(0, D + .2, 1 / 30): a = 3.5 * min(t / t0, 1) ** 2 if t < t0 else 3.5 + 58 * ((t - t0) / (D - t0)) ** 2.3; K.append((t, (0, math.radians(a), 0)))
    key(e, "rotation_euler", K); v = H.shape(HATER); base = {"upperleg01.L": (-20, 0, 6), "lowerleg01.L": (14, 0, 0), "upperleg01.R": (16, 0, -6), "lowerleg01.R": (10, 0, 0)}
    def pose(l, r, lean, neck, face, bend=0):
        q = {**base, **H.curl(v, "L", (12, 16, 10)), **H.curl(v, "R", (30, 34, 20)), "spine02": (lean, 0, 0), "neck01": (neck, 0, 0), "head": (neck, 0, 0), "upperleg01.L": (-20 - bend, 0, 6), "lowerleg01.L": (14 + 2 * bend, 0, 0), "lowerleg01.R": (10 + bend, 0, 0)}
        return {"face": face, "pose": H.reach(v, H.reach(v, q, "L", l, (1, -.5, 0)), "R", r, (-1, -.5, 0))}
    P = [pose((2.2, 1.6, 2.0), (-2.4, 2.6, 2.4), 4, -8, 0), pose((2.2, 1.8, 2.2), (-2.4, 3.0, 2.4), 0, -14, .2), pose((1.9, 6.6, 4.0), (-2.2, 6.2, 3.4), -8, -18, 1, 8), pose((1.5, 8.6, 3.6), (-1.8, 8.4, 3.2), -16, -20, 1, 18)]
    path_tube([(1.25 + .3 * math.sin(q * 2.2), -.75 - .10 * q + .12 * math.sin(q * 4), .010) for q in np.linspace(0, 3, 40)], .006, lash_mat())  # he has let go of the whip
    mix = lambda q: {k: HATER.get(k, 0) * (1 - q) + SCARED.get(k, 0) * q for k in {**HATER, **SCARED}}
    moving(lambda p: hater(p["pose"], mix(p["face"])), P, [0, t0, t0 + (D - t0) * .45, D]).move(STAGE, math.radians(-82))
    cam(D, ((1.1, -4.4, .80), (.86, 0, 1.75)), ((1.0, -3.7, .75), (.90, 0, 1.72)), 36, (.8, 0, 1.7), 6)


def dust(D, at, n=60, spread=1.2):
    m = mat("mote", (.8, .75, .7), .9)
    bpy.ops.mesh.primitive_ico_sphere_add(radius=.0014 * min(spread, 1) ** .7, location=(0, 0, -5)); p = bpy.context.object; p.data.materials.append(m)
    for _ in range(n): o = link(p.copy()); a = Vector(at) + Vector((RNG.uniform(-spread, spread), RNG.uniform(-spread * .8, spread * .8), RNG.uniform(.02, .9))); key(o, "location", [(0, a), (D + .2, a + Vector((RNG.normal(0, .06), RNG.normal(0, .06), -.10 * D)))])


def s06b(D):
    square(True, True); plinth(); f = hero(); f.move((.75, .05, .23), math.pi / 2, 1.15, (math.radians(90), 0)); f.root.rotation_euler = (math.radians(88), 0, math.radians(82)); f.root.location = (.70, .0, .20)
    m = lash_mat(); X = .55; path_tube([(X + 1.55, -.95, .015), (X + 1.72, -.98, .014), (X + 1.86, -.97, .012)], .013, m); path_tube([(X + 1.86 + .24 * math.sin(q * 3.1) - .55 * q * .3, -.97 + .42 * math.sin(q * 1.9 + .2) * q * .5, .009) for q in np.linspace(0, 3.2, 40)], .006, m); dust(D, (2.0, -.4, 0), 90)
    light("AREA", (3.4, -1.6, 1.4), (2.4, 0, .2), 40, (1, .6, .3), .5)
    cam(D, ((3.2, -2.7, .50), (2.05, 0, .42)), ((3.0, -2.15, .40), (2.2, 0, .30)), 38, (2.4, -.1, .25), 4)


def court(ropes=True, statue_=True, people=True):
    world((.02, .012, .01), (.03, .015, .01), 1); s = stone((.42, .33, .25))
    box((1.0, .9, .4), (0, 0, .30), stone(), .02); box((1.25, 1.15, .1), (0, 0, .05), stone(), .02); ground(20, stone((.30, .24, .18)), .01)
    for x in (-3.2, -1.7, 1.7, 3.2): column((x, 3.6, 0), 5.2, s, .33)
    box((14, .2, 7), (0, 5.4, 3.5), plaster((.26, .13, .07)), 0); f = None
    if statue_:
        f = hero(); bv = f.bvh(); m = mat("rope", (.42, .30, .16), .95, bump=1, scale=200)
        for z, t in ((1.38, .03), (1.27, -.03), (1.15, .02), (1.03, -.02)) if ropes else (): f.band(bv, z, m, 0, .010, (t, .01), (0, 0), .01, thick=.012, far=1.4)
        f.move((0, 0, .5))
    if people:
        for i, (x, c) in enumerate(((-.47, (.09, .055, .04)), (.50, (.12, .09, .06)))): man(STAND, c).move((x, -2.5 - .1 * i, -.42), math.pi + .1 * (i * 2 - 1))
    light("SPOT", (-1.4, -2.6, 6), (0, 0, 1.4), 2600, (1, .78, .5), .3, angle=24); light("AREA", (2.2, 1.2, 2.6), (0, 0, 1.5), 260, (1, .32, .16), 1); light("AREA", (-1.7, -2.0, 1.8), (0, 0, 1.5), 60, (1, .75, .5), .8); light("SPOT", (0, 1.5, 5), (0, 5.3, 1.5), 500, (1, .45, .2), .5, angle=80)
    return f


def s07a(D):
    court(); v = H.shape(LEAN); stern = {**LEAN, "x:eyebrows-left-down": .8, "x:eyebrows-right-down": .8}; point = H.reach(v, {**STAND, **H.curl(v, "R", ((2, 4, 2), (70, 80, 50), (72, 82, 50), (74, 84, 50)), (20, 24, 20)), "head": (-6, 4, 0)}, "R", (-1.3, 6.6, 5.4), (-1, -.6, 0)); rest = {**STAND, "head": (-6, 4, 0)}
    f = moving(lambda p: man(p, (.05, .05, .06), stern), [rest, rest, point, point], [0, D * .25, D * .5, D + .1]).move((-1.02, -.70, 0), 2.1); man({**STAND, "head": (-4, -4, 0)}, (.065, .05, .05), stern, .02).move((1.05, -.62, 0), -2.1)
    cam(D, ((.25, -5.3, 1.45), (0, 0, 1.35)), ((.05, -4.4, 1.45), (0, 0, 1.38)), 37, (0, -.3, 1.4), 6)


def s07b(D):
    court(people=False); cam(D, ((.42, -1.75, 1.72), (0, 0, 1.92)), ((.12, -1.22, 1.86), (0, 0, 2.0)), 46, (0, -.12, 2.03), 4)


LAW = ("ΚΑΙΕΑΜΜΕΚ", "ΠΡΟΝΟΙΑΣ", "ΚΤΕΝΕΙΤΙΣ", "ΤΙΝΑΦΕΥΓΕ", "ΝΔΙΚΑΖΕΝΔ", "ΕΤΟΣΒΑΣΙΛ", "ΕΑΣΑΙΤΙΟΝ", "ΦΟΝΟ")  # from the Athenian copy of Draco's homicide law, IG I3 104


def s08a(D):
    world((.015, .018, .025), (.012, .010, .008), 1); s = "".join(LAW); rows = [s[i:i + 9] for i in range(0, len(s), 9)]
    carved(rows, 1.25, 1.95, .2, 800, 62, 74, mat("lawstone", (.50, .45, .37), .75, bump=.45, scale=45, vary=.18, dirt=((.16, .12, .08), .0, 1.6)), .013).location = (0, 0, -.95)
    l = light("AREA", (-1.05, -.42, .75), (0, 0, .1), 26, (1, .74, .46), .16); key(l, "location", [(0, (-1.05, -.40, .25)), (D, (-.85, -.42, 1.0))]); light("AREA", (1.2, -.7, -.3), (0, 0, 0), 5, (.4, .55, 1), .4)
    cam(D, ((-.16, -1.35, .10), (-.05, 0, .30)), ((.10, -1.12, .38), (.03, 0, .38)), 44, (0, -.1, .15), 5)


def s08b(D):
    """The things Greek law could judge: stone, timber, iron."""
    world((.012, .010, .010), (.02, .012, .008), 1); ground(14, stone((.30, .24, .18)), .01); box((14, .2, 7), (0, 4.4, 3.5), plaster((.22, .11, .06)), 0); b = stone((.40, .34, .27)); from mathutils import noise
    for x in (-.44, 0, .44): box((.32, .40, .5), (x, 0, .25), b, .015); box((.37, .45, .05), (x, 0, .515), b, .01)
    u = np.linspace(0, TAU, 60); w = np.linspace(0, math.pi, 32); P = np.array([[Vector((math.sin(p) * math.cos(a), math.sin(p) * math.sin(a), math.cos(p) * .8)) * (.155 * (1 + .30 * noise.fractal(Vector((math.sin(p) * math.cos(a), math.sin(p) * math.sin(a), math.cos(p))) * 1.4, 1, 2, 5))) for a in u] for p in w]); grid(P[::-1], mat("rock", (.34, .31, .28), .95, bump=1, scale=26, vary=.3)).location = (-.44, 0, .650)
    t = box((.13, .42, .11), (0, 0, .60), mat("beam", (.17, .09, .045), .8, bump=1, scale=26, stretch=(6, .5, 6)), .008); t.rotation_euler = (0, 0, .5)
    iron = mat("iron", (.11, .10, .10), .55, .9, bump=.6, scale=40, vary=.3, dirt=((.16, .055, .02), -.03, 1.4)); V = [(x, y * q, z) for x, q, z in ((-.05, 1, -.030), (.02, 1, -.022), (.15, .25, -.075)) for y in (-.018, .018)] + [(x, y * q, z) for x, q, z in ((-.05, 1, .030), (.02, 1, .022), (.15, .25, .075)) for y in (-.018, .018)]
    a = mesh("axe", V, [(0, 1, 3, 2), (2, 3, 5, 4), (6, 8, 9, 7), (8, 10, 11, 9), (0, 2, 8, 6), (2, 4, 10, 8), (1, 7, 9, 3), (3, 9, 11, 5), (0, 6, 7, 1), (4, 5, 11, 10)], iron, False); q = a.modifiers.new("b", "BEVEL"); q.width = .004; e = empty((.50, -.05, .685)); e.rotation_euler = (0, math.radians(84), .25); a.parent = e; path_tube([(-.015, 0, .07), (-.015, 0, -.10), (-.01, 0, -.27)], .015, mat("haft", (.20, .11, .05), .7, bump=.6, scale=40)).parent = e
    l = light("SPOT", (0, -1.3, 2.9), (-.44, 0, .6), 520, (1, .78, .5), .06, angle=19); aim_at(l, D, (-.44, 0, .6), (.44, 0, .6)); light("AREA", (1.8, 1.4, 1.8), (0, 0, .6), 40, (1, .34, .16), .8); light("SPOT", (0, 1.5, 4), (0, 4.3, 1.5), 300, (1, .45, .2), .5, angle=80); light("AREA", (-1.5, -1.8, 1.4), (0, 0, .6), 32, (1, .75, .5), .6)
    cam(D, ((-.25, -2.35, 1.12), (-.06, 0, .62)), ((.25, -2.15, 1.08), (.06, 0, .62)), 38, (0, -.05, .62), 5)


def aim_at(l, D, a, b, n=10):
    a, b = Vector(a), Vector(b); key(l, "rotation_euler", [(D * i / n, (a.lerp(b, i / n) - l.location).to_track_quat("-Z", "Y").to_euler()) for i in range(n + 1)])


def s08c(D):
    """Ropes tighten and the statue starts to move."""
    f = court(people=False); m = bpy.data.materials["rope"]; h = f.w("finger3-1.L"); c = Vector((0, 0, 1.72)); e = empty((0, 0, .5)); f.root.parent = e; f.root.location = (0, 0, 0)
    key(e, "rotation_euler", [(0, (0, 0, 0)), (D * .35, (0, 0, 0)), (D * .55, (0, math.radians(5), 0)), (D * .7, (0, math.radians(4), 0)), (D + .1, (0, math.radians(11), 0))])
    for z, y in ((1.88, -.14), (1.62, -.15)):
        def line(t, z=z, y=y):
            k = np.interp(t, (0, D * .35, D * .55, D * .7, D + .1), (0, 0, 5, 4, 11)); a = math.radians(k); p = np.array([.17 * math.cos(a) + (z - .5) * math.sin(a), y, .5 + (z - .5) * math.cos(a) - .17 * math.sin(a)]); q = np.array([3.0, y - 1.5, z - .75]); s = np.linspace(0, 1, 30)[:, None]; sag = .22 * max(0, 1 - t / (D * .3)); return p + (q - p) * s - np.array([0, 0, 1]) * 4 * sag * s * (1 - s)
        rope(D, line, .012, m)
    cam(D, ((.60, -2.35, 1.35), (.22, 0, 1.52)), ((.80, -2.15, 1.32), (.34, 0, 1.55)), 42, (.1, -.1, 1.6), 4)


def dusk():
    world((.10, .16, .32), (1.0, .42, .16), .95, .52, .2)


def bound(at_world=(0, 0, 0)):
    f = hero(); bv = f.bvh(); m = mat("rope", (.42, .30, .16), .95, bump=1, scale=200)
    for z, t in ((1.38, .03), (1.15, .02), (.50, 0), (.42, .01)): f.band(bv, z, m, 0, .010, (t, .01), (0, 0), .01, thick=.012, far=1.4)
    return f


def rower(D, e, x, side, phase=0, color=(.40, .33, .24)):
    v = H.shape(LEAN); base = {**SEAT, **fists(v), "upperleg01.L": (-70, 0, 9), "upperleg01.R": (-70, 0, -9), "lowerleg01.L": (62, 0, 0), "lowerleg01.R": (62, 0, 0)}
    def p(lean, z, y): return H.reach(v, H.reach(v, {**base, "spine02": (lean, 0, 0), "spine04": (lean, 0, 0)}, "L", (.9, y, z), (1, -.6, 0)), "R", (-.9, y, z), (-1, -.6, 0))
    A, B_ = p(14, 5.6, 2.6), p(-8, 2.9, 2.9); n = int(D / .7) + 2; f = moving(lambda q: man(q, color, hair=True), [(A, B_)[(i + phase) % 2] for i in range(n)], [i * .7 for i in range(n)]); z = f.at("root")[2]; f.move((x, 0, .42 - z + .06), -math.pi / 2); f.root.parent = e
    wd = mat("oar", (.30, .19, .10), .7, bump=.5, scale=30)
    for sg in (-1, 1):  # both oars turn on the rail
        q = empty((x - .42, sg * .70, .66)); q.parent = e; o = path_tube([(0, -.75 * sg, .16), (0, 0, 0), (0, 1.7 * sg, -.62)], .018, wd); o.parent = q; b = box((.13, .42, .015), (0, 1.82 * sg, -.665), wd, .004); b.rotation_euler = (-.35 * sg, 0, 0); b.parent = q
        key(q, "rotation_euler", [(i * .7, (0, 0, (.32 if (i + phase) % 2 else -.30) * sg)) for i in range(n)])
    return f


def s09a(D):
    dusk(); sea_top(D, amp=.08); e = ship((0, 0, .06), .30, 1, D); f = bound(); f.move((-1.05, 0, .60), 0, 1.0); f.root.rotation_euler = (math.radians(-88), 0, math.radians(90)); f.root.location = (1.05, 0, .62); f.root.parent = e; rower(D, e, -1.55, 1)
    man({**STAND, "head": (16, 0, 0), "neck01": (10, 0, 0)}, (.32, .06, .035), beard=.02).move((1.75, .0, .10), -math.pi / 2).root.parent = e
    light("SUN", (6, 13, 2.4), (0, 0, 0), 5, (1, .46, .20), 1.2); light("AREA", (-3, -4, 3.4), (0, 0, .6), 230, (.75, .82, 1), 2)
    cam(D, ((-2.0, -6.3, 3.0), (-.1, 0, .50)), ((-1.0, -5.6, 2.7), (.0, 0, .55)), 34, (0, 0, .7), 6)


def rising(D, n, lo, hi, speed=.5):
    m = mat("bubble", (.7, 1, 1), .05, 0); m.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = .9
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.01, location=(0, 0, -9)); b = bpy.context.object; b.data.materials.append(m); [setattr(p, "use_smooth", True) for p in b.data.polygons]
    for _ in range(n):
        o = link(b.copy()); o.scale = (RNG.uniform(.3, 1.5),) * 3; a = Vector([RNG.uniform(p, q) for p, q in zip(lo, hi)]); v = speed * RNG.uniform(.7, 1.3); ph = RNG.uniform(0, 6); key(o, "location", [(t, a + Vector((.025 * math.sin(t * 5 + ph), .02 * math.cos(t * 4 + ph), v * t))) for t in np.arange(0, D + .3, .15)])


def deep(depth=.055):
    C.sea(depth); s = mat("shine", (.45, 1, .95), 1, emit=2.2); return s


def s09b(D):
    """He sinks out of the light."""
    deep(.06); f = bound(); e = empty((0, 0, 0)); f.move((0, 0, -.9), 0, 1); f.root.parent = e
    K = [(t, (.10 * math.sin(t), .12 * t, 3.15 - 1.02 * t)) for t in np.arange(0, D + .3, .2)]; key(e, "location", K); key(e, "rotation_euler", [(t, (math.radians(-16 - 5 * t), math.radians(10 + 4 * t), .25 + .22 * t)) for t in np.arange(0, D + .3, .2)])
    ground(24, mat("seabed", (.20, .21, .16), .95, bump=.7, scale=40), .16, .5, 200, (0, 6, -1.6), .006); rising(D, 90, (-.7, -.6, .2), (.7, .5, 4.6), .75)
    for x in (-.8, .2, 1.0): light("SPOT", (x, .6, 8.5), (x * .5, .2, .6), 2600, (.7, 1, .93), .1, angle=17)
    light("AREA", (-1.8, -2.6, 2.4), (0, 0, 2), 130, (.8, 1, .9), 1.4)
    cam(D, ((.25, -3.0, 1.2), (0, 0, 2.75)), ((.1, -2.7, .35), (0, .1, 1.25)), 36, (0, 0, 1.8), 6)


def field(D, wither=True, n=30000):
    """A wheat field that turns from gold to grey; the plants bend over as they die."""
    m = mat("straw", (.42, .27, .085), .85, vary=.3); r = np.random.default_rng(4); K = 9; xy = np.c_[r.uniform(-9, 9, n), .55 + 26 * r.random(n) ** 1.8]; lean = r.normal(0, .14, (n, 2)) + (.10, 0); h = r.uniform(.75, 1.05, n); P = np.zeros((n, K, 3))
    for k in range(K): s = k / (K - 1); P[:, k, :2], P[:, k, 2] = xy + lean * s ** 2.2 * 1.6, h * s * (1 - .16 * s ** 3)
    cv = bpy.data.hair_curves.new("wheat"); cv.add_curves([K] * n); cv.points.foreach_set("position", P.astype("f4").ravel()); cv.points.foreach_set("radius", np.tile(np.r_[.0013, .0012, .0012, .0012, .0012, .0045, .0062, .0045, .001], n).astype("f4")); cv.materials.append(m); link(bpy.data.objects.new("wheat", cv))
    if wither:
        rs = [q for q in m.node_tree.nodes if q.type == "VALTORGB"][0]
        for e, c in zip(rs.color_ramp.elements, ((.19, .165, .13, 1), (.36, .32, .26, 1))):
            e.keyframe_insert("color", frame=frame(D * .12)); e.color = c; e.keyframe_insert("color", frame=frame(D * .85))
    return m


def s10(D):
    world((.36, .42, .50), (1.0, .72, .42), .9, .5, .25); ground(70, mat("soil", (.20, .13, .08), .98, bump=.8, scale=25, vary=.2), .05, .5, 300, (0, 25, 0)); field(D)
    l = light("SUN", (5, 9, 4), (0, 0, 0), 5, (1, .72, .40), 1); key(l.data, "energy", [(0, 5), (D * .8, 3.0), (D, 2.8)]); key(l.data, "color", [(0, (1, .72, .40)), (D * .8, (.75, .82, 1))])
    b = bpy.context.scene.world.node_tree.nodes["Background"].inputs[1]; b.default_value = .9; b.keyframe_insert("default_value", frame=frame(0)); b.default_value = .62; b.keyframe_insert("default_value", frame=frame(D * .85))
    cam(D, ((-.25, -1.3, 1.45), (0, 6, .62)), ((.1, -.75, 1.35), (.1, 6, .62)), 36, (0, 1.6, .85), 4)


def delphi(seed=5, low=False):
    """Cliffs behind a temple on a terrace."""
    from mathutils import noise
    world(*(((.16, .20, .36), (1.0, .50, .24)) if low else ((.24, .38, .60), (.92, .76, .56))), .85, .53, .2); g, k = np.linspace(-45, 45, 260), np.linspace(-14, 60, 240)
    def h(x, y):
        s = np.clip((y - 23 + 3 * noise.noise(Vector((x * .07, 1, seed)))) / 9, 0, 1); q = abs(noise.fractal(Vector((x * .11, y * .05, seed)), 1, 2, 6)); gap = math.exp(-((x + 3.5) / 2.2) ** 2)
        return .12 * noise.noise(Vector((x * .5, y * .5, 1))) + (s * s * (3 - 2 * s)) * (17 + 13 * q + 5 * noise.noise(Vector((x * .06, 3, 1)))) * (1 - .55 * gap) + max(y, 0) * .05
    grid(np.array([[(x, y, h(x, y)) for x in g] for y in k]), mat("cliff", (.36, .27, .20), .95, bump=1, scale=2.2, vary=.35, stretch=(1, 1, .35)), "ground"); temple((1.0, 12.5, h(1, 12) - .1), 3.6, 6, 6, marble((.66, .58, .46))); t = mat("cypress", (.02, .038, .016), .95, bump=1, scale=30)
    for i, (x, y, z) in enumerate(((-3.6, 9, 3.6), (-4.6, 11, 4.4), (5.4, 10, 4.2), (6.4, 12.5, 3.4), (-7, 14, 4.6), (8.4, 15, 4.6), (-2.7, 16, 4), (-6, 8, 3.1))): cypress((x, y, h(x, y) - .1), z, t, i)
    light("SUN", (-8, 1.5, 2.6) if low else (-6, -5, 6), (0, 0, 0), 4.6, (1, .56, .30) if low else (1, .84, .62), .8); return h


def s11a(D):
    delphi(); cam(D, ((-1.9, -6.0, 1.3), (.7, 12, 5.4)), ((-.7, -4.0, 1.7), (.8, 12, 5.5)), 32, (1, 12, 4), 9)


def shrine(D, pose, face={}, envoys=True, build=True, dome=False):
    """The inner room at Delphi: the priestess on her tripod above a glowing crack."""
    world((.012, .010, .014), (.02, .010, .008), 1); ground(14, stone((.20, .16, .13)), .015, 1.5, 200); box((14, .2, 8), (0, 3.6, 3), plaster((.17, .075, .05)), 0); s = stone((.30, .23, .18))
    for x in (-2.5, -1.45, 1.45, 2.5): column((x, 2.3, 0), 4.6, s, .26)
    b = bronze(.02); z = .92
    for a in (math.radians(q) for q in (-90 + 60, 90, -90 - 60)): path_tube([(.46 * math.cos(a), .46 * math.sin(a), 0), (.40 * math.cos(a), .40 * math.sin(a), z * .5), (.36 * math.cos(a), .36 * math.sin(a), z)], .022, b)
    path_tube([(.37 * math.cos(a), .37 * math.sin(a), z) for a in np.linspace(0, TAU, 30, endpoint=False)], .026, b, True); lathe([(.05, z - .24), (.22, z - .20), (.33, z - .08), (.35, z)], b); lathe([(.35, z - .01), (.001, z + .005)], b)
    g = mat("glow", (1, .30, .06), 1, emit=9); P = [(q, -.62 + .10 * math.sin(q * 9) + .04 * math.sin(q * 23), .022) for q in np.linspace(-.95, .95, 40)]; V = [(x, y + sg * .035 * (1 - (x / .97) ** 2), zz) for sg in (-1, 1) for x, y, zz in P]; mesh("crack", V, [(i, i + 1, i + 41, i + 40) for i in range(39)], g, False)
    l = light("AREA", (0, -.62, .08), (0, -.55, 2), 26, (1, .36, .12), .8); r = np.random.default_rng(7); T = np.arange(0, D + .3, .13); key(l.data, "energy", [(t, 26 * r.uniform(.8, 1.15)) for t in T])
    light("AREA", (-1.6, -1.5, 2.9), (0, 0, 1.6), 46, (1, .72, .46), .5); light("AREA", (1.7, 1.0, 2.6), (0, 0, 1.6), 52, (.40, .52, 1), .6); light("SPOT", (0, .9, 4), (0, 3.4, 1.4), 320, (1, .42, .2), .4, angle=70)
    poses = pose if isinstance(pose, list) else [pose]; faces = face if isinstance(face, list) else [face] * len(poses); both = list(zip(poses, faces)); mk = lambda q: priestess({**SEAT, **q[0]}, q[1], dome)
    f = moving(mk, both, [D * i / (len(both) - 1) for i in range(len(both))]) if len(both) > 1 else mk(both[0]); f.move((0, 0, z - f.at("root")[2] + .10)); return f


HANDS = {"upperarm01.L": (-18, 0, -38), "upperarm01.R": (-18, 0, 38), "lowerarm01.L": (-40, 0, 0), "lowerarm01.R": (-40, 0, 0)}


def envoys():
    for x, y, t, c in ((-.62, -2.55, .12, (.50, .43, .32)), (.66, -2.75, -.14, (.10, .15, .24))): man({**STAND, "neck01": (10, 0, 0), "head": (6, 0, 0)}, c).move((x, y, -.25), math.pi + t)


def s11b(D):
    shrine(D, {**HANDS, "neck01": (12, 0, 0), "head": (10, 0, 0)}); envoys(); cam(D, ((.20, -4.9, 1.30), (0, 0, 1.45)), ((.05, -4.3, 1.35), (0, 0, 1.5)), 37, (0, -.1, 1.5), 5)


def face_of(f): return f.w("head") * .45 + f.w("head", 1) * .55


def s11c(D):
    f = shrine(D, [{**HANDS, "neck01": (12, 6, 0), "head": (12, 6, 0)}, {**HANDS, "neck01": (4, 0, 0), "head": (2, 0, 0)}], [{"x:eye-left-closure": .9, "x:eye-right-closure": .9}, {"x:mouth-open": .22}]); c = face_of(f) + Vector((0, 0, -.045))
    cam(D, (c + Vector((.12, -1.15, -.12)), c + Vector((0, 0, -.05))), (c + Vector((.04, -.92, -.08)), c + Vector((0, 0, -.03))), 50, c + Vector((0, -.12, 0)), 4)


def s12a(D):
    """The exiles come back by sea at dawn."""
    world((.20, .28, .46), (1.0, .60, .34), .9, .52, .2); sea_top(D, amp=.06, seed=3); town(5, (3, 33, .0), 110, wide=30); e = ship((-.2, 1.2, .06), .55, 1, D); rower(D, e, -1.5, 1)
    for i, (x, c) in enumerate(((.25, (.50, .43, .32)), (1.05, (.32, .06, .035)), (1.8, (.10, .15, .24)))): man({**STAND, "head": (-4, 0, 0)}, c, beard=.02 * (i % 2)).move((x, .12 * (-1) ** i, .10), math.pi / 2).root.parent = e
    light("SUN", (-7, 2, 3), (0, 0, 0), 4.6, (1, .66, .38), 1); light("AREA", (-3, -4, 3), (0, 0, 1), 130, (.9, .85, 1), 2)
    cam(D, ((-1.6, -5.4, 1.5), (.6, 4, 1.75)), ((-1.1, -4.7, 1.5), (.7, 4, 1.8)), 34, (0, 1, 1), 7)


def s12b(D):
    world((.20, .28, .46), (1.0, .60, .34), .85, .52, .2); ground(70, mat("road", (.36, .25, .15), .95, bump=.7, scale=20, vary=.2), .08, .3, 260, (0, 25, 0)); town(5, (0, 13, -.6), 110)
    for i, (x, y, c) in enumerate(((-.55, -.4, (.50, .43, .32)), (.50, .5, (.32, .06, .035)), (-.15, 2.0, (.10, .15, .24)), (.95, 2.6, (.40, .33, .24)))): walker(D, None, (x, y, 0), math.pi + .05 * (-1) ** i, 1.0, 1, i, lambda p, c=c: man(p, c))
    for i, (x, y) in enumerate(((-1.9, 4.6), (1.75, 5.2))):  # someone runs out to meet them
        walker(D, None, (x, y, 0), .12 * (1 - 2 * i), 1.3, 1, i, lambda p, c=((.62, .54, .42), (.20, .10, .06))[i]: man(p, c))
    light("SUN", (-7, -1.5, 3), (0, 0, 0), 4.6, (1, .68, .42), 1); light("AREA", (2, -4, 3), (0, 0, 1), 90, (.8, .85, 1), 2)
    cam(D, ((.6, -4.6, 1.15), (0, 4, 1.7)), ((.35, -3.5, 1.2), (0, 5, 1.75)), 35, (0, 1, 1.2), 6)


def s13(D):
    C.statue_empty_base(False); cam(D, ((.75, -3.9, 1.55), (.03, 0, .82)), ((.30, -2.9, 1.75), (.0, 0, .92)), 40, (0, -.4, 1.1), 6)


def s14a(D):
    h = delphi(low=True)
    for i, (x, y, c) in enumerate(((-.15, -.9, (.50, .43, .32)), (.75, -.2, (.10, .15, .24)))): walker(D, None, (x, y, h(x, y)), math.pi, .95, 1, i, lambda p, c=c: man(p, c))
    cam(D, ((-.2, -5.2, 1.1), (.6, 12, 4.4)), ((.0, -4.2, 1.2), (.7, 12, 4.5)), 32, (.5, 1, 1.5), 7)


PLEA = {**LEAN, "x:eyebrows-left-inner-up": 1, "x:eyebrows-right-inner-up": 1, "x:mouth-open": .25, U + "old-averagemuscle-averageweight": .5, U + "young-averagemuscle-averageweight": .5}


def s14b(D):
    world((.012, .010, .014), (.02, .010, .008), 1); box((14, .2, 8), (0, 3.6, 3), plaster((.17, .075, .05)), 0); s = stone((.30, .23, .18))
    for x in (-1.3, 1.2): column((x, 2.0, 0), 4.6, s, .26)
    moving(lambda q: man(q[0], (.50, .43, .32), {**PLEA, "x:mouth-open": q[1]}, .02, hair_mat(.35, .3)), [({**STAND, "head": (-2, -10, 0), "neck01": (6, 0, 0)}, .05), ({**STAND, "head": (-8, -2, 3), "neck01": (2, 0, 0)}, .3), ({**STAND, "head": (-6, 2, 0), "neck01": (2, 0, 0)}, .1)], [0, D * .5, D]).move()
    light("AREA", (.7, -1.3, .75), (0, 0, 1.5), 22, (1, .40, .16), .5); light("AREA", (-1.4, -1.0, 2.2), (0, 0, 1.55), 24, (1, .74, .5), .4); light("AREA", (1.4, .8, 2.0), (0, 0, 1.55), 40, (.42, .56, 1), .5); light("SPOT", (0, .9, 4), (0, 3.4, 1.4), 260, (1, .42, .2), .4, angle=70)
    cam(D, ((-.22, -1.45, 1.43), (0, 0, 1.51)), ((-.08, -1.18, 1.46), (0, 0, 1.54)), 50, (0, -.13, 1.55), 2.8)


def s14c(D):
    """Seen from behind the priestess: two small men waiting for an answer."""
    shrine(D, {**HANDS, "neck01": (8, 0, 0)}, dome=True); box((14, .2, 8), (0, -7.5, 3), plaster((.13, .07, .05)), 0); s = stone((.28, .21, .17))
    for x in (-2.2, -1.2, 1.2, 2.2): column((x, -5.2, 0), 4.6, s, .24)
    for x, t, k, c in ((-.66, .16, 6, (.50, .43, .32)), (.66, -.16, 2, (.10, .15, .24))): man({**STAND, "head": (-14, 0, 0), "neck01": (-6, 0, 0)}, c, PLEA, .02, hair_mat(.35, .3) if k == 6 else None).move((x, -2.3, 0), t + math.pi)
    light("SPOT", (0, -1.4, 4.4), (0, -2.3, 1), 420, (1, .74, .48), .3, angle=40); light("SPOT", (0, -3.6, 4), (0, -7.4, 1.5), 300, (1, .42, .2), .4, angle=80)
    cam(D, ((.10, 2.15, 2.75), (0, -2.3, 1.22)), ((.0, 1.85, 2.70), (0, -2.3, 1.20)), 36, (0, -2.0, 1.4), 5)
    for o in bpy.data.objects:
        if o.name.startswith("column") and o.location.y > 0: o.hide_render = True


def s15a(D):
    f = shrine(D, [{**HANDS, "neck01": (12, 0, 0), "head": (16, 0, 0)}, {**HANDS, "neck01": (10, 0, 0), "head": (10, 0, 0)}, {**HANDS, "neck01": (0, 0, 0), "head": (-2, 0, 0)}], [{"x:eye-left-closure": 1, "x:eye-right-closure": 1}, {"x:eye-left-closure": .9, "x:eye-right-closure": .9}, {"x:eye-left-opened-up": .5, "x:eye-right-opened-up": .5}]); c = face_of(f) + Vector((0, 0, -.03))
    cam(D, (c + Vector((-.05, -.95, -.10)), c + Vector((0, 0, -.045))), (c + Vector((-.01, -.68, -.05)), c + Vector((0, 0, -.02))), 50, c + Vector((0, -.12, 0)), 4)


def s15b(D):
    C.statue_seabed(False); L = [l for l in lights() if l.data.type == "SPOT"]
    for l in L: key(l.data, "energy", [(0, 60), (D * .55, 900), (D, 1100)])
    cam(D, ((.30, -2.95, .45), (.06, 0, .82)), ((.10, -2.0, .85), (.04, 0, 1.08)), 40, (0, 0, 1.1), 6)


def s16(D):
    """A speck of a boat on a great deal of water."""
    world((.05, .09, .13), (.30, .36, .40), .8, .5, .3); sea_top(D, mat("water", (.010, .060, .080), .12, bump=.25, scale=6), (70, 70), (0, 10, 0), .10, 420, 6, .2, 1.0); e = ship((0, 4, .05), .7, 1, D); rower(D, e, -1.4, 1)
    man({**STAND, "neck01": (24, 0, 0), "head": (24, 0, 0), "spine03": (16, 0, 0)}, (.32, .06, .035)).move((1.1, -.12, .10), 0).root.parent = e
    light("SUN", (-6, 5, 5), (0, 0, 0), 4.5, (1, .92, .82), 3); cam(D, ((1.0, -3.0, 10.5), (0, 4.6, 0)), ((-.4, -4.4, 15.5), (0, 5.2, 0)), 34, (0, 4, 0), 11)


def s17a(D):
    """Two fishermen lean back on a heavy net."""
    world((.26, .34, .50), (1.0, .60, .32), .9, .52, .22); sea_top(D, amp=.07, seed=8); e = ship((0, .6, .06), .08, 1, D); v = H.shape(LEAN); cord = mat("cord", (.40, .30, .17), .9, bump=.6, scale=200)
    def pull(lean, z, y): return H.reach(v, H.reach(v, {**fists(v), "spine02": (lean, 0, 0), "spine04": (lean, 0, 0), "upperleg01.L": (-24, 0, 6), "lowerleg01.L": (30, 0, 0), "upperleg01.R": (-6, 0, -6), "lowerleg01.R": (22, 0, 0), "neck01": (6, 0, 0)}, "L", (.5, y, z), (1, -.6, 0)), "R", (-.5, y - .6, z + .6), (-1, -.6, 0))
    A, B_ = pull(20, 5.2, 3.6), pull(-10, 3.2, 3.9); T = [0, D * .36, D * .5, D * .86, D + .15]; root = bpy.context.view_layer
    for x, c, b in ((-.72, (.40, .33, .24), 0), (.70, (.32, .06, .035), .022)):
        f = moving(lambda p: man(p, c, beard=b), [A, B_, A, B_, B_], T).move((x, .14, .10), 0); root.update(); G = [grip(f, p)[0] for p in (A, B_, A, B_, B_)]; f.root.parent = e; h = between(T, G)
        for k in (-.10, .08):
            def line(t, x=x, k=k, h=h): p = h(t) + np.array([k * .4, -.02, 0]); q, z = np.array([x + k, -.74, .66]), np.array([x * .7 + k * 2.0, -2.0, -.8]); s = np.linspace(0, 1, 12)[:, None]; return np.r_[p + (q - p) * s, q + (z - q) * s[1:]]
            rope(D, line, .011, cord).parent = e
    P = np.array([[(q * 1.05, -.90 - 1.15 * s - .12 * math.sin(q * 3) * s, .62 - 1.55 * s ** 1.15 + .05 * math.sin(q * 6 + s * 4)) for q in np.linspace(-1, 1, 34)] for s in np.linspace(0, 1, 16)]); n = grid(P, cord, "net"); n.parent = e; w = n.modifiers.new("w", "WIREFRAME"); w.thickness, w.use_even_offset = .010, False
    light("SUN", (6, 9, 3), (0, 0, 0), 4.6, (1, .58, .30), 1); light("AREA", (-2.6, -4, 2.8), (0, .4, 1), 170, (.95, .88, .85), 1.6)
    cam(D, ((-1.5, -4.6, 1.15), (0, .4, 1.0)), ((-1.0, -4.0, 1.15), (0, .4, 1.02)), 36, (0, 0, 1.1), 6)


def s17b(D):
    C.statue_net(False); o = bpy.context.scene.objects; f = next(q for q in o if q.name.startswith("root")); z = f.location.z; n = o["net"]; bpy.data.objects.remove(o["sea"]); rise_ = [(t, 1 - (1 - min(t / (D * .75), 1)) ** 2) for t in np.arange(0, D + .3, .1)]
    key(f, "location", [(t, (f.location.x, f.location.y, z - .10 - .52 * (1 - s))) for t, s in rise_]); key(n, "location", [(t, (0, 0, -.05 - .35 * (1 - s))) for t, s in rise_]); sea_top(D, at=(0, 24, .15), amp=.035, seed=4, m=mat("water", (.012, .05, .065), .06, bump=.25, scale=14))
    for q in [q for q in o if q.name.startswith("Sphere")]: a = q.location.copy(); v = RNG.uniform(.9, 1.7); key(q, "location", [(t, (a.x, a.y, a.z - .3 + v * t - 4.9 * t * t if a.z - .3 + v * t - 4.9 * t * t > -.2 else -.3)) for t in np.arange(0, D + .3, .0333)])
    cam(D, ((.30, -3.7, .85), (0, 0, .82)), ((.05, -3.0, .95), (0, 0, .94)), 40, (0, 0, .8), 5)


def golden():
    world((.20, .30, .52), (1.0, .62, .30), .85, .52, .22)


def s18a(D):
    """Hauled upright on his old base."""
    square(False, False); golden(); town(2, (0, 15, -.6), 100); plinth(); [bpy.data.objects.remove(l) for l in lights()]; light("SUN", (-6, -2.5, 3), (0, 0, 0), 5, (1, .66, .36), 1); light("AREA", (3, -4, 3), (0, 0, 1.5), 90, (.7, .8, 1), 2)
    f = raised(-.12); e = empty((-.36, 0, ON_PLINTH)); f.root.parent = e; f.root.location = (.36, 0, -.01); ang = lambda t: 40 * (1 - min(t / (D * .86), 1)) ** 1.6; key(e, "rotation_euler", [(t, (0, math.radians(-ang(t)), 0)) for t in np.arange(0, D + .3, .0667)]); m = mat("rope", (.42, .30, .16), .95, bump=1, scale=200)  # ropes from his shoulders to the crew
    v = H.shape(LEAN); pull = lambda k: H.reach(v, H.reach(v, {**fists(v), "spine02": (k, 0, 0), "upperleg01.L": (-22, 0, 6), "lowerleg01.L": (26, 0, 0), "upperleg01.R": (10, 0, -6), "lowerleg01.R": (22, 0, 0), "neck01": (-6, 0, 0)}, "L", (.3, 5.0, 4.4), (1, -.6, 0)), "R", (-.4, 4.4, 3.4), (-1, -.6, 0)); a, b = pull(4), pull(-14)
    for x, y, c, br in ((2.0, -.75, (.50, .43, .32), 0), (2.5, .15, (.10, .15, .24), .02)):
        T = [0, D * .4, D * .55, D * .9, D + .2]; q = moving(lambda p: man(p, c, beard=br), [a, b, a, b, b], T).move((x, y, 0), -math.pi / 2 - .1); bpy.context.view_layer.update(); h = between(T, [grip(q, p)[0] for p in (a, b, a, b, b)])
        def line(t, h=h, y=y):
            w = math.radians(ang(t)); lx, lz = .36 + .10, 1.62; p = np.array([-.36 + lx * math.cos(w) - lz * math.sin(w), .10 * np.sign(y), ON_PLINTH + lz * math.cos(w) + lx * math.sin(w)]); k = h(t); s = np.linspace(0, 1, 24)[:, None]; o = p + (k - p) * s; o[:, 2] -= .10 * (s * (1 - s)).ravel() * 4; return np.r_[o, [k + (.25, 0, -.25), k + (.3, -.05, -.9)]]
        rope(D, line, .012, m)
    cam(D, ((1.05, -6.6, 1.05), (.85, 0, 1.75)), ((.90, -6.0, 1.0), (.75, 0, 1.85)), 35, (0, 0, 2), 7)


def s18b(D):
    square(True); plinth(); raised(); s = stone((.40, .34, .27)); box((.80, .62, .72), (0, -1.75, .36), s, .02); box((.92, .74, .10), (0, -1.75, .77), s, .015); fire((0, -1.75, .84), .62, D, 150, 14)
    for i in range(9): path_tube([(-.22 + .055 * i, -1.95, .84), (-.10 + .03 * i, -1.72, .90 + .02 * (i % 3)), (.02 + .02 * i, -1.55, .85)], .016, mat("logs", (.035, .02, .012), .95))
    v = H.shape(LEAN); up = H.reach(v, H.reach(v, {**STAND, "neck01": (-10, 0, 0), "head": (-10, 0, 0)}, "L", (3.2, 8.4, 3.6), (1, -.6, 0)), "R", (-3.2, 8.4, 3.6), (-1, -.6, 0))
    for x, y, p, c in ((-.78, -2.9, up, (.50, .43, .32)), (.80, -2.8, up, (.32, .06, .035))): man(p, c).move((x, y, 0), math.pi + (.25 if x < 0 else -.25))
    cam(D, ((.30, -6.5, 1.15), (0, 0, 1.72)), ((.05, -5.4, 1.25), (0, 0, 1.85)), 36, (0, -1.2, 1.8), 7)


PAUSANIAS = "ΩϹΔΕΑΠΗΛΘΕΝΕΞΑΝΘΡΩΠΩΝΑΝΗΡΤΩΝΤΙϹΑΠΗΧΘΗΜΕΝΩΝΖΩΝΤΙΑΥΤΩΠΑΡΕΓΙΝΕΤΟΑΝΑΠΑϹΑΝΝΥΚΤΑΕΠΙΤΟΥΘΕΑΓΕΝΟΥϹΤΗΝΕΙΚΟΝΑΚΑΙΕΜΑϹΤΙΓΟΥΤΟΝΧΑΛΚΟΝ"  # 6.11.6: every night a man came to the statue and whipped the bronze


def s19a(D):
    world((.012, .015, .025), (.02, .014, .01), 1); box((3, 1.8, .08), (0, 0, -.04), mat("table", (.10, .05, .025), .6, bump=.6, scale=22, stretch=(1, 9, 1)), .01); rows = [PAUSANIAS[i:i + 15] for i in range(0, len(PAUSANIAS), 15)]; W, HH = 1000, 1240; im = letters(rows, W, HH, 58, None, 1.6)
    r = np.random.default_rng(3); fib = r.normal(0, 1, (HH, 1)) * .035 + r.normal(0, 1, (1, W)) * .03 + r.normal(0, .02, (HH, W)); ink = np.asarray(im.filter(ImageFilter.GaussianBlur(.8)), "f4")[..., None] / 255; px = np.array([.80, .63, .38]) * (1 + fib[..., None]); px = px * (1 - ink * .88) + np.array([.05, .03, .02]) * ink * .88; p = pathlib.Path(bpy.app.tempdir or "/tmp") / "papyrus.png"; Image.fromarray((px.clip(0, 1) * 255).astype("u1")).save(p)
    u, v = np.meshgrid(np.linspace(0, 1, 90), np.linspace(0, 1, 60)); w, h = .40, .50; X = (u - .5) * w; Z = .007 + .005 * np.sin(u * 9) * np.sin(v * 3); m = mat("papyrus", (1, 1, 1), .85, bump=.25, scale=60, tex=str(p)); P = np.stack([X, (v - .5) * h, Z], -1); i = np.arange(5400).reshape(60, 90); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); mesh("page", P.reshape(-1, 3), F, m, uv=np.stack([u, v], -1).reshape(-1, 2)[F])
    rm = mat("roll", (.60, .45, .25), .85, bump=.4, scale=60)
    for x in (-.235, .235): path_tube([(x, -.25, .032), (x, 0, .032), (x, .25, .032)], .032, rm); path_tube([(x, -.30, .032), (x, 0, .032), (x, .30, .032)], .010, mat("rod", (.12, .06, .03), .5))
    path_tube([(.05, -.20, .012), (.12, -.10, .012), (.19, .0, .014)], .0045, mat("reed", (.52, .36, .14), .55, bump=.4, scale=60)); fire((-.34, .16, .05), .075, D, 1.6, 3); lathe([(.02, .0), (.045, .012), (.05, .03), (.035, .042), (.001, .043)], mat("lamp", (.30, .15, .08), .8)).location = (-.34, .16, 0)
    light("AREA", (.8, .4, .8), (0, 0, 0), 5, (.4, .55, 1), .4); light("AREA", (-.7, .1, .6), (0, 0, 0), 9, (1, .66, .38), .2)
    cam(D, ((-.06, -.52, .52), (-.02, .06, 0)), ((.05, -.44, .40), (.02, .03, 0)), 44, (0, .0, .01), 5)


def s19b(D):
    """A victor's crown, long dead."""
    world((.015, .018, .025), (.02, .016, .012), 1); box((4, 4, .2), (0, 0, -.1), marble((.40, .35, .29)), 0); crown(.095, olive((.17, .10, .045)))
    m = olive((.15, .085, .04))
    for _ in range(26): a, r = RNG.uniform(0, 6.28), RNG.uniform(.10, .26); q = leafy(np.array([[0, 0, 0], [.01, 0, 0], [.02, 0, 0]]), np.array([[0, 0, 1.0]] * 3), m); q.data.materials[0] = m; q.location = (r * math.cos(a), r * math.sin(a), .004); q.rotation_euler = (0, 0, RNG.uniform(0, 6)); q.scale = (.7,) * 3
    dust(D, (0, 0, 0), 40, .4); light("AREA", (-.7, .45, .45), (0, 0, 0), 7, (1, .74, .46), .15); light("AREA", (.7, .4, .7), (0, 0, 0), 4, (.45, .6, 1), .4)
    cam(D, ((.06, -.46, .34), (0, 0, .01)), ((-.02, -.36, .27), (0, 0, .01)), 46, (0, -.06, .02), 4)


def s19c(D):
    court(statue_=False, people=False); m = mat("rope", (.42, .30, .16), .95, bump=1, scale=200); path_tube([(.75 + .30 * math.cos(a) * (1 - a * .02) + .03 * a, -.95 + .20 * math.sin(a), .03 + .006 * a) for a in np.linspace(0, 15, 90)], .012, m); dust(D, (0, 0, .8), 110, 1.0)
    cam(D, ((.18, -3.5, 1.35), (0, 0, 1.12)), ((.0, -4.3, 1.42), (0, 0, 1.30)), 37, (0, -.3, .6), 6)


def digsite(n=26, seed=6):
    """The excavated square on Thasos: low walls, column drums and the round stepped altar."""
    from mathutils import noise
    world((.20, .40, .68), (.84, .80, .70), .75, .515, .16); r = np.random.default_rng(seed); g = ground(90, mat("grass", (.23, .19, .085), .98, bump=1, scale=22, vary=.35), .12, .35, 300, (0, 30, -.03)); s = mat("ruinstone", (.44, .38, .29), .9, bump=.9, scale=18, vary=.22, dirt=((.20, .17, .11), .0, 1.2))
    for rad, z in ((1.75, 0), (1.42, .24), (1.09, .48)):  # each step is a ring of blocks
        k = round(rad * 9)
        for i in range(k):
            if z == .48 and i in (2, 3, 8): continue
            a0, a1 = TAU * i / k + .006, TAU * (i + 1) / k - .006; h = .24 + r.uniform(-.006, .006); A_ = np.linspace(a0, a1, 6); V = [(q * math.cos(a), q * math.sin(a), zz) for q in (rad - .42, rad) for a in A_ for zz in (z, z + h)]; F = [(j * 2, j * 2 + 1, j * 2 + 3, j * 2 + 2) for j in range(5)] + [(12 + j * 2, 14 + j * 2, 15 + j * 2, 13 + j * 2) for j in range(5)] + [(1 + 2 * j, 13 + 2 * j, 15 + 2 * j, 3 + 2 * j) for j in range(5)] + [(0, 12, 13, 1), (10, 11, 23, 22)]
            o = mesh("step", V, F, s, False); b = o.modifiers.new("b", "BEVEL"); b.width, b.segments = .012, 2
    lathe([(1.0, .40), (.6, .44), (.001, .45)], mat("fill", (.36, .28, .18), .98, bump=1, scale=30))
    for i in range(n):
        x, y = r.uniform(-9, 9), r.uniform(4, 24); w, a = r.uniform(1.2, 4), r.choice([0, math.pi / 2]) + .1
        for j in range(int(w / .55)): b = box((.52, .45, r.uniform(.25, .55)), (x + j * .55 * math.cos(a), y + j * .55 * math.sin(a), .16), s, .03); b.rotation_euler = (0, 0, a + r.normal(0, .03))
    for x, y, h in ((-3.2, 5.2, 2.3), (-4.6, 6.4, .9), (3.6, 7.0, 1.5), (2.4, 9.5, 2.9), (5.8, 8.2, .7)): o = lathe([(.30, 0), (.27, h), (.001, h + .01)], s, 160, 20, "drum"); o.location = (x, y, 0)
    o = lathe([(.001, 0), (.30, 0), (.29, .7), (.001, .7)], s, 160, 20, "drum"); o.location, o.rotation_euler = (2.6, .9, .28), (math.radians(90), 0, .7)
    box((400, 120, .1), (0, 150, .35), mat("farsea", (.03, .12, .20), .25), 0); t = mat("pine", (.03, .055, .02), .95, bump=1, scale=30)
    for i, (x, y) in enumerate(((-7, 17), (-9, 20), (7.5, 16), (9.5, 21), (-5, 24), (5, 26))): cypress((x, y, 0), r.uniform(3, 5), t, i)
    light("SUN", (-6, -2.5, 4.2), (0, 0, 0), 3.9, (1, .80, .56), .7); return s


def s20a(D): digsite(); cam(D, ((-1.5, -9.2, 3.6), (.2, 6, .9)), ((-.8, -8.2, 3.2), (.2, 6, .9)), 32, (0, 2, .5), 9)
def s20b(D): digsite(); cam(D, ((1.6, -5.6, 2.7), (0, 0, .30)), ((.8, -4.6, 2.3), (0, 0, .34)), 37, (0, -1, .4), 7)


def chest(m):
    """The marble offering box with a slot in its lid. The words tell worshippers to put in no less than an obol."""
    carved(("ΘΕΟΓΕΝΕΙ", "ΕΙΣΤΟΝ", "ΘΗΣΑΥΡΟΝ", "ΜΗΕΛΑΣΣΟΝ", "ΟΒΟΛΟΥ"), .80, .74, .10, 720, 78, None, m, .008, 4).location = (0, -.34, 0); box((.796, .70, .738), (0, .03, .369), m, .01); box((.90, .84, .13), (0, 0, .805), m, .02)
    box((.085, .016, .004), (0, -.10, .8695), mat("slot", (.004, .004, .004), 1), 0); return .8715


def oldmarble(): return mat("oldmarble", (.42, .36, .28), .7, bump=.55, scale=24, vary=.2, dirt=((.20, .15, .09), .0, 1.4))


def s20c(D):
    digsite(18, 9); m = oldmarble(); e = empty((2.9, -1.4, 0), -.25); old = set(bpy.context.scene.objects); chest(m)
    for o in [o for o in bpy.context.scene.objects if o not in old and o.parent is None]: o.parent = e
    c = Vector((2.9, -1.4, 0)); light("AREA", c + Vector((1.6, -2.2, 1.4)), c, 18, (1, .85, .7), .8)
    cam(D, (c + Vector((-.15, -2.75, 1.35)), c + Vector((-.05, 0, .50))), (c + Vector((-.45, -2.0, 1.40)), c + Vector((0, 0, .55))), 40, c + Vector((0, -.35, .6)), 5)


def coin(m):
    o = lathe([(.001, -.0018), (.0128, -.0018), (.0135, 0), (.0128, .0018), (.0105, .0012), (.0100, .0016), (.0045, .0032), (.001, .0036)], m, 40, name="coin"); return o


def offering(D, close):
    """Silver drops through the slot at the statue's feet."""
    square(True); plinth(); raised(); m = oldmarble(); e = empty((0, -1.55, 0)); old = set(bpy.context.scene.objects); top = chest(m)
    for o in [o for o in bpy.context.scene.objects if o not in old and o.parent is None]: o.parent = e
    slot = Vector((0, -1.65, top)); sv = mat("silver", (.78, .77, .74), .25, 1, bump=.3, scale=300, vary=.12); light("AREA", (-.7, -2.3, 1.7), slot, 11, (1, .70, .40), .18); light("AREA", (.8, -1.1, 1.5), slot, 5, (.55, .7, 1), .3); return slot, sv


def drop(o, slot, t, h, spin, g):
    """Falls edge-on into the slot in slow motion (g is the pull); gone inside the box afterwards."""
    K, R, T = [], [], math.sqrt(2 * h / g); o.scale = (1.5,) * 3
    for u in np.arange(t - T - .04, t + .5, 1 / 60):
        z = h - g / 2 * max(u - (t - T), 0) ** 2; K.append((u, tuple(slot + Vector((0, 0, max(z, -.25)))))); R.append((u, (math.radians(90), spin * (t - u) if u < t - .03 else 0, 0)))
    key(o, "location", K); key(o, "rotation_euler", R)


def s21a(D):
    slot, sv = offering(D, False)
    for i, (x, y) in enumerate(((-.17, .05), (-.12, -.03), (.14, .04), (.20, -.05), (-.24, -.06), (.25, .06), (-.155, .035), (.10, -.09))): o = coin(sv); o.location = slot + Vector((x, y, .001 + .0036 * (i == 6))); o.rotation_euler = (0, 0, i)
    for i in range(4): o = coin(sv); drop(o, slot, .45 + i * (D - .5) / 4, .45, 7 + i, 3)
    cam(D, (slot + Vector((.26, -.74, .20)), slot + Vector((.0, .10, .10))), (slot + Vector((.12, -.56, .17)), slot + Vector((0, .10, .08))), 40, slot, 4)


def s21b(D):
    slot, sv = offering(D, True); o = coin(sv); drop(o, slot, 1.55, .30, 5, .75)
    cam(D, (slot + Vector((.05, -.50, .12)), slot + Vector((0, .02, .065))), (slot + Vector((.0, -.38, .095)), slot + Vector((0, .02, .055))), 42, slot + Vector((0, -.005, .01)), 5)


# builder and video frames per rendered key; cuts.py says when each shot starts. Shots where only the camera moves need few keys.
SHOTS = {
    "01a": (s01a, 8), "01b": (s01b, 9), "02a": (s02a, 5), "02b": (s02b, 1), "02c": (s02c, 4), "03": (s03, 10), "04a": (s04a, 5), "04b": (s04b, 1),
    "05a": (s05a, 3), "05b": (s05b, 1), "06a": (s06a, 1), "06b": (s06b, 8), "07a": (s07a, 4), "07b": (s07b, 9), "08a": (s08a, 6), "08b": (s08b, 5),
    "08c": (s08c, 3), "09a": (s09a, 3), "09b": (s09b, 3), "10": (s10, 5), "11a": (s11a, 10), "11b": (s11b, 6), "11c": (s11c, 5), "12a": (s12a, 3),
    "12b": (s12b, 3), "13": (s13, 10), "14a": (s14a, 3), "14b": (s14b, 5), "14c": (s14c, 6), "15a": (s15a, 5), "15b": (s15b, 6), "16": (s16, 4),
    "17a": (s17a, 3), "17b": (s17b, 2), "18a": (s18a, 3), "18b": (s18b, 2), "19a": (s19a, 5), "19b": (s19b, 8), "19c": (s19c, 9), "20a": (s20a, 9),
    "20b": (s20b, 9), "20c": (s20c, 9), "21a": (s21a, 1), "21b": (s21b, 1),
}


def plan():
    """[(id, first video frame, end frame, builder, step)]"""
    from cuts import cuts
    return [(sid, a, b, *SHOTS[sid]) for sid, a, b in cuts()]


if __name__ == "__main__":  # cuts and the number of pictures to render
    P = plan(); assert all(b - a >= 20 for _, a, b, _, _ in P), "a shot is shorter than two thirds of a second"
    for s, a, b, _, st in P: print(s, f"{a / 30:6.2f} {(b - a) / 30:.2f}s", len(range(0, b - a + st - 1, st)))
    print("keys", sum(len(range(0, b - a + st - 1, st)) for _, a, b, _, st in P), "of", P[-1][2], "frames")
