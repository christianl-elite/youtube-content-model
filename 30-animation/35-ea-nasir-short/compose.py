"""python compose.py CLIPDIR MIX.wav OUT.mp4: joins the shots and adds captions, grain, a vignette and the end card."""
import pathlib, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from cuts import cuts, END, LAST, TIMING

HERE, W, HGT = pathlib.Path(__file__).parent, 1080, 1920
CREAM, TERRACOTTA, INK = (250, 238, 214), (244, 164, 96), (18, 12, 8)


def font(size, weight=800, optical=60):
    f = ImageFont.truetype(str(HERE / "fraunces.ttf"), size)
    f.set_variation_by_axes([{b"Optical Size": optical, b"Weight": weight, b"Softness": 0, b"Wonky": 0}[a["name"]] for a in f.get_variation_axes()]); return f


def caption(text, color):
    size = 84
    while font(size).getlength(text) > 900: size -= 2
    f = font(size); im = Image.new("RGBA", (W, 220)); d = ImageDraw.Draw(im)
    d.text((W / 2, 112), text, font=f, fill=(*INK, 235), stroke_width=13, stroke_fill=(*INK, 235), anchor="mm"); im = im.filter(ImageFilter.GaussianBlur(5)); d = ImageDraw.Draw(im)
    d.text((W / 2, 110), text, font=f, fill=color, stroke_width=5, stroke_fill=INK, anchor="mm"); q = np.asarray(im).astype("f4"); return q[..., :3], q[..., 3:] / 255


def captions():
    """(first frame, end frame, picture); short gaps between phrases are closed so the words never flicker"""
    out, quote = [], False
    for i, (_, text, s, e) in enumerate(TIMING):
        quote = quote or text.startswith('"'); n = TIMING[i + 1][2] if i + 1 < len(TIMING) else 1e9
        shown = text.replace('"', "\u201c", 1) if text.startswith('"') else text; shown = shown.replace('"', "\u201d").replace("'", "\u2019").replace("...", "\u2026")
        out.append((round(max(s - .05, 0) * 30), round(min(n - .05 if n - e < .5 else e + .3, LAST / 30) * 30), caption(shown, TERRACOTTA if quote else CREAM)))
        if text.endswith('"'): quote = False
    return out


def endcard():
    im = Image.new("RGB", (W, HGT), (14, 22, 18)); d = ImageDraw.Draw(im); d.text((W / 2, 880), "Oddly Ancient", font=font(148, 650, 144), fill=CREAM, anchor="mm")
    d.text((W / 2, 1010), "Strange true stories", font=font(56, 560, 36), fill=TERRACOTTA, anchor="mm"); return np.asarray(im).astype("f4")


if __name__ == "__main__":
    clips, wav, out = sys.argv[1:4]; caps, end = captions(), endcard(); r = np.random.default_rng(0)
    y, x = np.mgrid[0:HGT, 0:W]; vig = (1 - .26 * np.clip(np.hypot((x / W - .5) * 1.1, (y / HGT - .47) * 1.15) - .32, 0, 1) ** 1.3 * 2).astype("f4")[..., None]
    grain = [r.normal(0, 2.2, (HGT, W, 1)).astype("f4") for _ in range(9)]
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HGT}", "-r", "30", "-i", "-", "-i", wav, "-vf", "scale=out_color_matrix=bt709", "-c:v", "libx264", "-crf", "18", "-maxrate", "16M", "-bufsize", "32M", "-preset", "medium", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for sid, a, b in cuts():
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", f"{clips}/{sid}.mp4", "-vf", f"scale={W}:{HGT}:flags=lanczos:in_color_matrix=bt709", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        for f in range(a, b):
            raw = p.stdout.read(W * HGT * 3); assert len(raw) == W * HGT * 3, f"{sid} is too short"
            im = np.frombuffer(raw, "u1").reshape(HGT, W, 3) * vig + grain[f % 9]
            for s, e, (rgb, al) in caps:
                if s <= f < e:
                    al = al * min(1, (f - s + 1) / 3); im[1270:1490] = im[1270:1490] * (1 - al) + rgb * al
            ff.stdin.write(im.clip(0, 255).astype("u1").tobytes())
        p.stdout.close(); p.wait()
    for f in range(LAST, END):
        k = np.clip((f - LAST - 10) / 8, 0, 1); ff.stdin.write((end * k).astype("u1").tobytes())
    ff.stdin.close(); assert ff.wait() == 0; print("frames", END)
