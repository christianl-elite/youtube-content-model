"""python clip.py KEYDIR CLIPDIR [shot...]: fills in the pictures between the keys and saves each shot as a near-lossless 30 fps clip."""
import pathlib, subprocess, sys
from multiprocessing import Pool
import cv2
from cuts import cuts
import tween

cv2.utils.logging.setLogLevel(2)  # a missing drawn picture is normal here


def part(job):
    base, step, k, frames = job; A = tween.load(f"{base}-{k:03d}"); B = tween.load(f"{base}-{k + step:03d}") if any(f > k for f in frames) else A
    drawn = {f: cv2.imread(f"{base}-{f:03d}x.png", cv2.IMREAD_UNCHANGED) for f in frames}  # pictures from render.py --extra
    return [((tween.between(A, B, (f - k) / step) if drawn[f] is None else drawn[f] / 65535)[..., ::-1] * 255 + .5).astype("u1").tobytes() for f in frames]


if __name__ == "__main__":
    keys, out = map(pathlib.Path, sys.argv[1:3]); out.mkdir(parents=True, exist_ok=True)
    for sid, a, b in cuts():
        if sys.argv[3:] and sid not in sys.argv[3:] or (out / f"{sid}.mp4").exists(): continue
        have = sorted(int(p.stem.split("-")[1]) for p in keys.glob(f"{sid}-???.png"))
        if len(have) < 2: print("no keys for", sid); continue
        step = have[1] - have[0]; assert have == list(range(0, b - a + step - 1, step)), f"{sid} has missing keys"
        jobs = [(str(keys / sid), step, k, [f for f in range(k, k + step) if f < b - a]) for k in have if k < b - a]
        HGT, W = cv2.imread(f"{keys / sid}-000.png").shape[:2]; tmp = out / f"{sid}.part.mp4"
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HGT}", "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "8", "-preset", "fast", "-pix_fmt", "yuv444p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "scale=out_color_matrix=bt709", str(tmp)], stdin=subprocess.PIPE)
        with Pool(4) as pool:
            for r in pool.imap(part, jobs): ff.stdin.write(b"".join(r))
        ff.stdin.close(); assert ff.wait() == 0; tmp.replace(out / f"{sid}.mp4"); print("clip", sid, b - a, "frames", flush=True)
