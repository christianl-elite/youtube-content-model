"""The shots of the Zopyrus short. Each function builds one shot that lasts D seconds; SHOTS ties it to the words it starts on."""
import importlib.util, pathlib, tempfile
from motion import *

_s = importlib.util.spec_from_file_location("ea_nasir_shots", pathlib.Path(__file__).parents[1] / "35-ea-nasir-short/shots.py")
ea = importlib.util.module_from_spec(_s); _s.loader.exec_module(ea)

SHOCK = {"x:eyebrows-left-up": .8, "x:eyebrows-right-up": .8, "x:eye-left-opened-up": .7, "x:eye-right-opened-up": .7}
WHOLE = {k: v for k, v in C.ZOP.items() if not k.startswith(("nose", "x:"))} | {"nose_nose-hump-incr": .4}
KING = {**MERCHANT, "nose_nose-hump-incr": .9}
WINE, ROYAL = (.17, .035, .03), (.045, .03, .16)
SEAT = {"upperleg01.L": (-82, 0, 6), "upperleg01.R": (-82, 0, -6), "lowerleg01.L": (80, 0, 0), "lowerleg01.R": (80, 0, 0)}


def empty(name="e", at=(0, 0, 0), turn=0, scale=1):
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e); e.location, e.rotation_euler, e.scale = at, (0, 0, turn), (scale,) * 3; return e


def gold():
    return mat("gold", (.80, .50, .14), .28, 1, bump=.2, scale=50)


# ---------- people ----------
def wraps(f):
    """The bandage objects of a figure, and the matrix that takes them from head space to the scene."""
    return [o for o in f.objs if o.name.startswith("band")], B4(f.mats[H.BONES["head"]], f.frame)


def bandaged(pose, face={}, still=[], **k):
    """Zopyrus afterwards: the wound itself is always under linen, wrapped once and then carried by the head."""
    old, C.ZOP = C.ZOP, {**C.ZOP, **face}
    get = lambda o: np.array([(*v.co, 1) for v in o.data.vertices])
    if not still:
        state = stage.RNG.bit_generator.state; g = C.zopyrus({**STAND, "head": (5, -7, 0), "neck01": (4, 0, 0)}, WINE); stage.RNG.bit_generator.state = state; W, M = wraps(g); still += [get(o) @ np.linalg.inv(M).T for o in W]
        for o in g.objs: bpy.data.objects.remove(o)
    f = C.zopyrus(pose, WINE, **k); C.ZOP = old; W, M = wraps(f); assert len(W) == len(still) == 5
    for o, v in zip(W, still): o.data.vertices.foreach_set("co", (v @ M.T)[:, :3].astype("f4").ravel()); o.data.update()
    linen = W + [o for o in f.objs if o.name.startswith("cap")]
    for o in linen:  # weave and stain stick to the cloth instead of staying behind when the head moves
        o.data.attributes.new("rest", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", get(o)[:, :3].astype("f4").ravel())
    for m in {o.data.materials[0] for o in linen}:
        t = m.node_tree; a = t.nodes.new("ShaderNodeAttribute"); a.attribute_name = "rest"
        for l in [l for l in t.links if l.from_node.type == "TEX_COORD"]: t.links.new(a.outputs["Vector"], l.to_socket)
    return f


def whole(pose, face={}, **k):
    return robed({**WHOLE, **face}, pose, WINE, .034, skin="young_caucasian_male", eyes="blackbrown", **k)


def king(pose, face={}, **k):
    f = robed({**KING, **face}, pose, ROYAL, .075, **k); h, b = Vector(f.at("head", 1)), Vector(f.at("head", 0)); ax = (h - b).normalized(); o = b + ax * .098
    x = (Vector((1, 0, 0)) - ax * ax.x).normalized(); y = ax.cross(x); V, n = [], 96
    for i in range(n):
        a = 6.2832 * i / n; d = x * math.cos(a) + y * math.sin(a); top = .105 if (i // 6) % 2 else .070
        for r, t in ((.094, 0), (.104, top), (.098, top), (.088, 0)): V.append(tuple(o + d * r + ax * t))
    f.objs.append(mesh("crown", V, [(i * 4 + k, ((i + 1) % n) * 4 + k, ((i + 1) % n) * 4 + (k + 1) % 4, i * 4 + (k + 1) % 4) for i in range(n) for k in range(4)], gold(), False)); return f


def lathe(profile, m, n=40, name="lathe"):
    """profile is [(radius, height), ...] from the bottom up"""
    k = len(profile); q = np.arange(k * n).reshape(k, n)
    return mesh(name, [(r * math.cos(6.2832 * j / n), r * math.sin(6.2832 * j / n), z) for r, z in profile for j in range(n)], np.stack([q[:-1], np.roll(q, -1, 1)[:-1], np.roll(q, -1, 1)[1:], q[1:]], -1).reshape(-1, 4), m)


def shaft(a, b, m, tip=None, r=.012):
    """A spear from a to b as one mesh."""
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); x = d.orthogonal().normalized(); y = d.cross(x); L = (b - a).length
    P = [(r, 0), (r, L)] + [(.026, L + .02), (.018, L + .12), (.001, L + .24)]; n = 8
    o = mesh("spear", [a + d * z + (x * math.cos(6.2832 * j / n) + y * math.sin(6.2832 * j / n) * (1 if i < 2 else .35)) * q for i, (q, z) in enumerate(P) for j in range(n)], [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(4) for j in range(n)], m)
    if tip: o.data.materials.append(tip); o.data.polygons.foreach_set("material_index", [int(i >= 2 * n) for i in range(4 * n)])
    return o


def shield(m, rim):
    e = lathe([(.001, .13), (.05, .125), (.10, .075), (.22, .06), (.34, .02), (.36, .0), (.34, -.012), (.001, .06)], m, 44, "shield"); t = path_tube([(.352 * math.cos(a), .352 * math.sin(a), .004) for a in np.linspace(0, 6.2832, 40, endpoint=False)], .012, rim, True)
    return [e, t]


def soldier(color, armed=True, helmet=(.36, .185, .07)):
    """Returns build(pose): a man with a pointed helmet, and a spear in the right hand unless armed is False."""
    def build(p):
        f = robed(LEAN, p, color, .012, False); b, h = Vector(f.at("head", 0)), Vector(f.at("head", 1)); ax = (h - b).normalized()
        c = lathe([(.103, .070), (.107, .085), (.104, .115), (.085, .175), (.045, .235), (.008, .285), (.001, .29)], mat("helmet", helmet, .38, 1, bump=.2, scale=50), 32, "helmet"); M = Matrix.Translation(b + Vector((0, .008, 0))) @ ax.to_track_quat("Z", "Y").to_matrix().to_4x4(); c.data.transform(M); f.objs.append(c)
        if armed:
            w = Vector(f.at("finger3-1.R")); f.objs.append(shaft(w + Vector((0, 0, -w.z + .12)), w + Vector((0, -.05, 1.15)), mat("shaft", (.10, .05, .025), .7), mat("point", (.45, .28, .12), .35, 1)))
        return f
    return build


def group(objs):
    """Takes objects out of the picture and returns a collection to place many times without using more memory."""
    c = bpy.data.collections.new("group")
    for o in objs: c.objects.link(o); bpy.context.scene.collection.objects.unlink(o)
    return c


def place(c, at, turn=0):
    e = empty("copy", at, turn); e.instance_type, e.instance_collection = "COLLECTION", c; return e


def copies(f, places):
    """The same figure, with its movement, at every (x, y, z, turn)."""
    c = group(f.objs); return [place(c, q[:3], q[3]) for q in places]


def march(D, build, places, heading, speed, pace=.27, extra={}, big=1.0):
    """Figures that walk or run in step, in two groups out of phase. heading 0 is toward -Y."""
    n = int(D / pace) + 3; cyc = [ea.stride(big, 0, extra), ea.stride(0, big, extra), ea.stride(-big, 0, extra), ea.stride(0, -big, extra)]; d = Vector((math.sin(heading), -math.cos(heading), 0)) * speed
    for g in (0, 1):
        mine = [(*p, heading) for i, p in enumerate(places) if i % 2 == g]
        if not mine: continue
        f = moving(build, [cyc[(i + g) % 4] for i in range(n)], [i * pace for i in range(n)])
        for e in copies(f, mine):
            p = Vector(e.location); key(e, "location", [(i * pace, p + d * i * pace + Vector((0, 0, -.03 + .025 * big * ((i + g) % 2)))) for i in range(n)])


# ---------- places ----------
def arid(top=(.30, .26, .34), low=(1.0, .42, .14), s=1.0, color=(.46, .29, .155), height=.12):
    world(top, low, s, .54, .16); ground(170, C.sand(color), height, .11, 420, (0, 62, -.03), .005)


def tent(at, s=1, m=None, turn=0, glow=0):
    """A round pavilion with a sagging pointed roof."""
    m = m or cloth("tent", (.42, .30, .19), .3); n, prof = 96, [(1.75, 0), (1.72, .8), (1.70, 1.55), (1.95, 1.50), (1.45, 1.80), (.95, 2.12), (.45, 2.62), (.10, 3.15), (.03, 3.3)]; V = []
    for r, z in prof:
        for j in range(n):
            a = 6.2832 * j / n; w = 1 + .028 * math.cos(a * 12) * (r > .4) * (1.6 if z == 1.50 else 1); V.append((r * w * math.cos(a), r * w * math.sin(a), z - .05 * math.cos(a * 12) * (z == 1.50)))
    k = len(prof); q = np.arange(k * n).reshape(k, n); o = mesh("tent", V, np.stack([q[:-1], np.roll(q, -1, 1)[:-1], np.roll(q, -1, 1)[1:], q[1:]], -1).reshape(-1, 4), m)
    e = empty("tent", at, turn, s); d = box((.75, .06, 1.35), (0, -1.72, .66), mat("door", (1, .45, .15) if glow else (.02, .014, .01), .9, emit=glow), 0); p = path_tube([(0, 0, 3.2), (0, 0, 3.4), (0, 0, 3.75)], .025, mat("pole", (.10, .05, .025), .7))
    for x in (o, d, p): x.parent = e
    return e


def doors(parent, w, tall, y=.35):
    """Two closed cedar leaves with bronze bands, filling a gate."""
    wd, br = mat("cedar", (.15, .07, .035), .7, bump=.7, scale=18, stretch=(6, 6, .6)), mat("band", (.36, .19, .075), .4, 1, bump=.2, scale=70)
    for sg in (-1, 1):
        q = [(.004, 0), (w, 0), (w, tall)] + [(w * math.cos(a), tall + w * math.sin(a)) for a in np.linspace(.1, math.pi / 2, 14)[:-1]] + [(.004, tall + w)]; k = len(q)
        o = [mesh("leaf", [(sg * x, y_, z) for y_ in (y, y + .14) for x, z in q], [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)], wd, False)]
        o += [box((w * .97, .05, .12), (sg * w / 2, y - .02, z), br, .01) for z in (.35, tall * .37, tall * .68, tall * .98)]
        for x in o: x.parent = parent


def rampart(at, s=1, wings=2):
    """The walls of Babylon: the blue gate, plain walls beside it, and towers."""
    e = empty("rampart", at, 0, s); w = C.brick_wall(6.0, 1.15, 2.7, 9); w.parent = e; doors(e, 1.15, 2.7); b = bpy.data.materials["glazed"]; au = bpy.data.materials["gold"]; pl = plaster((.40, .26, .15)); made = []
    for sg in (-1, 1):
        for i in range(wings + 1):  # towers, the pair at the gate glazed
            x, m, h = sg * (4.9 + i * 8.4), b if i == 0 else pl, 7.6 if i == 0 else 6.9; made.append(box((2.2, 2.6, h), (x, .5, h / 2), m, .02))
            made += [box((.42, .42, .5), (x + q, y, h + .25), m, .015) for q in (-.88, 0, .88) for y in (-.58, 1.58)]
            if i == 0: made += [box((2.24, .05, .08), (x, -.82, z), au, .01) for z in (h - .3, h - .8)]
            if i < wings:
                c = x + sg * 4.2; made.append(box((6.3, 1.5, 5.6), (c, .8, 2.8), pl, .03)); made += [box((.55, .5, .55), (c + q, .28, 5.87), pl, .02) for q in np.arange(-2.7, 2.8, .9)]; made += [box((.30, .14, 5.0), (c + q, .03, 2.5), pl, .02) for q in (-2.1, -.7, .7, 2.1)]
    for o in made: o.parent = e
    return e


def arch(at=(0, 9, 0), h=7.2):
    w = C.brick_wall(h); w.location = at; doors(w, 1.25, 3.0); return w


# ---------- the mule ----------
def beast(at, turn, s=1, foal=False, color=(.040, .024, .016)):
    """A mule from rounded limbs melted together. No free model exists, so it stays in low light. Faces +X before turning. Returns (body, head)."""
    bx = .72 if foal else 1
    def melt(parts, vox):
        bm = bmesh.new()
        for a, b, r0, r1 in parts:
            a, b = Vector(a), Vector(b); n = max(2, int((b - a).length / (min(r0, r1) * .22)))
            for i in range(n + 1):
                k = i / n; r = r0 + (r1 - r0) * k; bmesh.ops.create_icosphere(bm, subdivisions=3 if r > .12 else 2, radius=r, matrix=Matrix.Translation(a.lerp(b, k)))
        me = bpy.data.meshes.new("beast"); bm.to_mesh(me); o = bpy.data.objects.new("beast", me); bpy.context.scene.collection.objects.link(o); me.materials.append(fur); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        x = o.modifiers.new("r", "REMESH"); x.mode, x.voxel_size, x.use_smooth_shade = "VOXEL", vox, True; x = o.modifiers.new("s", "SMOOTH"); x.factor, x.iterations = .5, 5 if vox < .02 else 10; return o
    fur = mat("fur", color, .62, bump=.35, scale=160, vary=.3, stretch=(.35, 1, 1)); fur.node_tree.nodes["Principled BSDF"].inputs["Sheen Weight"].default_value = .4
    T = .82 if foal else 1
    body = [((-.52 * bx, 0, 1.13), (.0, 0, 1.06), .29 * T, .315 * T), ((0, 0, 1.06), (.40 * bx, 0, 1.12), .315 * T, .29 * T), ((-.64 * bx, 0, 1.17), (-.45 * bx, 0, 1.14), .265 * T, .29 * T), ((.36 * bx, 0, 1.28), (.50 * bx, 0, 1.12), .20 * T, .235 * T),
            ((-.88 * bx, 0, 1.28), (-.97 * bx, 0, .98), .034, .026), ((-.97 * bx, 0, .98), (-.96 * bx, 0, .66), .034, .058), ((-.96 * bx, 0, .66), (-.95 * bx, 0, .48), .058, .018)]
    for sd in (-1, 1):
        y, k = .145 * sd * (.8 if foal else 1), .035 * sd
        body += [((.43 * bx + k, y, 1.0), (.44 * bx + k, y, .60), .145 * T, .070), ((.44 * bx + k, y, .62), (.44 * bx + k, y, .54), .072, .064), ((.44 * bx + k, y, .54), (.43 * bx + k, y, .17), .054, .042), ((.43 * bx + k, y, .17), (.47 * bx + k, y, .04), .046, .066),
                 ((-.62 * bx - k, y, 1.06), (-.50 * bx - k, y, .74), .215 * T, .11 * T), ((-.50 * bx - k, y, .74), (-.70 * bx - k, y, .56), .095, .064), ((-.70 * bx - k, y, .56), (-.67 * bx - k, y, .17), .056, .042), ((-.67 * bx - k, y, .17), (-.62 * bx - k, y, .04), .046, .066)]
    root = empty("mule", at, turn, s); b = melt(body, .022); b.parent = root
    P = Vector((.46 * bx, 0, 1.22)); q = lambda x, y, z: Vector((x, y, z)) - Vector((.46, 0, 1.22)); L = .92 if foal else 1
    h = [(q(.44, 0, 1.18), q(.66, 0, 1.40), .235 * T, .180 * T), (q(.66, 0, 1.40), q(.82, 0, 1.56), .180 * T, .135), (q(.84, 0, 1.58), q(.97, 0, 1.50), .135, .125), (q(.97, 0, 1.50), q(1.20, 0, 1.20), .125, .078), (q(1.20, 0, 1.20), q(1.25, 0, 1.12), .080, .072)]
    for sd in (-1, 1): h += [(q(.82, .075 * sd, 1.66), q(.79, .110 * sd, 1.80), .030, .046), (q(.79, .110 * sd, 1.80), q(.775, .130 * sd, 1.94), .046, .013)]
    h.append((q(.52, 0, 1.44), q(.80, 0, 1.70), .036, .030))  # short upright mane
    hd = melt(h, .015); hd.parent, hd.location = root, P; hd.scale = (L,) * 3
    for sd in (-1, 1):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.021, location=q(.985, .108 * sd, 1.545)); y = bpy.context.object; y.data.materials.append(mat("eyeball", (.01, .006, .004), .05)); y.parent = hd
    return root, hd


# ---------- shots ----------
def gate_day():
    world((.55, .40, .26), (.95, .62, .32), .55, .5, .3); arch(); ground(40, C.sand((.42, .27, .15)), .03, .4, 200)
    light("SUN", (-3, -2.2, 2.6), (0, 0, 0), 4.0, (1, .74, .46), 1); light("AREA", (1.4, .8, 1.9), (0, 0, 1.55), 22, (1, .7, .4), .5)


def s01a(D):
    gate_day(); moving(bandaged, [{**STAND, "head": (5, -7, 0), "neck01": (4, 0, 0)}, {**STAND, "head": (1, 0, 0), "neck01": (4, 0, 0)}], [0, D]).move()
    cam(D, ((.02, -1.02, 1.54), (0, 0, 1.54)), ((-.05, -.84, 1.54), (0, 0, 1.55)), 52, (0, -.13, 1.55), 5)


def night_face(D, poses, a, b, build=bandaged, lens=54, warm=1.0):
    world((.015, .03, .06), (.01, .015, .03), 1); moving(build, poses, [D * i / (len(poses) - 1) for i in range(len(poses))]).move()
    light("AREA", (-1.0, -1.1, 2.2), (0, 0, 1.55), 26, (.75, .87, 1), .5); light("AREA", (1.0, .6, 1.8), (0, 0, 1.55), 40, (.25, .5, 1), .5); light("AREA", (.9, -1.0, 1.2), (0, 0, 1.5), 7 * warm, (1, .55, .3), .4)
    cam(D, a, b, lens, (0, -.13, 1.57), 2.8)


def s01b(D):
    night_face(D, [{**STAND, "head": (8, 12, 0)}, {**STAND, "head": (2, 0, 0)}, {**STAND, "head": (3, -2, 0)}], ((.05, -.82, 1.57), (0, 0, 1.58)), ((.0, -.62, 1.575), (0, 0, 1.585)))


def camp(dusk=False):
    arid(*(((.10, .13, .28), (.95, .40, .16), .8) if dusk else ((.34, .30, .36), (1.0, .52, .22), .9))); c = [cloth("tent", q, .3) for q in ((.42, .30, .19), (.34, .10, .07), (.46, .36, .24))]
    for i, (x, y, s, a) in enumerate(((-3.4, 6, 1.1, .5), (3.8, 7.5, 1.2, -.4), (-6.5, 11, 1.1, .4), (1.2, 14, 1, 0), (7.6, 14, 1.2, -.5), (-3.2, 18, 1.1, .2), (4.6, 21, 1.1, -.2), (-9, 23, 1.3, .3), (10.5, 26, 1.2, 0), (0, 29, 1.2, 0), (-5, 33, 1.2, 0), (6, 35, 1.2, 0))): tent((x, y, 0), s, c[i % 3], a, 1.4 if dusk else 0)


def s02a(D):
    camp(); moving(whole, [{**STAND, "head": (3, 20, 0)}, {**STAND, "head": (0, 3, 0)}, {**STAND, "head": (1, -2, 0)}], [0, D * .6, D]).move()
    light("SUN", (-6, -2, 3), (0, 0, 0), 3.4, (1, .72, .45), 1); light("AREA", (1.6, -.8, 2.0), (0, 0, 1.5), 24, (.6, .75, 1), .6); light("AREA", (-1.2, -1.8, 2.2), (0, 0, 1.4), 26, (1, .80, .58), .6)
    cam(D, ((.34, -1.95, 1.48), (0, 0, 1.42)), ((.06, -1.42, 1.53), (0, 0, 1.52)), 48, (0, -.12, 1.55), 2.8)


def throne_room():
    """The cover's throne without the man on it."""
    C.nose_king(False); r = next(o for o in bpy.context.scene.objects if o.name.startswith("root"))
    for o in [*r.children, r]: bpy.data.objects.remove(o)


FEET = np.unique(H.BASE["faceVerts"])


def seated(build, poses, times):
    """A king who sits, stands or anything between: his feet stay where they are on the floor."""
    P = []
    def b(p): f = build(p); q = f.p[FEET]; low = q[:, 2].min(); P.append(Vector((0, -q[q[:, 2] < low + .05][:, 1].mean() - .47, -low))); return f
    f = moving(b, poses, times).move(); key(f.root, "location", list(zip(times, P))); return f


def lerp(a, b, s):
    z = (0, 0, 0); return {k: tuple(np.array(a.get(k, z)) * (1 - s) + np.array(b.get(k, z)) * s) for k in {*a, *b}}


def rest():
    """Sitting with a hand on each knee."""
    v = H.shape(KING); p = {**SEAT, **H.curl(v, "L", (24, 26, 18), (5, 10, 10)), **H.curl(v, "R", (24, 26, 18), (5, 10, 10))}
    return H.reach(v, H.reach(v, p, "L", (2.1, .9, 4.3), (1, 0, -.6)), "R", (-2.1, .9, 4.3), (-1, 0, -.6))


def s02b(D):
    throne_room(); REST = rest(); seated(king, [{**REST, "head": (4, 8, 0)}, {**REST, "head": (0, -2, 0)}], [0, D]); cam(D, ((.30, -3.0, .95), (0, 0, .95)), ((.10, -2.5, 1.05), (0, 0, 1.02)), 42, (0, -.3, 1.2), 4)


def s02c(D):
    camp(); rampart((0, 58, 0), 2.6, 2); ea.ziggurat((9, 110, 0), 5.5, plaster((.36, .22, .125)))
    light("SUN", (-7, -4, 3.2), (0, 0, 0), 3.8, (1, .62, .32), 1.2)
    cam(D, ((-.6, -5.5, 2.2), (0, 40, 7.0)), ((.5, -3.0, 4.6), (0, 40, 7.4)), 33, (0, 14, 3), 11)


def s03a(D):
    arid((.20, .30, .48), (.95, .60, .34), .8); rampart((0, 0, 0), 1, 1)
    light("SUN", (-5, -4, 3.6), (0, 0, 0), 4.0, (1, .68, .38), .8); cam(D, ((2.6, -8.2, .7), (.6, 0, 3.8)), ((1.7, -7.6, .8), (.4, 0, 4.7)), 30, (0, 0, 4), 9)


def shouter(p):
    return robed({**LEAN, U + "young-averagemuscle-averageweight": .4, U + "old-averagemuscle-averageweight": .6, **p[1]}, p[0], (.05, .10, .13), .03)


def s03b(D):
    arid((.16, .28, .50), (.85, .60, .40), .8); rampart((0, 0, 0), 1, 1); up = {"upperarm01.L": (-35, 0, 30), "lowerarm01.L": (-60, 0, 0), "upperarm01.R": (0, 0, 28), "neck01": (14, 0, 0), "spine03": (8, 0, 0)}
    moving(shouter, [({**up, "upperarm01.L": (0, 0, -30), "head": (6, 10, 0)}, {}), ({**up, "head": (0, 0, 0)}, {"x:mouth-open": .6}), ({**up, "upperarm01.L": (-60, 0, 40), "head": (4, -6, 0)}, {"x:mouth-open": .3}), ({**up, "head": (0, 4, 0)}, {"x:mouth-open": .7})], [0, D * .4, D * .7, D]).move((0, .62, 6.0))
    light("SUN", (-5, -4, 3.6), (0, 0, 0), 4.0, (1, .68, .38), .8); cam(D, ((.7, -6.0, 3.2), (0, .3, 6.55)), ((.4, -4.6, 4.1), (0, .4, 6.75)), 40, (0, .5, 7.2), 5)


def s04a(D):
    arid((.16, .28, .50), (.85, .60, .40), .8); rampart((0, 0, 0), 1, 1); T = {**STAND, "neck01": (12, 0, 0)}; g = {"x:mouth-corner-puller": .8, "x:eye-left-slit": .3, "x:eye-right-slit": .3}
    moving(shouter, [({**T, "head": (2, 6, 0)}, {"x:mouth-open": .15}), ({**T, "head": (-4, 2, 3)}, {**g, "x:mouth-open": .6}), ({**T, "head": (4, -4, 0)}, {**g, "x:mouth-open": .2}), ({**T, "head": (-2, 0, -3)}, {**g, "x:mouth-open": .7}), ({**T, "head": (2, 0, 0)}, {**g, "x:mouth-open": .3})], [D * i / 4 for i in range(5)]).move((0, .62, 6.0))
    light("SUN", (-5, -4, 3.6), (0, 0, 0), 3.6, (1, .70, .42), .8); light("AREA", (1.2, -1.0, 7.4), (0, .6, 7.5), 9, (.6, .75, 1), .5); cam(D, ((.30, -.95, 7.22), (0, .6, 7.44)), ((.12, -.62, 7.30), (0, .6, 7.49)), 46, (0, .5, 7.5), 4)


def s04b(D):
    camp(True); _, h = beast((-.05, 0, 0), -.75); key(h, "rotation_euler", [(0, (0, .10, 0)), (D * .5, (0, -.04, .10)), (D, (0, .02, .04))], True)
    c = cloth("pack", (.30, .10, .06), 1); m = bpy.data.objects["mule"]
    for sd in (-1, 1): o = ingot((-.08, .35 * sd, 1.04), c, 1); o.scale = (.26, .15, .27); o.parent = m
    o = mesh("saddle", [(x, .375 * math.sin(a), 1.06 + .345 * math.cos(a)) for x in (-.38, .22) for a in np.linspace(-1.5, 1.5, 20)], [(i, i + 1, i + 21, i + 20) for i in range(19)], cloth("saddle", (.10, .16, .20), 1)); o.parent = m
    light("SUN", (9, 9, 3.2), (0, 0, 1), 4.5, (1, .50, .22), 1.2); light("AREA", (-2.2, -2.2, 2.2), (0, 0, 1.2), 60, (.75, .75, 1), 1)
    cam(D, ((.95, -4.3, 1.15), (.22, 0, 1.15)), ((.9, -3.5, 1.3), (.36, 0, 1.22)), 42, (.5, -.4, 1.3), 4)


def tent_inside(c=(.30, .19, .10), lamp=(.55, -.35, 1.12)):
    """Inside a tent at night: hanging cloth and lamplight."""
    world((.010, .012, .02), (.02, .012, .008), 1); m = cloth("canvas", c, .3); n = 220; X = np.linspace(-4, 4, n); V = [(x, 1.7 + .10 * math.sin(x * 5) + .05 * math.sin(x * 11 + 1), z) for z in (0, 1.5, 3.4) for x in X]
    mesh("canvas", V, [(k * n + i, k * n + i + 1, (k + 1) * n + i + 1, (k + 1) * n + i) for k in (0, 1) for i in range(n - 1)], m); ground(8, C.sand((.30, .19, .10)), .02, 1)


def s05a(D):
    tent_inside(); T = {**STAND, "spine03": (4, 0, 0)}
    moving(lambda p: whole(*p), [({**T, "head": (4, 22, 0)}, {}), ({**T, "head": (10, 8, 0)}, {}), ({**T, "head": (12, 0, 0)}, {**SHOCK, "x:mouth-open": .25})], [0, D * .45, D * .85]).move()
    light("AREA", (.75, -.9, 1.05), (0, 0, 1.5), 22, (1, .55, .24), .25); light("AREA", (-1.3, .8, 2.1), (0, 0, 1.5), 26, (.35, .5, 1), .5); light("AREA", (.8, .9, 1.4), (0, 1.7, 1.4), 14, (1, .5, .2), .4)
    cam(D, ((.22, -1.35, 1.40), (0, 0, 1.49)), ((.08, -1.08, 1.42), (0, 0, 1.51)), 52, (0, -.12, 1.55), 2.8)


def s05b(D):
    arid((.10, .12, .26), (1.0, .42, .15), .8); bpy.ops.mesh.primitive_uv_sphere_add(radius=8, location=(-20, 190, 26)); bpy.context.object.data.materials.append(mat("sun", (1, .70, .36), emit=9))
    _, h = beast((-.25, .35, 0), .08); key(h, "rotation_euler", [(0, (0, .10, 0)), (D, (0, .30, -.12))]); r, k = beast((.62, -.35, 0), math.pi - .25, .56, True, (.065, .040, .025)); key(k, "rotation_euler", [(0, (0, .30, 0)), (D * .7, (0, -.15, 0)), (D, (0, -.20, .05))])
    key(r, "rotation_euler", [(0, (0, .05, math.pi - .25)), (D * .4, (.03, -.03, math.pi - .25)), (D * .8, (-.02, .0, math.pi - .25)), (D, (0, 0, math.pi - .25))])
    light("SUN", (-2.5, 20, 3.4), (0, 0, 0), 6, (1, .62, .30), 1.2); light("AREA", (2.4, -3.0, 2.2), (0, 0, .8), 60, (.8, .72, .85), 1.2)
    cam(D, ((.5, -5.2, .85), (.10, 0, 1.0)), ((.35, -4.4, .8), (.12, 0, .98)), 42, (.2, -.2, .9), 5)


def s06a(D):
    tent_inside(); T = {**STAND}
    moving(lambda p: whole(*p), [({**T, "head": (-6, -8, 0)}, {}), ({**T, "head": (-1, 0, 0)}, {"x:eyebrows-left-down": .5, "x:eyebrows-right-down": .5}), ({**T, "head": (0, 4, 0)}, {"x:eyebrows-left-down": .9, "x:eyebrows-right-down": .9})], [0, D * .5, D * .9]).move()
    light("AREA", (.55, -.9, 1.0), (0, 0, 1.5), 20, (1, .52, .22), .22); light("AREA", (-1.3, .8, 2.1), (0, 0, 1.5), 24, (.35, .5, 1), .5)
    cam(D, ((-.18, -1.12, 1.50), (0, 0, 1.53)), ((-.04, -.86, 1.50), (0, 0, 1.545)), 54, (0, -.13, 1.55), 2.8)


def s06b(D):
    """The blade, the hair and the linen: what happened is left to the viewer."""
    C.nose_blade(False)
    for x in lights(): bpy.data.objects.remove(x)
    l = light("AREA", (-.7, .7, .55), (0, 0, 0), 9, (1, .62, .32), .2); key(l, "location", [(0, (-.75, .15, .45)), (D, (.15, .75, .55))]); light("AREA", (.8, .5, .8), (0, 0, 0), 6, (.5, .7, 1), .4); light("AREA", (.05, .75, .75), (0, 0, 0), 6, (1, .80, .6), .8)
    c = bpy.context.scene.camera; c.data.dof.use_dof = True; p = Vector(c.location); key(c, "location", [(0, p + Vector((0, 0, .06))), (D, p + Vector((.015, .02, -.16)))])


def lock(r, m, n=110, K=16):
    """One cut curl of hair, centred on its own origin."""
    b, P = r.uniform(.022, .045), []
    for _ in range(n):
        o_, k = r.normal(0, .0026, 2), r.uniform(.7, 1.35); P.append([(o_[0] + b * k * (math.cos(s * 3.6) * (1 + .3 * s) - .3), o_[1] + b * k * (math.sin(s * 3.6) - .5), .15 * o_[0] + .010 * math.sin(s * 3)) for s in np.linspace(0, 1, K)])
    cv = bpy.data.hair_curves.new("lock"); cv.add_curves([K] * n); cv.points.foreach_set("position", np.array(P, "f4").ravel()); cv.points.foreach_set("radius", np.full(n * K, .00018, "f4")); cv.materials.append(m)
    o = bpy.data.objects.new("lock", cv); bpy.context.scene.collection.objects.link(o); return o


def s06c(D):
    world((.015, .016, .02), (.02, .014, .01), 1); ground(4, plaster((.30, .19, .11)), .006, 3); r = np.random.default_rng(5); m = hair_mat()
    for i in range(46): o = lock(r, m, 80); o.location, o.rotation_euler = (r.normal(0, .17), r.normal(.02, .17), .010), (r.uniform(-.2, .2), r.uniform(-.2, .2), r.uniform(0, 6))
    for i in range(9):  # these fall during the shot, slowly, turning as they go
        o = lock(r, m); x, y, t, a = r.uniform(-.15, .15), r.uniform(-.17, .15), -.25 + i * D / 8.5, r.uniform(0, 6); T = .55
        key(o, "location", [(t + T * q, (x + .03 * math.sin(q * 5 + i) * (1 - q), y, .016 + .75 * (1 - q ** 1.6))) for q in np.linspace(0, 1, 8)]); key(o, "rotation_euler", [(t, (1.8, .8 - i * .3, a + 1.2)), (t + T, (.1, -.1, a))])
    light("AREA", (-.8, .3, .7), (0, 0, 0), 12, (1, .66, .36), .22); light("AREA", (.8, .6, .8), (0, 0, 0), 7, (.45, .62, 1), .4)
    cam(D, ((.05, -.62, .52), (0, 0, .03)), ((.02, -.56, .47), (0, 0, .03)), 46, (0, -.02, .03), 5)


def s06d(D):
    """A whip dropped in the lamplight."""
    world((.012, .014, .02), (.018, .012, .008), 1); ground(4, plaster((.28, .18, .105)), .006, 3); lt = mat("leather", (.085, .035, .018), .42, bump=.5, scale=140, vary=.3)
    coil = [Vector(((.085 + .017 * a / 6.28) * math.cos(a) + .02, (.085 + .017 * a / 6.28) * math.sin(a) + .02, .0085 + .0015 * math.sin(a * 2.3) + .0002 * a)) for a in np.linspace(0, 6.2832 * 2.6, 84)]; e = coil[-1]
    path_tube([*coil, e + Vector((-.035, -.045, -.002)), e + Vector((-.01, -.10, -.003)), e + Vector((.05, -.125, .000)), e + Vector((.12, -.12, .003))], .0065, lt); path_tube([e + Vector((.11, -.121, .003)), e + Vector((.17, -.118, .004)), e + Vector((.29, -.09, .003))], .0125, mat("grip", (.05, .022, .012), .5, bump=.8, scale=90))
    for q, r in ((coil[0], .0075), (e + Vector((.11, -.121, .003)), .0135), (e + Vector((.29, -.09, .003)), .0135)): bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=q); bpy.context.object.data.materials.append(lt)  # closed ends
    w = mat("robe", WINE, .92, bump=.3, scale=220, vary=.18); from mathutils import noise  # his robe, thrown down beside it
    G = np.linspace(-.5, .5, 160); V = [(x + .12, y + .70, -.002 + (.012 + .05 * abs(noise.fractal(Vector((x * 3, y * 5, 2)), 1, 2, 3))) * min(1, (y + .5) * 9)) for y in G for x in G]; q = np.arange(160 * 160).reshape(160, 160); mesh("cloth", V, np.stack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]], -1).reshape(-1, 4), w)
    l = light("AREA", (-.7, .3, .5), (0, 0, 0), 8, (1, .60, .30), .18); key(l, "location", [(0, (-.75, .1, .40)), (D, (-.55, .45, .55))]); light("AREA", (.8, .4, .8), (0, 0, 0), 6, (.4, .58, 1), .4)
    cam(D, ((.06, -.52, .46), (0, .05, .02)), ((.0, -.42, .38), (0, .05, .02)), 40, (0, 0, .03), 4)


def s07a(D):
    throne_room(); REST = rest(); up = {**STAND, "upperarm01.L": (-12, 0, -30), "upperarm01.R": (-12, 0, 30), "lowerarm01.L": (-22, 0, 0), "lowerarm01.R": (-22, 0, 0), "head": (-2, 0, 0)}; lean = {**REST, "spine03": (26, 0, 0), "head": (-14, 0, 0)}
    K = [REST, REST, lean, {**lerp(lean, up, .35), "spine03": (28, 0, 0)}, lerp(lean, up, .7), up, up]; t = [0, .25, .5, .68, .86, 1.05, max(D, 1.2)]
    seated(lambda p: king(p, {**SHOCK, "x:mouth-open": .2}), K, t); cam(D, ((.35, -3.5, 1.0), (0, 0, 1.05)), ((.12, -2.9, .85), (0, -.2, 1.25)), 38, (0, -.4, 1.3), 5)


def s07b(D):
    throne_room(); m = {"x:eyebrows-left-inner-up": .7, "x:eyebrows-right-inner-up": .7, "x:eye-left-opened-up": .7, "x:eye-right-opened-up": .7}; T = {**STAND, "neck01": (4, 0, 0)}
    moving(lambda p: king(*p), [({**T, "head": (0, 6, 0)}, {**m, "x:mouth-open": .1}), ({**T, "head": (-3, 2, 0)}, {**m, "x:mouth-open": .5}), ({**T, "head": (2, 0, 0)}, {**m, "x:mouth-open": .15}), ({**T, "head": (-2, -2, 0)}, {**m, "x:mouth-open": .5}), ({**T, "head": (2, -2, 0)}, {**m, "x:mouth-open": .12})], [0, .25, .5, .8, 1.15]).move((0, -.47, 0))
    light("AREA", (-1.0, -1.9, 2.0), (0, -.5, 1.55), 20, (1, .76, .5), .4); cam(D, ((.18, -1.75, 1.50), (0, -.47, 1.56)), ((.05, -1.48, 1.52), (0, -.47, 1.58)), 50, (0, -.6, 1.56), 2.8)


def s08(D):
    night_face(D, [{**STAND, "head": (16, 0, 0), "neck01": (6, 0, 0)}, {**STAND, "head": (0, 0, 0), "neck01": (4, 0, 0)}, {**STAND, "head": (0, 0, 0), "neck01": (4, 0, 0)}], ((-.03, -.98, 1.53), (0, 0, 1.545)), ((0, -.80, 1.54), (0, 0, 1.555)), warm=2.2)


def s09a(D):
    arid((.42, .36, .40), (1.0, .58, .30), .8); arch((0, 13, 0), 8.4); march(D, bandaged, [(0, 0, 0)], math.pi, .95, .29, {"neck01": (10, 0, 0), "upperarm01.L": (4, 0, -30), "upperarm01.R": (-4, 0, 30)}, .75)
    light("SUN", (-6, -1.5, 3.4), (0, 0, 0), 4.2, (1, .68, .38), .8); cam(D, ((.5, -3.6, .8), (0, 6, 2.6)), ((.25, -2.2, .95), (0, 6, 2.7)), 32, (0, .8, 1.2), 6)


def gate_guards(D, poses, a, b, lens):
    gate_day(); g = soldier((.06, .09, .13))({**STAND})
    copies(g, [(-.62, -.62, -.02, math.pi - .5), (.66, -.50, -.02, math.pi + .6)]); moving(lambda p: bandaged(*p), poses, [D * i / (len(poses) - 1) for i in range(len(poses))]).move(); cam(D, a, b, lens, (0, -.13, 1.55), 3.2)


def s09b(D): gate_guards(D, [({**STAND, "head": (12, 10, 0)}, {}), ({**STAND, "head": (4, 2, 0)}, {}), ({**STAND, "head": (8, -8, 0)}, {})], ((.10, -2.15, 1.50), (0, 0, 1.50)), ((.04, -1.75, 1.52), (0, 0, 1.52)), 50)


def s09c(D):
    gate_day(); moving(lambda p: bandaged(*p), [({**STAND, "head": (10, -6, 0)}, {}), ({**STAND, "head": (2, 0, 0)}, {}), ({**STAND, "head": (0, 1, 0)}, {})], [0, D * .5, D]).move(); cam(D, ((-.10, -.84, 1.55), (0, 0, 1.56)), ((.0, -.62, 1.565), (0, 0, 1.575)), 54, (0, -.13, 1.57), 3.2)


def s10(D):
    arid((.42, .36, .40), (1.0, .58, .30), .8); arch((0, 6.5, 0), 7.6); f = soldier((.06, .10, .15))({**STAND, "head": (2, 0, 0)}); r = np.random.default_rng(2)
    copies(f, [((i - 3.5 + .5 * (j % 2)) * .78 + r.normal(0, .02), 1.0 + j * .95, 0, r.normal(0, .06)) for j in range(5) for i in range(8)]); moving(bandaged, [{**STAND, "head": (6, 10, 0)}, {**STAND, "head": (0, 0, 0)}], [0, D]).move((0, -.35, 0))
    light("SUN", (-5, -4, 3.8), (0, 0, 0), 3.8, (1, .70, .42), .8); cam(D, ((.35, -3.0, 1.55), (0, 0, 1.45)), ((.1, -4.2, 2.05), (0, 0, 1.45)), 40, (0, -.4, 1.5), 5)


def s11a(D):
    ea.desert((-10, 190, 20)); r = np.random.default_rng(3); g = bpy.data.objects["ground"]; g.location.z = -1.25
    march(D, soldier((.05, .04, .04)), [(-2.75 - i * .72, 9 + (i % 2) * .7 + r.normal(0, .1), 0) for i in range(16)], math.pi / 2, 1.5); box((90, 3.2, 1.2), (0, 9.2, -.62), C.sand((.30, .19, .10)), .3)
    march(D, bandaged, [(-1.6, 9.2, 0)], math.pi / 2, 1.5); light("SUN", (-4, 22, 4), (0, 0, 1), 5, (1, .60, .30), 1.2); light("AREA", (0, 2, 3), (0, 9, 1), 160, (.7, .6, .7), 2)
    cam(D, ((-2.5, 3.2, .75), (-2.2, 9.2, 1.45)), ((-.2, 3.2, .7), (.1, 9.2, 1.45)), 37, (-1, 9.2, 1), 6)


def field(n, deep, wide, seed=4):
    """Where they stood: shields, spears and cloaks on the sand, one set for each group of men. No bodies are shown."""
    ea.desert((14, 190, 15)); next(o for o in bpy.data.objects if o.name.startswith("Sphere")).visible_shadow = False; bpy.data.objects.remove(bpy.data.objects["ground"]); ground(170, C.sand((.40, .25, .14)), .10, .16, 420, (0, 62, 0), .006); r = np.random.default_rng(seed); land = BVHTree.FromObject(bpy.data.objects["ground"], bpy.context.evaluated_depsgraph_get()); rim = mat("rim", (.40, .24, .10), .4, 1)
    S = [shield(mat("face", c, q, k, bump=.4, scale=20, vary=.35), rim) for c, q, k in (((.42, .22, .08), .4, 1), ((.20, .03, .02), .7, 0), ((.30, .20, .10), .8, 0))]; P = shaft((0, 0, -.35), (0, 0, 1.75), mat("shaft", (.10, .05, .025), .7), mat("point", (.45, .28, .12), .35, 1)); from mathutils import noise
    G = np.linspace(-.6, .6, 40); q = np.arange(1600).reshape(40, 40); K = [mesh("cloak", [(x * 1.1, y * .7 * (1 + .3 * math.sin(x * 4 + i)), .05 + .13 * abs(noise.fractal(Vector((x * 2.4, y * 3, i * 7)), 1, 2, 3)) - .14 * (max(abs(x), abs(y)) > .55)) for y in G for x in G], np.stack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]], -1).reshape(-1, 4), cloth("cloak", c, .4)) for i, c in enumerate(((.16, .03, .025), (.10, .08, .06), (.07, .08, .12)))]
    def put(o, x, y, z, e, p=None): c = o.copy(); bpy.context.scene.collection.objects.link(c); c.location, c.rotation_euler = (x, y, z), e; return c
    for i in range(n):
        y = deep[0] + (deep[1] - deep[0]) * r.random() ** .8; x = r.uniform(-1, 1) * wide * (1 + y * .30); h = land.ray_cast(Vector((x, y, 9)), Vector((0, 0, -1)))[0]; z = h.z if h else 0; k = i % 3; a = r.uniform(0, 6.28)
        if k == 0 and abs(x) > .25: put(P, x, y, z, (r.normal(0, .22), r.normal(0, .22), a))
        elif k == 1: e = (r.normal(0, .14), r.normal(0, .14), a) if r.random() < .75 else (1.25, r.normal(0, .2), a); [put(o, x, y, z + (.02 if e[0] < 1 else .24), e) for o in S[r.integers(3)]]
        else: put(K[r.integers(3)], x, y, max((q.z for q in (land.ray_cast(Vector((x + .5 * math.cos(t), y + .5 * math.sin(t), 9)), Vector((0, 0, -1)))[0] for t in range(6)) if q), default=z) + .02, (0, 0, a))  # on the highest ground under it
    for o in [P, *K, *sum(S, [])]: o.hide_render = True
    light("SUN", (3, 14, 3.6), (0, 0, 0), 5, (1, .60, .32), 1.2); light("AREA", (-3, -4, 4), (0, 3, 0), 260, (.72, .66, .85), 2.5)


def s11b(D): field(150, (-.8, 22), 1.5); cam(D, ((-.35, -3.6, .70), (0, 6, .45)), ((.25, -3.3, .85), (0, 6, .50)), 36, (0, .6, .3), 5)
def s11c(D): field(600, (-1.5, 42), 2.4, 5); cam(D, ((.5, -4.2, 2.0), (0, 12, .35)), ((-.2, -4.0, 2.4), (0, 12, .4)), 34, (0, 4, .3), 7)
def s11d(D): field(1900, (-2, 85), 3.2, 6); cam(D, ((-.4, -5.0, 4.4), (0, 22, .2)), ((.2, -6.0, 6.6), (0, 24, .2)), 32, (0, 12, .3), 9)


def s12a(D):
    C.nose_seven_thousand(False, True); r = next(o for o in bpy.context.scene.objects if o.name.startswith("root"))
    for o in [*r.children, r]: bpy.data.objects.remove(o)
    moving(bandaged, [{**STAND, "head": (10, 8, 0)}, {**STAND, "head": (-2, 0, 0)}], [0, D]).move((0, .3, .55), 0, 1.15)
    cam(D, ((.25, -3.8, 1.55), (0, 0, 1.62)), ((.0, -2.9, 1.85), (0, 0, 1.95)), 42, (0, .2, 2), 6)


def s12b(D):
    arid((.010, .018, .05), (.05, .075, .16), 1, (.16, .13, .12)); r = np.random.default_rng(9); g = C.glazed(); box((26, 2.2, 6), (0, .2, 3), g, .02); fire = mat("fire", (1, .40, .10), emit=9)
    for x in np.arange(-5.5, 5.6, 1.1): box((.72, .5, .5), (x, 1.05, 6.25), g, .01); box((.38, .5, .40), (x, 1.05, 6.68), g, .01)
    for i in range(170):  # the camp fires of the army outside
        x, y = r.uniform(-60, 60), r.uniform(28, 130); bpy.ops.mesh.primitive_ico_sphere_add(radius=.16, location=(x, y, .35)) if i == 0 else None
        if i == 0: o = bpy.context.object; o.data.materials.append(fire); src = o; o.scale.z = 1.5
        else: o = src.copy(); bpy.context.scene.collection.objects.link(o); o.location = (x, y, .35)
    moving(bandaged, [{**STAND, "head": (4, 24, 0)}, {**STAND, "head": (4, -14, 0)}], [0, D]).move((0, .30, 6.0), math.pi)
    light("AREA", (-2.4, -1.6, 8.6), (0, .3, 7), 100, (.45, .62, 1), .8); light("AREA", (1.9, .1, 7.0), (0, .3, 7.1), 34, (1, .50, .20), .4)
    cam(D, ((.45, -3.1, 7.75), (0, 6, 6.75)), ((.15, -2.4, 7.85), (0, 6, 6.85)), 38, (0, .3, 7.4), 4)


def s13a(D):
    world((.004, .005, .008), (.004, .004, .005), 1); moving(bandaged, [{**STAND, "head": (4, -5, 0)}, {**STAND, "head": (-1, 0, 0)}], [0, D]).move()
    light("AREA", (-1.25, -.35, 1.75), (0, -.05, 1.56), 26, (.55, .72, 1), .3); b = light("AREA", (1.25, -.35, 1.55), (0, -.05, 1.56), .01, (1, .50, .24), .3); key(b.data, "energy", [(0, .01), (D * .5, 1), (D, 22)])
    cam(D, ((0, -1.05, 1.55), (0, 0, 1.56)), ((0, -.76, 1.56), (0, 0, 1.57)), 54, (0, -.13, 1.57), 2.8)


def s13b(D):
    """Darius lays out the men who will be sacrificed as clay pieces, and they fall."""
    world((.010, .010, .016), (.016, .011, .008), 1); top = ea.wood(); box((3, 1.6, .08), (0, 0, .92), top, .01); m = mat("piece", (.42, .13, .07), .55, bump=.3, scale=60, vary=.2); blue = mat("city", (.02, .12, .34), .35, coat=.4, bump=.2); prof = [(.001, 0), (.017, 0), (.017, .006), (.009, .014), (.0075, .034), (.011, .040), (.0105, .048), (.005, .056), (.001, .057)]
    n = 0; T0 = D * .62
    for j in range(4):
        for i in range(7):
            e = empty("piece", ((i - 3) * .060 + .008 * (j % 2) + .017, -.17 + j * .062, .96)); o = lathe(prof, m, 28); o.parent, o.location = e, (-.017, 0, 0); t = T0 + n * .035 + .02 * ((i * 7 + j * 3) % 5); n += 1  # each tips over the edge of its foot
            key(e, "rotation_euler", [(0, (0, 0, 0)), (t, (0, 0, 0)), (t + .10, (0, .35, 0)), (t + .19, (0, 1.0, 0)), (t + .25, (0, 1.50, 0)), (t + .32, (0, 1.40, 0)), (t + .38, (0, 1.50, 0))])
    for x in (-.24, -.12, 0, .12, .24): box((.10, .035, .07), (x, .15, .995), blue, .004); box((.035, .05, .10), (x + .06, .15, 1.01), blue, .004)
    king({**STAND, "neck01": (20, 0, 0), "head": (14, 0, 0), "spine03": (14, 0, 0)}).move((0, .82, 0)); light("AREA", (-.6, -.3, 1.45), (0, 0, 1.0), 7, (1, .60, .28), .15); light("AREA", (-.5, .1, 1.35), (0, .8, 1.5), 7, (1, .52, .22), .2); light("AREA", (1.2, .9, 1.9), (0, .4, 1.2), 20, (.38, .5, 1), .5)
    cam(D, ((.05, -.92, 1.26), (0, .02, 1.13)), ((.0, -.74, 1.20), (0, .02, 1.10)), 42, (0, -.06, .98), 5)


def dagger(m, grip):
    n = 30; V = []
    for i in range(n + 1): s = i / n; w = .019 * (1 - s ** 3.2) + .0005; V += [(-w, s * .20, 0), (0, s * .20, .0045), (w, s * .20, 0), (0, s * .20, -.0045)]
    q = np.arange(4 * (n + 1)).reshape(-1, 4); a = mesh("blade", V, np.stack([q[:-1], np.roll(q, -1, 1)[:-1], np.roll(q, -1, 1)[1:], q[1:]], -1).reshape(-1, 4), m, False)
    g = lathe([(.001, -.115), (.014, -.115), (.016, -.105), (.010, -.095), (.0095, -.05), (.0105, -.01), (.001, -.005)], grip, 20, "grip"); g.data.transform(Matrix.Rotation(math.radians(-90), 4, "X")); g.data.transform(Matrix.Scale(1, 4)); b = box((.062, .014, .012), (0, .0, 0), m, .004); return [a, g, b]


def s14a(D):
    world((.015, .017, .024), (.02, .014, .01), 1); from mathutils import noise; G = np.linspace(-1.0, 1.0, 200); q = np.arange(200 * 200).reshape(200, 200)
    mesh("cloth", [(x, y, .02 * noise.fractal(Vector((x * 2.2, y * 2.2, 3)), 1, 2, 3)) for y in G for x in G], np.stack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]], -1).reshape(-1, 4), mat("dark", (.055, .018, .018), .92, bump=.3, scale=220, vary=.18)); r = np.random.default_rng(3)
    S = group(dagger(mat("edge", (.62, .44, .22), .24, 1, bump=.15, scale=90, vary=.2), mat("bone", (.42, .32, .20), .5, bump=.3, scale=60)))
    for i in range(9):
        place(S, ((i - 4) * .115, .02 * r.normal(), .032), r.normal(math.pi, .05))
    l = light("AREA", (-.6, .4, .4), (0, 0, 0), 5, (1, .74, .46), .14); key(l, "location", [(0, (-.75, .3, .35)), (D, (.45, .45, .4))]); light("AREA", (.5, -.4, .6), (0, 0, 0), 2, (.45, .62, 1), .3); light("AREA", (0, .8, .4), (0, 0, 0), 3.5, (.6, .75, 1), .5)
    cam(D, ((-.20, -.46, .40), (-.10, 0, .03)), ((.10, -.42, .36), (.08, 0, .03)), 46, (0, 0, .03), 5)


def s14b(D):
    tent_inside((.26, .15, .08)); T = {**STAND, "neck01": (5, 0, 0)}
    moving(king, [{**T, "head": (2, 0, 0)}, {**T, "head": (10, 0, 0)}], [0, D]).move((-.31, .06, 0), math.pi / 2 - .35); moving(bandaged, [{**T, "head": (0, 0, 0)}, {**T, "head": (3, 0, 0)}], [0, D]).move((.31, 0, 0), -math.pi / 2 + .35)
    light("AREA", (0, -.45, 1.02), (0, 0, 1.55), 15, (1, .54, .24), .2); light("AREA", (-1.6, .9, 2.2), (0, 0, 1.5), 26, (.38, .5, 1), .5); light("AREA", (1.6, .9, 2.2), (0, 0, 1.5), 26, (.38, .5, 1), .5)
    cam(D, ((.12, -1.75, 1.56), (0, 0, 1.58)), ((.0, -1.42, 1.56), (0, 0, 1.58)), 48, (0, -.05, 1.55), 3.5)


def s15a(D):
    field(1500, (3.0, 85), 2.6, 7); moving(bandaged, [{**STAND, "head": (4, 6, 0)}, {**STAND, "head": (14, 0, 0)}], [0, D]).move((0, .6, 0), math.pi)
    cam(D, ((.3, -3.0, 1.35), (0, 14, 1.15)), ((.1, -4.4, 2.9), (0, 14, .9)), 34, (0, .6, 1.4), 6)


def inside_gate():
    """The cover's gate from the city side, without its dark visitor. Returns the two door leaves."""
    C.nose_gate_ajar(False); r = next(o for o in bpy.context.scene.objects if o.name.startswith("root"))
    for o in [*r.children, r]: bpy.data.objects.remove(o)
    return sorted((o for o in bpy.data.objects if o.name.startswith("leaf") and o.type == "EMPTY"), key=lambda o: o.location.x)


def s15b(D):
    for s, e in zip((-1, 1), inside_gate()): e.rotation_euler = (0, 0, s * math.radians(-.6))
    [setattr(o.data, "energy", o.data.energy * .12) for o in lights() if o.location.y > 0]; b = mat("beam", (.16, .075, .035), .65, bump=.7, scale=18, stretch=(.6, 6, 6)); box((2.9, .22, .26), (0, .56, 1.45), b, .02); br = bpy.data.materials["bronze"]
    for x in (-.8, .8): box((.16, .30, .42), (x, .60, 1.45), br, .02)
    moving(bandaged, [{**STAND, "head": (0, 26, 0)}, {**STAND, "head": (0, 6, 0)}], [0, D]).move((0, -1.0, 0), math.pi); light("AREA", (1.8, -1.6, 2.6), (0, -.6, 1.5), 60, (1, .55, .24), .4)
    cam(D, ((.25, -4.6, 1.2), (0, 0, 1.75)), ((.1, -3.7, 1.35), (0, 0, 1.70)), 38, (0, -1.0, 1.5), 5)


def s16a(D):
    ea.desert((6, 190, 17)); g = bpy.data.objects["ground"]; bpy.data.objects.remove(g); ground(170, C.sand((.40, .25, .14)), .10, .16, 420, (0, 62, 0), .006); r = np.random.default_rng(6); run = {"spine03": (12, 0, 0), "neck01": (0, 0, 0)}
    P = [((i - (8 + j) / 2) * 1.05 + r.normal(0, .16), 5.5 + j * 1.6 + r.normal(0, .25), 0) for j in range(16) for i in range(9 + j)]; march(D, soldier((.07, .03, .03)), P, 0, 2.6, .20, run, 1.45)
    light("SUN", (-2, 22, 4.4), (0, 0, 1), 5.5, (1, .60, .30), 1.2); light("AREA", (0, -4, 3), (0, 3, 1), 280, (.75, .62, .65), 2)
    cam(D, ((.2, -3.4, .75), (0, 8, 1.5)), ((.05, -3.9, .75), (0, 8, 1.55)), 36, (0, 3, 1.2), 6)


def s16b(D):
    arid((.10, .12, .24), (.95, .42, .18), .9); g = C.glazed(); box((40, 3, 6), (0, 1.3, 3), g, .02); fall = {"spine03": (8, 0, 0)}
    for x in np.arange(-11, 11.1, 1.1): box((.72, .4, .42), (x, 0, 6.21), g, .01); box((.38, .4, .34), (x, 0, 6.55), g, .01)
    march(D, soldier((.06, .10, .15)), [(-3.6 - i * 1.15 + .2 * (i % 3), .7 + .5 * (i % 2), 6.0) for i in range(8)] + [(1.0 - i * 1.25, 1.9, 6.0) for i in range(3)], math.pi / 2, 2.7, .20, fall, 1.4)
    light("SUN", (6, 14, 4), (0, 0, 1), 5, (1, .55, .26), 1.2); light("AREA", (-1, -8, 8), (0, 1, 6.5), 420, (.55, .65, 1), 2)
    for o in lights(): o.visible_glossy = False
    cam(D, ((.6, -4.2, 6.3), (.2, .6, 6.95)), ((1.0, -3.8, 6.4), (.6, .6, 7.0)), 36, (.3, .7, 6.8), 6)


def s17(D):
    for s, e in zip((-1, 1), inside_gate()): key(e, "rotation_euler", [(D * k / 12, (0, 0, s * math.radians(-1 - 74 * (3 * q * q - 2 * q ** 3)))) for k in range(13) for q in [min(1, max(0, (k / 12 - .06) / .84))]])
    moving(bandaged, [{**STAND, "head": (2, 0, 0)}, {**STAND, "upperarm01.L": (0, 0, -16), "upperarm01.R": (0, 0, 16), "head": (-2, 0, 0)}], [0, D]).move((0, -.75, 0), math.pi)
    cam(D, ((.0, -3.9, 1.2), (0, 0, 1.75)), ((0, -5.2, 1.1), (0, 0, 2.1)), 38, (0, -.75, 1.4), 6)


def s18a(D):
    ea.city(7); w = rampart((0, 7.4, 0), .62, 3)
    cam(D, ((-1.4, -9.0, 2.4), (.6, 20, 4.4)), ((.2, -7.4, 4.2), (.9, 20, 4.6)), 31, (0, 12, 3), 11)


def s18b(D):
    C.nose_king(False); cam(D, ((.18, -2.9, 1.20), (.03, 0, .80)), ((.06, -2.2, 1.12), (.02, 0, .92)), 44, (0, -.3, 1.0), 4)


def s18c(D):
    camp(); moving(lambda p: whole(*p), [({**STAND, "head": (2, -10, 0)}, {}), ({**STAND, "head": (-3, 0, 0)}, {"x:mouth-corner-puller": .5, "x:mouth-retraction": .3})], [0, D * .8]).move()
    light("SUN", (-6, -3, 3), (0, 0, 0), 3.8, (1, .78, .52), 1); light("AREA", (1.6, -.8, 2.0), (0, 0, 1.5), 16, (1, .80, .6), .6); cam(D, ((-.12, -1.30, 1.53), (0, 0, 1.52)), ((-.04, -1.12, 1.54), (0, 0, 1.54)), 50, (0, -.12, 1.55), 2.8)


def s18d(D):
    """Twenty little Babylons on a dark table."""
    world((.012, .012, .02), (.02, .014, .012), 1); box((40, 60, .1), (0, 25, -.05), mat("table", (.035, .022, .018), .32, bump=.2, scale=14), 0); w = rampart((0, 0, 0), .024, 0); c = group([w, *w.children_recursive])
    for i in range(20): place(c, (((i % 4) - 1.5) * .40 + .10 * ((i // 4) % 2 - .5), (i // 4) * .34, 0))
    l = light("AREA", (-1.0, -.4, .9), (0, .5, 0), 22, (1, .72, .42), .25); key(l, "location", [(0, (-1.2, -.5, .8)), (D, (.6, -.6, 1.0))]); light("AREA", (1.0, 2.2, 1.0), (0, .6, 0), 26, (.4, .56, 1), .6)
    cam(D, ((-.10, -.62, .28), (0, .30, .05)), ((.12, -.95, .85), (0, .62, .02)), 40, (0, .15, .06), 6)


GREEK = "ΗΡΟΔΟΤΟΥΑΛΙΚΑΡΝΗΣΣΕΟΣΙΣΤΟΡΙΗΣΑΠΟΔΕΞΙΣΗΔΕΩΣΜΗΤΕΤΑΓΕΝΟΜΕΝΑΕΞΑΝΘΡΩΠΩΝΤΩΙΧΡΟΝΩΙΕΞΙΤΗΛΑΓΕΝΗΤΑΙΜΗΤΕΕΡΓΑΜΕΓΑΛΑΤΕΚΑΙΘΩΜΑΣΤΑΤΑΜΕΝΕΛΛΗΣΙΤΑΔΕΒΑΡΒΑΡΟΙΣΙΑΠΟΔΕΧΘΕΝΤΑΑΚΛΕΑΓΕΝΗΤΑΙΤΑΤΕΑΛΛΑΚΑΙΔΙΗΝΑΙΤΙΗΝΕΠΟΛΕΜΗΣΑΝΑΛΛΗΛΟΙΣΙ"  # the opening of Herodotus, written without spaces as scrolls were


def papyrus():
    """The page as a picture: crossed fibres and columns of ink."""
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    r = np.random.default_rng(1); w, h = 2400, 1300; f = np.ones((h, w)); f *= 1 + .07 * np.repeat(r.normal(0, 1, (h // 3 + 1, 1)), 3, 0)[:h] + .045 * np.repeat(r.normal(0, 1, (1, w // 4 + 1)), 4, 1)[:, :w] + .03 * r.normal(0, 1, (h, w))
    im = Image.fromarray((np.clip(f[..., None] * np.array([.66, .50, .30]), 0, 1) * 255).astype("u1")); ink = Image.new("L", (w, h), 0); d = ImageDraw.Draw(ink); t = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 40); k = 0
    for c in range(4):
        for y in range(130, 1150, 62):
            x = 110 + c * 570
            while x < 110 + c * 570 + 470: q = GREEK[k % len(GREEK)]; k += 1; d.text((x + r.normal(0, 1), y + r.normal(0, 2)), q, font=t, fill=int(r.uniform(190, 250))); x += d.textlength(q, font=t) + 4
    ink = ink.filter(ImageFilter.GaussianBlur(.8)); im.paste((38, 24, 14), (0, 0), ink); p = pathlib.Path(tempfile.gettempdir()) / f"papyrus-{__import__('os').getpid()}.png"; im.save(p); return str(p)


def s19a(D):
    world((.012, .014, .022), (.02, .014, .01), 1); box((3, 1.6, .08), (0, 0, -.04), ea.wood(), .01); n, k = 160, 24; L, H_ = .92, .50; V, uv, F = [], [], []; m = mat("papyrus", (1, 1, 1), .85, bump=.25, scale=200, tex=papyrus())
    for i in range(n + 1):  # flat in the middle, rolled up at both ends
        s = i / n; u = (s - .5) * 1.5; e = max(abs(u) - .38, 0); R = .030; a = e / R; x, z = (u, .004) if e == 0 else (math.copysign(.38 + R * (1 - .035 * a) * math.sin(a), u), .004 + R - R * (1 - .035 * a) * math.cos(a))
        for j in range(k + 1): V.append((x, (j / k - .5) * H_, z + .003 * math.sin(u * 9 + j * .4) * (e == 0) + .001)); uv.append((s, j / k))
    for i in range(n):
        for j in range(k): F.append((i * (k + 1) + j, (i + 1) * (k + 1) + j, (i + 1) * (k + 1) + j + 1, i * (k + 1) + j + 1))
    mesh("scroll", V, F, m, uv=[uv[q] for f in F for q in f]).rotation_euler = (0, 0, .10); ea.lamp((-.17, .36, 0)); light("AREA", (-.6, .5, .5), (0, 0, 0), 6, (1, .66, .36), .2); light("AREA", (.9, .4, .8), (0, 0, 0), 5, (.4, .55, 1), .4)
    cam(D, ((-.06, -.52, .52), (-.04, .03, 0)), ((.06, -.44, .44), (.03, .02, 0)), 46, (0, .0, .0), 4)


def s19b(D):
    world((.015, .018, .025), (.012, .010, .008), 1); t = tablet(1, 1.5, .3, 12, None, 900, True, 57); t.location = (0, 0, -.75); u = 1.5 / 12; z = .75 - 5.5 * u
    light("AREA", (-1.0, -.42, z + .55), (0, 0, z), 12, (1, .74, .46), .14); light("AREA", (1.1, -.5, z - .4), (0, 0, z), 2.5, (.4, .55, 1), .4)
    s = light("SPOT", (-.9, -1.3, z + .1), (-.5, 0, z), 30, (1, .80, .52), .02, angle=9); key(s, "rotation_euler", [(D * i / 10, (Vector((-.5 + .75 * min(1, i / 7), 0, z)) - s.location).to_track_quat("-Z", "Y").to_euler()) for i in range(11)])
    cam(D, ((-.14, -1.65, z + .10), (0, 0, z + .04)), ((.10, -.66, z - .03), (.09, 0, z)), 46, (.05, -.13, z), 4)


def s20(D):
    ea.dig(); g = bpy.data.objects["ground"]; land = BVHTree.FromObject(g, bpy.context.evaluated_depsgraph_get())
    for o in bpy.context.scene.objects:  # pebbles half sunk in the earth
        if o.name.startswith("ingot"): o.location.z = land.ray_cast(Vector((o.location.x, o.location.y, 5)), Vector((0, 0, -1)))[0].z + .3 * o.scale.z
    l = light("SPOT", (-.9, -.6, 1.9), (-.5, .5, 0), 150, (1, .80, .55), .05, angle=22)
    key(l, "rotation_euler", [(D * i / 12, (Vector((-.55 + 1.15 * i / 12, .55 - .5 * i / 12 + .35 * math.sin(i * .9), 0)) - l.location).to_track_quat("-Z", "Y").to_euler()) for i in range(13)]); light("AREA", (1.2, 1.4, 1.4), (0, .3, 0), 7, (.45, .6, 1), .7)
    cam(D, ((-.05, -.95, 1.50), (.02, .30, .0)), ((.08, -.80, 1.30), (.03, .32, .0)), 40, (0, .2, .03), 6)


def last(D, t0, t1, there):
    """The same slow move over two shots: with him, then without him."""
    world((.10, .13, .26), (.95, .46, .20), .75, .5, .25); C.brick_wall(6.4, 1.25, 2.7).location = (0, 1.6, 0); ground(60, C.sand((.40, .26, .15)), .05, .4, 260, (0, 20, 0), .005); light("SUN", (-6, 9, 3.4), (0, 0, 0), 4.5, (1, .55, .26), 1.2); light("AREA", (-2.6, -3.4, 3.6), (0, .6, 1.6), 170, (.70, .74, 1), 1.2); light("AREA", (2.6, -2.2, 2.2), (0, .5, 1.5), 60, (1, .60, .34), .8)
    for o in lights(): o.visible_glossy = False  # no lamps mirrored in the glaze
    if there: moving(bandaged, [{**STAND, "head": (4, 0, 0)}, {**STAND, "head": (0, 0, 0)}], [0, D]).move((0, .7, 0))
    A, B_ = np.array(((.0, -7.4, 1.5), (0, .7, 2.05))), np.array(((.0, -5.2, 1.5), (0, .7, 1.85))); at = lambda t: tuple(map(tuple, A + (B_ - A) * t)); cam(D, at(t0), at(t1), 40, (0, .6, 1.5), 6)


def s21a(D): last(D, 0, .5, True)
def s21b(D): last(D, .5, 1, False)


# builder and video frames per rendered key; cuts.py says when each shot starts
SHOTS = {
    "01a": (s01a, 4), "01b": (s01b, 4), "02a": (s02a, 5), "02b": (s02b, 5), "02c": (s02c, 6), "03a": (s03a, 6), "03b": (s03b, 4), "04a": (s04a, 3), "04b": (s04b, 5), "05a": (s05a, 5), "05b": (s05b, 4),
    "06a": (s06a, 5), "06b": (s06b, 5), "06c": (s06c, 1), "06d": (s06d, 5), "07a": (s07a, 2), "07b": (s07b, 3), "08": (s08, 4), "09a": (s09a, 3), "09b": (s09b, 5), "09c": (s09c, 5), "10": (s10, 5),
    "11a": (s11a, 2), "11b": (s11b, 6), "11c": (s11c, 6), "11d": (s11d, 6), "12a": (s12a, 5), "12b": (s12b, 5), "13a": (s13a, 5), "13b": (s13b, 2), "14a": (s14a, 5), "14b": (s14b, 5),
    "15a": (s15a, 5), "15b": (s15b, 5), "16a": (s16a, 2), "16b": (s16b, 2), "17": (s17, 3), "18a": (s18a, 6), "18b": (s18b, 6), "18c": (s18c, 5), "18d": (s18d, 5), "19a": (s19a, 5),
    "19b": (s19b, 5), "20": (s20, 5), "21a": (s21a, 5), "21b": (s21b, 5),
}


def plan():
    """[(id, first video frame, end frame, builder, step)]"""
    from cuts import cuts
    return [(sid, a, b, *SHOTS[sid]) for sid, a, b in cuts()]


if __name__ == "__main__":  # cuts and the number of pictures to render
    P = plan(); assert all(b - a >= 20 for _, a, b, _, _ in P), "a shot is shorter than two thirds of a second"
    for s, a, b, _, st in P: print(s, f"{a / 30:6.2f} {(b - a) / 30:.2f}s", len(range(0, b - a + st - 1, st)))
    print("keys", sum(len(range(0, b - a + st - 1, st)) for _, a, b, _, st in P), "of", P[-1][2], "frames")
