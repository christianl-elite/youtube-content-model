"""Builds posed human bodies from the CC0 MakeHuman data in the npm package ara3d-data (data files only, no code is run)."""
import gzip, json, os, struct
import numpy as np

A = os.environ.get("HUMAN_DATA", "/tmp/mh/ara3d-data/package/assets")


def pack(name):
    b = gzip.open(f"{A}/{name}.pack").read()
    n = struct.unpack("<I", b[4:8])[0]
    head, body = json.loads(b[8:8 + n]), b[8 + n:]
    return head["meta"], {a["name"]: np.frombuffer(body, a["type"].replace("Array", "").lower().replace("float32", "f4"), a["length"], a["offset"]) for a in head["arrays"]}


def target(name):
    """Sparse offsets for one body shape: indexes and coordinates are both stored as 16-bit steps from the previous one."""
    meta, a = pack("web/targets/" + name)
    out = {}
    for key, (start, count, scale) in meta["targets"].items():
        s = slice(start, start + count)
        xyz = [np.cumsum(a[c + "lo"][s].astype(np.uint16) | a[c + "hi"][s].astype(np.uint16) << 8, dtype=np.uint16).astype(np.int16) * scale for c in "xyz"]
        out[key] = (np.cumsum(a["idx"][s], dtype=np.uint16).astype(int), np.stack(xyz, 1))
    return out


META, BASE = pack("base")
SKIN = np.zeros((META["vertexCount"], len(META["bones"])), "f4")
SKIN[np.repeat(np.arange(META["vertexCount"]), np.diff(BASE["wOff"])), BASE["wBone"]] = BASE["wVal"]
BONES = {b["name"]: i for i, b in enumerate(META["bones"])}
MAN = {"macrodetails_caucasian-male-young": .75, "macrodetails_asian-male-young": 0, "macrodetails_african-male-young": .25}


def shape(targets):
    """Base mesh plus weighted targets. An 'expression' key like 'x:mouth-open' reads the expression file."""
    v = BASE["positions"].reshape(-1, 3).astype(float).copy()
    for name, w in targets.items():
        if name.startswith("x:"):
            i, d = _expr()["expression/units/caucasian/" + name[2:]]
        else:
            i, d = next(iter(target(name).values()))
        np.add.at(v, i, d * w)
    return v


def _expr(cache={}):
    return cache or cache.update(target("expression-units")) or cache


def rot(rx, ry, rz):
    x, y, z = np.radians([rx, ry, rz])
    cx, sx, cy, sy, cz, sz = np.cos(x), np.sin(x), np.cos(y), np.sin(y), np.cos(z), np.sin(z)
    return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])


def matrices(v, pose):
    """Bone matrices. Pose angles are degrees about the body's own axes: x to its left, y up, z forward."""
    joint = {k: v[i].mean(0) for k, i in META["joints"].items()}
    M = {}

    def solve(name):
        if name not in M:
            b = META["bones"][BONES[name]]
            up = solve(b["parent"]) if b.get("parent") else np.eye(4)
            m = np.eye(4)
            if name in pose:
                h, r = joint[b["head"]], pose[name] if np.shape(pose[name]) == (3, 3) else rot(*pose[name])
                m[:3, :3], m[:3, 3] = r, h - r @ h
            M[name] = up @ m
        return M[name]
    mats = np.stack([solve(b["name"]) for b in META["bones"]])
    tips = {b["name"]: ((mats[i] @ np.r_[joint[b["head"]], 1])[:3], (mats[i] @ np.r_[joint[b["tail"]], 1])[:3]) for i, b in enumerate(META["bones"])}
    return mats, tips


def about(axis, deg):
    x, y, z = np.array(axis, float) / np.linalg.norm(axis)
    k, a = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]]), np.radians(deg)
    return np.eye(3) + np.sin(a) * k + (1 - np.cos(a)) * k @ k


def curl(v, side, degs, thumb=(0, 0, 0), wrist=None):
    """Closes the hand. degs is one bend per finger joint, for every finger or as four rows."""
    J = {k: v[i].mean(0) for k, i in META["joints"].items()}
    at = lambda n: J[f"{n}.{side}____head"]
    across = at("finger5-1") - at("finger2-1")
    degs, out = np.broadcast_to(degs, (4, 3)), {}
    for i, f in enumerate("2345"):
        for k in range(3):
            out[f"finger{f}-{k + 1}.{side}"] = about(across, (1 if side == "L" else -1) * degs[i][k])
    along = at("finger3-1") - at("wrist")
    for k in range(3):
        out[f"finger1-{k + 1}.{side}"] = about(along, (1 if side == "L" else -1) * thumb[k])
    if wrist:
        out[f"wrist.{side}"] = rot(*wrist)
    return out


def skin(v, w, mats):
    m = np.einsum("vb,bij->vij", w, mats)
    return np.einsum("vij,vj->vi", m[:, :3, :3], v) + m[:, :3, 3]


def fit(name, v):
    """A garment, eye or hair mesh fitted to the unposed body, with its bone weights."""
    meta, a = pack("proxies/" + name)
    refs, wt = a["refs"].reshape(-1, 3), a["weights"].reshape(-1, 3)
    s = np.array([abs(v[p, i] - v[q, i]) / d for i, (p, q, d) in enumerate(meta["scale"])])
    p = np.einsum("vk,vkj->vj", wt, v[refs]) + a["offsets"].reshape(-1, 3) * s
    w = np.einsum("vk,vkb->vb", wt, SKIN[refs]).clip(0)
    return p, w / w.sum(1, keepdims=True), a


def reach(v, pose, side, goal, bend=(0, -.3, -1), tip="wrist"):
    """Turns the upper and lower arm so the wrist lands on goal (body units, decimetres), elbow toward bend."""
    from scipy.optimize import minimize
    u, l = f"upperarm01.{side}", f"lowerarm01.{side}"
    goal, bend = np.array(goal, float), np.array(bend, float) / np.linalg.norm(bend)

    def cost(q):
        _, t = matrices(v, {**pose, u: q[:3], l: q[3:]})
        return ((t[tip + "." + side][0] - goal) ** 2).sum() - .12 * t[l][0] @ bend + 2e-5 * (q ** 2).sum()
    s = 1 if side == "L" else -1
    best = min((minimize(cost, x0, method="Powell", options={"maxiter": 12}) for x0 in ([-40, 0, -30 * s, -40, -40 * s, 0], [-80, 0, 0, -60, 0, 0])), key=lambda r: r.fun)
    return {**pose, u: best.x[:3], l: best.x[3:]}


if __name__ == "__main__":  # self-check: a wrong target decode or arm solver shows up here before it shows up in a render
    v = shape(MAN)
    assert 16 < np.ptp(v[np.unique(BASE["faceVerts"]), 1]) < 19, "the body should be 1.6 to 1.9 m tall"
    assert abs(v[:, 0].max() + v[:, 0].min()) < .1, "the body should be symmetrical"
    goal = (1.2, 4.0, 3.5)
    _, tips = matrices(v, reach(v, {}, "L", goal))
    assert np.linalg.norm(tips["wrist.L"][0] - goal) < .3, "the wrist should reach its goal"
    print("body data ok")
