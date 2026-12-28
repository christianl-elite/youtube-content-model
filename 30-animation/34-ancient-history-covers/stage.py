"""Blender helpers for the covers: figures, clay, bronze, brick, water, hair, light and rendering."""
import math
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import human as H

RNG = np.random.default_rng(3)


def reset():
    global RNG
    RNG = np.random.default_rng(3)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.use_denoising, s.cycles.adaptive_threshold = True, .03
    s.cycles.max_bounces, s.cycles.transparent_max_bounces = 6, 24
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    s.world = bpy.data.worlds.new("w")
    return s


# ---------- materials ----------
def mat(name, color, rough=.7, metal=0, bump=0, scale=40, vary=.25, sss=0, tex=None, alpha=False, tint=None, coat=0, dirt=None, stretch=(1, 1, 1), emit=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = rough, metal
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Subsurface Weight"].default_value = sss
    b.inputs["Subsurface Radius"].default_value, b.inputs["Subsurface Scale"].default_value = (1, .35, .2), .012
    co = n.new("ShaderNodeTexCoord")
    mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = stretch
    l.new(co.outputs["Object"], mp.inputs[0])
    noise = n.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value = scale, 9
    l.new(mp.outputs[0], noise.inputs["Vector"])
    big = n.new("ShaderNodeTexNoise"); big.inputs["Scale"].default_value, big.inputs["Detail"].default_value = scale / 9, 6
    l.new(mp.outputs[0], big.inputs["Vector"])
    if tex:
        t = n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(tex, check_existing=True)
        out = t.outputs["Color"]
        if tint:
            x = n.new("ShaderNodeMix"); x.data_type, x.blend_type = "RGBA", "MULTIPLY"; x.inputs[0].default_value = 1
            l.new(out, x.inputs[6]); x.inputs[7].default_value = (*tint, 1); out = x.outputs[2]
        if alpha:
            l.new(t.outputs["Alpha"], b.inputs["Alpha"])
    else:
        r = n.new("ShaderNodeValToRGB"); c = np.array(color)
        r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .3, .7
        r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (*(c * (1 - vary)), 1), (*np.minimum(c * (1 + vary), 1), 1)
        l.new(big.outputs["Fac"], r.inputs[0]); out = r.outputs[0]
    if dirt:  # a second color gathers in hollows: patina, soot, dust
        g = n.new("ShaderNodeNewGeometry"); r = n.new("ShaderNodeValToRGB"); mul = n.new("ShaderNodeMath"); mul.operation = "MULTIPLY_ADD"
        l.new(g.outputs["Pointiness"], mul.inputs[0]); mul.inputs[1].default_value = -dirt[2]
        add = n.new("ShaderNodeMath"); soft = n.new("ShaderNodeMath"); soft.operation = "MULTIPLY"; soft.inputs[1].default_value = .5; l.new(big.outputs["Fac"], soft.inputs[0]); l.new(soft.outputs[0], add.inputs[0]); add.inputs[1].default_value = dirt[2] * .5 + dirt[1] + .25
        l.new(add.outputs[0], mul.inputs[2]); l.new(mul.outputs[0], r.inputs[0])
        r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .5, .62
        x = n.new("ShaderNodeMix"); x.data_type = "RGBA"; l.new(r.outputs[0], x.inputs[0]); l.new(out, x.inputs[6]); x.inputs[7].default_value = (*dirt[0], 1); out = x.outputs[2]
        for sock, v in (("Metallic", metal * .1), ("Roughness", .85)):
            f = n.new("ShaderNodeMix"); l.new(r.outputs[0], f.inputs[0]); f.inputs[2].default_value, f.inputs[3].default_value = b.inputs[sock].default_value, v; l.new(f.outputs[0], b.inputs[sock])
    l.new(out, b.inputs["Base Color"])
    if bump:
        bp = n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = min(bump, 1), .01
        l.new(noise.outputs["Fac"], bp.inputs["Height"]); l.new(bp.outputs[0], b.inputs["Normal"])
    if emit:
        l.new(out, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    return m


def cloth(name, color, scale=1):
    """Woven cloth: fine crossed threads over soft, uneven dye."""
    m = mat(name, color, .92, vary=.18, scale=60)
    n, l = m.node_tree.nodes, m.node_tree.links
    co = n.new("ShaderNodeTexCoord"); w = []
    for d in "XZ":
        t = n.new("ShaderNodeTexWave"); t.bands_direction = d; t.inputs["Scale"].default_value, t.inputs["Distortion"].default_value, t.inputs["Detail"].default_value = 110 * scale, 1.5, 2
        l.new(co.outputs["Object"], t.inputs["Vector"]); w.append(t)
    a = n.new("ShaderNodeMath"); l.new(w[0].outputs["Fac"], a.inputs[0]); l.new(w[1].outputs["Fac"], a.inputs[1])
    bp = n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = .35, .002
    l.new(a.outputs[0], bp.inputs["Height"]); b = n["Principled BSDF"]; l.new(bp.outputs[0], b.inputs["Normal"])
    b.inputs["Sheen Weight"].default_value = .15
    return m


def bronze(patina=.0):
    return mat("bronze", (.36, .185, .07), .40, 1, bump=.2, scale=70, vary=.35, dirt=((.09, .22, .18), -.03 + patina, 1.6))


def clay():
    return mat("clay", (.50, .33, .19), .88, bump=.35, scale=55, vary=.16, dirt=((.13, .075, .04), .0, 2.2))


# ---------- meshes ----------
def mesh(name, verts, faces, m=None, smooth=True, uv=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, v)) for v in verts], [], [list(map(int, f)) for f in faces])
    if uv is not None:
        me.uv_layers.new().data.foreach_set("uv", np.asarray(uv, "f4").ravel())
    me.polygons.foreach_set("use_smooth", [smooth] * len(me.polygons))
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    if m:
        me.materials.append(m)
    return o


def subdiv(o, levels=1):
    x = o.modifiers.new("s", "SUBSURF"); x.levels = x.render_levels = levels
    return o


def box(size, at, m, bevel=.02, seg=3):
    x, y, z = np.array(size) / 2
    v = [(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    o = mesh("box", v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, False)
    o.location = at
    if bevel:
        b = o.modifiers.new("b", "BEVEL"); b.width, b.segments = bevel, seg
    return o


def ground(size, m, height=0, freq=1.5, n=260, at=(0, 0, 0), ripple=0):
    from mathutils import noise
    g = np.linspace(-size / 2, size / 2, n)
    v = [(x, y, height * noise.fractal(Vector((x * freq, y * freq, 1.3)), 1, 2, 5) + ripple * math.sin(14 * y + 3 * noise.noise(Vector((x, y, 0))))) for y in g for x in g]
    f = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(n - 1) for j in range(n - 1)]
    o = mesh("ground", v, f, m); o.location = at
    return o


def path_tube(points, r, m, cyclic=False):
    c = bpy.data.curves.new("tube", "CURVE"); c.dimensions, c.bevel_depth, c.bevel_resolution = "3D", r, 4
    s = c.splines.new("NURBS"); s.points.add(len(points) - 1); s.use_endpoint_u, s.use_cyclic_u, s.order_u = True, cyclic, 4
    for p, q in zip(s.points, points):
        p.co = (*q, 1)
    o = bpy.data.objects.new("tube", c); c.materials.append(m)
    bpy.context.scene.collection.objects.link(o)
    return o


# ---------- cuneiform tablet ----------
def cuneiform(w, h, rows, seed=5):
    """Height map of pressed wedges, 0 at the surface and 1 at the deepest point."""
    r, z, u = np.random.default_rng(seed), np.zeros((h, w)), h / rows
    yy, xx = np.mgrid[0:h, 0:w]

    def wedge(x, y, a, size):
        x0, x1, y0, y1 = [int(max(0, q)) for q in (x - size * 1.7, x + size * 1.7, y - size * 1.7, y + size * 1.7)]
        dx, dy = xx[y0:y1, x0:x1] - x, yy[y0:y1, x0:x1] - y
        p, q = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
        t = np.clip(p / (size * 1.5), 0, 1)
        width = size * (.40 * (1 - t) ** 2.2 + .055)
        d = np.clip(1 - np.abs(q) / width, 0, 1) * (1 - t * .75) * (p > 0) * (p < size * 1.5)
        z[y0:y1, x0:x1] = np.maximum(z[y0:y1, x0:x1], d)
    for row in range(rows):
        y = (row + .5) * u
        z[int(row * u)] = np.maximum(z[int(row * u)], .35)
        x = w * .05 + r.uniform(0, u * .2)
        while x < w * .93:
            k = r.integers(0, 5)
            if k == 0:
                [wedge(x + i * u * .2, y - u * .33, math.pi / 2, u * .42) for i in range(r.integers(1, 4))]; x += u * .75
            elif k == 1:
                [wedge(x, y - u * .22 + i * u * .2, 0, u * .4) for i in range(r.integers(1, 4))]; x += u * .72
            elif k == 2:
                wedge(x + u * .2, y - u * .05, math.radians(35), u * .3); wedge(x + u * .2, y + .05 * u, math.radians(-35), u * .3); x += u * .62
            elif k == 3:
                wedge(x, y, 0, u * .5); wedge(x + u * .35, y - u * .34, math.pi / 2, u * .45); x += u * .85
            else:
                wedge(x, y - u * .3, math.radians(50), u * .4); wedge(x + u * .2, y - u * .33, math.pi / 2, u * .44); wedge(x + .42 * u, y - u * .33, math.pi / 2, u * .44); x += u * .85
    return z


def tablet(w=1, h=2.0, t=.4, rows=17, m=None, res=520, crack=True, seed=5):
    """A pillow-shaped clay tablet standing on z=0, written side toward -Y."""
    from mathutils import noise
    nx, nz = res, int(res * h / w)
    z = cuneiform(nx, nz, rows, seed)
    k = np.array([.25, .5, .25])
    z = np.apply_along_axis(np.convolve, 0, np.apply_along_axis(np.convolve, 1, z, k, "same"), k, "same")
    u, v = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(-1, 1, nz))
    edge = (1 - np.abs(u) ** 7) ** .42 * (1 - np.abs(v) ** 11) ** .42
    wob = np.array([[noise.fractal(Vector((a * 1.6, b * 2.6, seed)), 1, 2, 5) for a in u[0]] for b in v[::4, 0]]).repeat(4, 0)[:nz]
    depth = edge * (t / 2) + wob * w * .012 - z * w * .017 * (edge > .55)
    if crack:
        line = .52 - .5 * v + .10 * np.sin(v * 9) + .05 * np.sin(v * 31) + wob * .12
        depth -= np.clip(1 - np.abs(u - line) / .012, 0, 1) * w * .035 * (v < .35)
        chip = np.hypot((u - 1.0) * 1.0, (v - .93) * 2) + wob * .3
        depth -= np.clip(.42 - chip, 0, 1) * t * .9
    x, y = u * w / 2 * (1 + .015 * np.cos(v * 2)), -v * h / 2 + h / 2
    front = np.stack([x, -depth, y], -1).reshape(-1, 3)
    back = np.stack([x, edge * t / 2, y], -1).reshape(-1, 3)
    i = np.arange(nx * nz).reshape(nz, nx)
    q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    return mesh("tablet", np.r_[front, back], np.r_[q, q[:, ::-1] + nx * nz], m or clay())


# ---------- people ----------
BASE = H.shape({})
FRAME = [8.17, .1]  # floor height and scale of the figure being built, so every figure stands 1.70 m tall


def B(p):
    """Body units (y up, facing z) to Blender metres (z up, facing -y)."""
    return np.stack([p[:, 0], -p[:, 2], p[:, 1] + FRAME[0]], 1) * FRAME[1]



OLIVE = (.82, .66, .54)


def nostrils(f):
    """Faces inside the nose: they poke through its wings on strong faces, and an open hole reads as a nostril anyway."""
    c = BASE[f].mean(1); near = np.where((abs(c[:, 0]) < .45) & (abs(c[:, 1] - 6.9) < .35) & (c[:, 2] > .8))[0]
    tree = BVHTree.FromPolygons([Vector(q) for q in BASE], [tuple(map(int, q)) for q in f])
    out = np.zeros(len(f), bool)
    for i in near:
        n = np.cross(BASE[f[i, 2]] - BASE[f[i, 0]], BASE[f[i, 3]] - BASE[f[i, 1]]); n /= np.linalg.norm(n)
        out[i] = all(tree.ray_cast(Vector(c[i] + n * .004), Vector(d), 2)[0] for d in ((0, 0, 1), (.7, 0, .7), (-.7, 0, .7), (0, .5, .8), (0, -.5, .8)))
    return out


class Figure:
    """A posed body. parts are garment or hair names from the data; mats gives each a material."""

    def __init__(self, targets, pose, parts=(), skin="middleage_caucasian_male", body=None, eyes="brown", tint=OLIVE, level=1, reach=(), keep=False, cover=None, relax=0):
        v = H.shape(targets)
        used = np.unique(H.BASE["faceVerts"]); FRAME[0] = -v[used, 1].min(); FRAME[1] = 1.70 / np.ptp(v[used, 1])
        sh = [q[H.META["joints"]["upperarm01.L____head"]].mean(0) for q in (BASE, v)]
        for side, goal, *rest in reach:  # goals are given for the plain base body
            m = np.array([1 if side == "L" else -1, 1, 1])
            pose = H.reach(v, pose, side, (np.array(goal) * m - sh[0]) * 1.1 * m + sh[1] * m, *rest)
        self.frame = tuple(FRAME)
        self.mats, self.tips = H.matrices(v, pose)
        p = B(H.skin(v, H.SKIN, self.mats))
        self.p, self.v, self.objs = p, v, []
        hide = np.zeros(len(p), bool)
        built = {}
        for name, m in dict(parts).items():
            q, w, a = H.fit(name, v)
            built[name] = (B(H.skin(q, w, self.mats)), a, m)
            if not keep and name.startswith("outfit"):
                hide[a["deleteVerts"]] = True
        f, fu = H.BASE["faceVerts"].reshape(-1, 4), H.BASE["faceUVs"].reshape(-1, 4)
        if cover:
            hide |= cover(*BASE.T)
        inner = nostrils(f)
        ok = ~hide[f].all(1) & ~inner
        self.faces = f[~inner]
        sk = body or mat("skin", (1, 1, 1), .5, sss=.12, bump=.1, scale=420, tex=f"{H.A}/textures/skin_{skin}.jpg", tint=tint)
        self.body = subdiv(mesh("body", p, f[ok], sk, uv=H.BASE["uvs"].reshape(-1, 2)[fu[ok]]), level)
        self.objs.append(self.body)
        em = body or mat("eye", (1, 1, 1), .06, tex=f"{H.A}/textures/eyes_{eyes}.png", alpha=True)
        if not body:
            built["eyes_high-poly"] = (*[B(H.skin(*H.fit("eyes_high-poly", v)[:2], self.mats))], H.fit("eyes_high-poly", v)[2], em)
        for name, (q, a, m) in built.items():
            idx = np.split(a["faceVerts"], np.cumsum(a["faceSizes"])[:-1].astype(int))
            uv = a["uvs"].reshape(-1, 2)[a["faceUVs"]]
            o = mesh(name, q, idx, m, uv=uv)
            if name.startswith("outfit"):
                if relax:
                    x = o.modifiers.new("r", "SMOOTH"); x.factor, x.iterations = .5, relax
                    x = o.modifiers.new("d", "DISPLACE"); x.strength, x.mid_level = .012, 0
                x = o.modifiers.new("t", "SOLIDIFY"); x.thickness = .004; subdiv(o, 2)
            self.objs.append(o)
        self.normals = np.array([n.vector for n in self.body.data.vertex_normals]) if hide.sum() == 0 else None

    def move(self, at=(0, 0, 0), turn=0, scale=1, tilt=(0, 0)):
        e = bpy.data.objects.new("root", None); bpy.context.scene.collection.objects.link(e)
        for o in self.objs:
            o.parent = e
        e.location, e.rotation_euler, e.scale = at, (tilt[0], tilt[1], turn), (scale,) * 3
        self.root = e
        return self

    def bvh(self):
        return BVHTree.FromPolygons([Vector(q) for q in self.p], [tuple(map(int, f)) for f in self.faces])

    def w(self, bone, end=0):
        """Where a joint ends up after move()."""
        bpy.context.view_layer.update()
        return self.root.matrix_world @ Vector(self.at(bone, end))

    def at(self, bone, end=0):
        q = self.tips[bone][end]; FRAME[:] = self.frame
        return B(np.array([q]))[0]

    def scalp(self, count, where):
        """Random surface points with normals, chosen by where(x, y, z) in unposed head units (decimetres)."""
        v, f = BASE, self.faces
        c = v[f].mean(1)
        f = f[where(c[:, 0], c[:, 1], c[:, 2])]
        t = np.r_[f[:, [0, 1, 2]], f[:, [0, 2, 3]]]
        e1, e2 = self.p[t[:, 1]] - self.p[t[:, 0]], self.p[t[:, 2]] - self.p[t[:, 0]]
        n = np.cross(e1, e2); area = np.linalg.norm(n, axis=1) + 1e-12
        k = RNG.choice(len(t), count, p=area / area.sum()); a, b = RNG.random((2, count)); s = a + b > 1; a[s], b[s] = 1 - a[s], 1 - b[s]
        return self.p[t[k, 0]] + a[:, None] * e1[k] + b[:, None] * e2[k], n[k] / area[k, None]

    def band(self, bvh, z, m, width=.03, lift=.004, tilt=(0, 0), about=(0, 0), wobble=.004, start=0, turns=1, n=140, thick=.0025, far=1.2):
        """Cloth or rope wrapped round the body at height z: rays from outside find the surface."""
        from mathutils import noise
        rows = []
        for i in range(int(n * turns) + 1):
            a = start + 6.2832 * i / n
            d = Vector((math.cos(a), math.sin(a), 0)); r = []
            for k in np.linspace(-.5, .5, 5):
                h = z + k * width + tilt[0] * d.x + tilt[1] * d.y + wobble * noise.noise(Vector((d.x * 2, d.y * 2, z * 40)))
                hit = bvh.ray_cast(Vector((about[0], about[1], h)) + d * far, -d)[0]
                r.append((hit if hit else Vector((about[0], about[1], h)) + d * .04) + d * (lift + .0012 * noise.noise(Vector((a * 3, k * 6, z * 30)))))
            rows.append(r)
        P = np.array([[tuple(q) for q in r] for r in rows])
        for _ in range(3):
            P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
        if width == 0:
            o = path_tube(P[:, 2], thick, m)
        else:
            i = np.arange(P.shape[0] * 5).reshape(-1, 5)
            o = mesh("band", P.reshape(-1, 3), np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4), m)
            x = o.modifiers.new("t", "SOLIDIFY"); x.thickness, x.offset = thick, 1; subdiv(o, 1)
        self.objs.append(o)
        return o

    def hair(self, count, where, length, m, curl=.004, gravity=.5, clump=26, radius=.00022, flow=(0, 0, -1), turns=3.5):
        """Strands grouped into curls that hang along flow."""
        p, n = self.scalp(count, where)
        ci = RNG.choice(count, max(count // clump, 1), replace=False)
        near = np.concatenate([np.argmin(((p[i:i + 2000, None] - p[ci][None]) ** 2).sum(-1), 1) for i in range(0, count, 2000)])
        K, flow = 14, np.array(flow, float)
        ph, ln = RNG.uniform(0, 6.28, len(ci)), length * RNG.uniform(.75, 1.1, len(ci))
        pts = np.zeros((count, K, 3)); cen, cp, cn = np.zeros((len(ci), K, 3)), p[ci].copy(), n[ci].copy()
        d = cn.copy()
        for k in range(K):
            cen[:, k] = cp
            d = d * (1 - gravity * .35) + flow * gravity * .35 + .06 * cn; d /= np.linalg.norm(d, axis=1, keepdims=True)
            cp = cp + d * (ln / (K - 1))[:, None]
        side = np.cross(d, [0, .3, 1]); side /= np.linalg.norm(side, axis=1, keepdims=True); up = np.cross(d, side)
        for k in range(K):
            s = k / (K - 1); a = ph + s * turns * 6.28
            c = cen[:, k] + (side * np.cos(a)[:, None] + up * np.sin(a)[:, None]) * curl * min(1, s * 3)
            pts[:, k] = c[near] + (p - p[ci][near]) * (1 - .72 * s) + RNG.normal(0, .0005, (count, 3)) * s
        cv = bpy.data.hair_curves.new("hair"); cv.add_curves([K] * count)
        cv.points.foreach_set("position", pts.astype("f4").ravel())
        cv.points.foreach_set("radius", np.tile(radius * np.linspace(1, .3, K), count).astype("f4"))
        cv.materials.append(m)
        o = bpy.data.objects.new("hair", cv); bpy.context.scene.collection.objects.link(o); self.objs.append(o)
        return o


def hair_mat(melanin=.95, red=.4):
    m = bpy.data.materials.new("hair"); m.use_nodes = True
    n = m.node_tree.nodes; n.clear()
    h, o = n.new("ShaderNodeBsdfHairPrincipled"), n.new("ShaderNodeOutputMaterial")
    h.parametrization = "MELANIN"
    h.inputs["Melanin"].default_value, h.inputs["Melanin Redness"].default_value, h.inputs["Roughness"].default_value = melanin, red, .35
    m.node_tree.links.new(h.outputs[0], o.inputs[0])
    return m


# unposed head zones, in decimetres
def BEARD(x, y, z):
    a = np.abs(x)
    side = (a > .5) & (y > 6.25) & (y < 7.0) & (z < 1.05) & (z > .38)
    front = (y > 6.12) & (y < 6.62 + .35 * a) & (z > .45)
    lip = (a < .33) & (y > 6.71) & (y < 6.80) & (z > 1.2)
    return (side | front | lip) & ~((a < .23) & (y > 6.52) & (y < 6.705) & (z > 1.2))


def SCALP(x, y, z):
    a = np.abs(x)
    return (a < .95) & ((y > 7.98 - .1 * a) | (y > 7.35) & (z < .42) | (y > 6.95) & (z < -.05)) & ~((a > .74) & (z > -.1) & (y < 7.4))


# ---------- light, camera, render ----------
def light(kind, at, to, power, color=(1, 1, 1), size=1, spread=None, angle=None):
    d = bpy.data.lights.new("l", kind); d.energy, d.color = power, color
    if kind == "AREA":
        d.size = size
        if spread: d.spread = math.radians(spread)
    if kind == "SPOT":
        d.spot_size, d.spot_blend, d.shadow_soft_size = math.radians(angle or 40), .6, size
    if kind == "SUN":
        d.angle = math.radians(size)
    o = bpy.data.objects.new("l", d); o.location = at
    o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(o)
    return o


def world(top, bottom, strength=1, horizon=.5, soft=.25):
    """A vertical color gradient, also used as soft fill light."""
    w = bpy.context.scene.world; w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    n.clear()
    o, b, g, s, r = [n.new("ShaderNode" + k) for k in ("OutputWorld", "Background", "TexCoord", "SeparateXYZ", "ValToRGB")]
    l.new(g.outputs["Generated"], s.inputs[0])
    a = n.new("ShaderNodeMath"); a.operation = "MULTIPLY_ADD"; a.inputs[1].default_value, a.inputs[2].default_value = .5, .5
    l.new(s.outputs["Z"], a.inputs[0]); l.new(a.outputs[0], r.inputs[0])
    e = r.color_ramp.elements
    e[0].position, e[1].position, e[0].color, e[1].color = horizon - soft / 2, horizon + soft / 2, (*bottom, 1), (*top, 1)
    l.new(r.outputs[0], b.inputs[0]); b.inputs[1].default_value = strength; l.new(b.outputs[0], o.inputs[0])


def haze(density, color, size=(30, 30, 12), at=(0, 5, 5), aniso=.4):
    m = bpy.data.materials.new("haze"); m.use_nodes = True
    n = m.node_tree.nodes; n.clear()
    v, o = n.new("ShaderNodeVolumePrincipled"), n.new("ShaderNodeOutputMaterial")
    v.inputs["Density"].default_value, v.inputs["Color"].default_value, v.inputs["Anisotropy"].default_value = density, (*color, 1), aniso
    m.node_tree.links.new(v.outputs[0], o.inputs["Volume"])
    return box(size, at, m, 0)


def camera(at, to, lens=50, dof=None, fstop=2.8, shift=(0, 0)):
    c = bpy.data.cameras.new("c"); c.lens, c.sensor_fit, c.sensor_width, c.sensor_height = lens, "AUTO", 36, 36
    c.shift_x, c.shift_y, c.clip_end = *shift, 1000
    o = bpy.data.objects.new("c", c); o.location = at
    o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    if dof is not None:
        c.dof.use_dof, c.dof.focus_distance, c.dof.aperture_fstop = True, (Vector(dof) - Vector(at)).length, fstop
    bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera = o
    return o


def render(path, wide, samples=64, scale=1):
    s = bpy.context.scene
    s.render.resolution_x, s.render.resolution_y = (1280, 720) if wide else (1080, 1920)
    s.render.resolution_percentage, s.cycles.samples = int(100 * scale), samples
    s.render.image_settings.file_format, s.render.image_settings.quality = "JPEG", 90
    s.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
