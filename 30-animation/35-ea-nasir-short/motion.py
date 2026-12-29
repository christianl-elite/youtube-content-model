"""Movement helpers on top of the cover scenes: keyframes, camera moves and figures that change pose.

One Blender frame is one rendered key picture (STEP video frames), so Cycles' vector pass gives the exact movement
between neighbouring keys and tween.py can place the pictures in between.
"""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parents[1] / "34-ancient-history-covers"))
import covers as C
from covers import *
import stage

FPS, STEP = 30, [5]


def frame(t):
    return t * FPS / STEP[0]


def linear(o):
    for layer in o.animation_data.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for c in bag.fcurves:
                    for k in c.keyframe_points: k.interpolation = "LINEAR"


def key(o, path, steps, smooth=False):
    """steps is [(seconds, value), ...]"""
    for t, v in steps:
        setattr(o, path, v); o.keyframe_insert(path, frame=frame(t))
    if not smooth: linear(o)


def cam(D, a, b, lens=50, dof=None, fstop=2.8, lens2=None):
    """Camera gliding at constant speed from a to b, each (position, look-at point)."""
    c = camera(a[0], a[1], lens, dof or a[1], fstop)
    old = [o for o in bpy.context.scene.objects if o.type == "CAMERA" and o != c]
    for o in old: bpy.data.objects.remove(o)
    n = max(2, int(frame(D)) + 2)
    for i in range(n):
        s = i / (n - 1); p, q = Vector(a[0]).lerp(Vector(b[0]), s), Vector(a[1]).lerp(Vector(b[1]), s)
        c.location, c.rotation_mode = p, "QUATERNION"; c.rotation_quaternion = (q - p).to_track_quat("-Z", "Y")
        c.data.dof.focus_distance = ((Vector(dof) if dof else q) - p).length
        for o, k in ((c, "location"), (c, "rotation_quaternion"), (c.data, "dof.focus_distance")): o.keyframe_insert(k, frame=frame(D * s))
    if lens2:
        key(c.data, "lens", [(0, lens), (D, lens2)])
    linear(c)
    return c


def lights():
    return [o for o in bpy.context.scene.objects if o.type == "LIGHT"]


def moving(build, poses, times, bone="head"):
    """A figure that passes through poses at times. build(pose) makes the figure; hair follows one bone rigidly."""
    figs = []
    for p in poses:
        state = stage.RNG.bit_generator.state
        figs.append(build(p))
        if p is not poses[-1]: stage.RNG.bit_generator.state = state
    f, last = figs[0], {}
    I = H.BONES[bone]; A = B4(f.mats[I], f.frame)
    for k, g in enumerate(figs[1:], 1):
        M = B4(g.mats[I], g.frame) @ np.linalg.inv(A)
        for o, q in zip(f.objs, g.objs):
            if o.type == "MESH" and len(o.data.vertices) == len(q.data.vertices):
                if not o.data.shape_keys: o.shape_key_add(name="base")
                s = o.shape_key_add(name=f"p{k}"); co = np.zeros(len(o.data.vertices) * 3, "f4"); q.data.vertices.foreach_get("co", co); s.data.foreach_set("co", co)
                s.slider_max = 1; steps = [(t, float(i == k)) for i, t in enumerate(times)]
                for t, v in steps: s.value = v; s.keyframe_insert("value", frame=frame(t))
                [setattr(z, "interpolation", "LINEAR") for l in o.data.shape_keys.animation_data.action.layers for st in l.strips for b in st.channelbags for c in b.fcurves for z in c.keyframe_points]
            elif o.type != "MESH":
                m = Matrix(M.tolist()); was = last.get(o.name, Matrix.Identity(4)); last[o.name] = m; p = Vector(f.at(bone)); a, b = was.to_quaternion(), m.to_quaternion()
                if k == 1: key_matrix(o, times[0], was)
                for j in range(1, 7):  # turn about the joint, not about the floor, or hair drifts off the head between two poses
                    q = a.slerp(b, j / 6); key_matrix(o, times[k - 1] + (times[k] - times[k - 1]) * j / 6, Matrix.Translation((was @ p).lerp(m @ p, j / 6) - q @ p) @ q.to_matrix().to_4x4())
                linear(o)
        for q in g.objs: bpy.data.objects.remove(q)
    return f


def key_matrix(o, t, m):
    o.rotation_mode = "QUATERNION"; o.location, o.rotation_quaternion = m.to_translation(), m.to_quaternion()
    for p in ("location", "rotation_quaternion"): o.keyframe_insert(p, frame=frame(t))


def B4(m, fr):
    """A bone matrix from body units to Blender metres."""
    h, s = fr; P = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, h], [0, 0, 0, 1]], float); S = np.diag([s, s, s, 1])
    X = S @ P
    return X @ m @ np.linalg.inv(X)
