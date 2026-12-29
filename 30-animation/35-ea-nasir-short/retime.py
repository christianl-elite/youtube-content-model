"""python retime.py CLIPS OUT: fits finished clips to a new voice. Pictures between two video frames are made by moving the nearest one along the measured motion."""
import pathlib, subprocess, sys
from multiprocessing import Pool
import cv2, numpy as np
from cuts import cuts, rendered_length, KEEP


def places(sid, n):
    """where in the rendered clip each of the n new frames sits"""
    old, k = rendered_length[sid] - 1, KEEP.get(sid, 0)
    if not k: return np.linspace(0, old, n)
    u = np.arange(n - k) / (n - k); rest = old - k + 1; mean = rest / (n - k); q = (1 - .55 * mean) / (.45 * mean) - 1  # full speed at first, settling to about half the average
    v = .55 * mean + (1 - .55 * mean) * (1 - u) ** q; return np.r_[np.arange(k), k - 1 + np.cumsum(v) * rest / v.sum()]


def shift(a, b, s):
    """the picture a share s of the way from a to b"""
    if s > .5: a, b, s = b, a, 1 - s
    if s < .01: return a
    g = [cv2.cvtColor(q, cv2.COLOR_BGR2GRAY) for q in (a, b)]; f = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM).calc(g[0], g[1], None)
    y, x = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype("f4"); at = lambda q, k: cv2.remap(q, x - f[..., 0] * k, y - f[..., 1] * k, cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    m = at(a, s); light = cv2.GaussianBlur(at(b, s - 1).astype("f4") - m, (0, 0), 12)  # lamps fade between two frames too
    return (m + light * s).round().clip(0, 255).astype("u1")


def fit(job):
    cv2.setNumThreads(1); src, out, sid, n = job; r = cv2.VideoCapture(f"{src}/{sid}.mp4"); F = []
    while (q := r.read())[0]: F.append(q[1])
    assert len(F) == rendered_length[sid], f"{sid} has {len(F)} frames"
    h, w = F[0].shape[:2]; tmp = f"{out}/{sid}.part.mp4"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "8", "-preset", "fast", "-pix_fmt", "yuv444p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "scale=out_color_matrix=bt709", tmp], stdin=subprocess.PIPE)
    P = places(sid, n); assert len(P) == n and abs(P[-1] - len(F) + 1) < .01 and 0 < np.diff(P).min() and np.diff(P).max() < 1.2, f"{sid} would jump"
    for p in P: i = min(int(p), len(F) - 2); ff.stdin.write(shift(F[i], F[i + 1], float(p - i)).tobytes())
    ff.stdin.close(); assert ff.wait() == 0; pathlib.Path(tmp).replace(f"{out}/{sid}.mp4"); return f"{sid} {len(F)} -> {n}"


if __name__ == "__main__":
    src, out = sys.argv[1:3]; pathlib.Path(out).mkdir(parents=True, exist_ok=True)
    with Pool(4) as pool:
        for m in pool.imap(fit, [(src, out, s, b - a) for s, a, b in cuts() if not sys.argv[3:] or s in sys.argv[3:]]): print(m, flush=True)
