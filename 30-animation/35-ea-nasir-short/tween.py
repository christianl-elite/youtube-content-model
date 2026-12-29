"""Places pictures between two rendered keys. Each pixel is moved along its real 3D movement (Cycles vector pass), from both sides."""
import cv2, numpy as np, OpenEXR


def load(base):
    c = {}
    for p in OpenEXR.File(base + ".m.exr").parts: c.update({n.split(".", 1)[1]: x.pixels for n, x in p.channels.items()})
    im = cv2.imread(base + ".png", cv2.IMREAD_UNCHANGED).astype("f4") / 65535
    c = {n: cv2.medianBlur(q, 3) for n, q in c.items() if q.ndim == 2}
    back, ahead = np.dstack([c["Vector.X"], -c["Vector.Y"]]), np.dstack([-c["Vector.Z"], c["Vector.W"]])
    return im, *grow(c["Depth.Z"], back, ahead)


def grow(z, *flows, reach=6):
    """Soft edge pixels follow the nearer thing: each pixel takes depth and movement from its closest-to-camera neighbour."""
    z, *flows = [np.pad(q, [(reach, reach)] * 2 + [(0, 0)] * (q.ndim - 2), "edge") for q in (z, *flows)]  # np.roll wraps, so keep the wrap out of the picture
    for _ in range(reach):  # wide enough for edges that are out of focus
        near, out = z.copy(), [f.copy() for f in flows]
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            q = np.roll(z, (dy, dx), (0, 1)); m = q < near * .97; near[m] = q[m]
            for o, f in zip(out, flows): o[m] = np.roll(f, (dy, dx), (0, 1))[m]
        z, flows = near, out
    return tuple(q[reach:-reach, reach:-reach] for q in (z, *flows))


def pull(im, z, flow, s):
    """The key as it looks after a share s of its movement, plus where that is known."""
    h, w = z.shape; y, x = np.mgrid[0:h, 0:w].astype("f4")
    order = np.argsort(-z, axis=None, kind="stable")  # far first, so near pixels win
    f = (flow * s).reshape(-1, 2)[order]; tx, ty = x.ravel()[order] + f[:, 0], y.ravel()[order] + f[:, 1]
    out, near = np.zeros((h, w, 2), "f4"), np.full((h, w), np.inf, "f4"); zz = z.ravel()[order]
    for dx, dy in ((1, 1), (0, 1), (1, 0), (0, 0)):
        a, b = np.floor(tx).astype(int) + dx, np.floor(ty).astype(int) + dy
        ok = (a >= 0) & (a < w) & (b >= 0) & (b < h)
        t_near, t_out = np.full((h, w), np.inf, "f4"), np.zeros((h, w, 2), "f4")
        t_near[b[ok], a[ok]] = zz[ok]; t_out[b[ok], a[ok]] = f[ok]
        m = t_near < near * .995; near[m] = t_near[m]; out[m] = t_out[m]
    known = np.isfinite(near)
    if not known.all():
        k = known.astype("f4")[..., None]; b = cv2.blur(out * k, (31, 31)) / np.maximum(cv2.blur(k, (31, 31)), 1e-3)[..., None]
        out = np.where(known[..., None], out, b)
    r = cv2.remap(im, x - out[..., 0], y - out[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return r, np.where(known, near, 1e9)


def between(A, B, s):
    if s <= 0: return A[0]
    if s >= 1: return B[0]
    a, za = pull(A[0], A[1], A[3], s); b, zb = pull(B[0], B[1], B[2], 1 - s)
    # where one side shows something clearly behind the other, or nothing, trust the nearer one
    wa, wb = (1 - s) * (za < zb * 1.03 + .02), s * (zb < za * 1.03 + .02)
    wa, wb = [cv2.GaussianBlur(q.astype("f4"), (0, 0), .8) + 1e-4 for q in (wa, wb)]
    return ((a * wa[..., None] + b * wb[..., None]) / (wa + wb)[..., None]).clip(0, 1)
