"""Measure a thumbnail or Shorts cover, and preview it at phone size.

python thumbnail.py IMAGE short|long X0 Y0 X1 Y1 [--preview out.png]
The box is the main subject, as fractions of the image. The measures catch small, blended-in or
cluttered subjects. They cannot tell whether the idea is interesting: that is the scoring step.
"""
import json, sys
import numpy as np
from PIL import Image
from common import config


def _mask(shape, box):
    h, w = shape
    x0, y0, x1, y1 = box
    m = np.zeros(shape, bool)
    m[max(round(y0 * h), 0):round(y1 * h), max(round(x0 * w), 0):round(x1 * w)] = True
    return m


def measure(image, fmt, box, text="", text_box=None, cfg=None):
    cfg = (cfg or config())["thumbnail"]
    f = cfg[fmt]
    x0, y0, x1, y1 = box
    if not (0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1):
        raise ValueError(f"subject box must be fractions with x0<x1 and y0<y1, got {box}")
    im = Image.open(image).convert("RGB")
    small = im.resize((f["mobile_width"], round(im.height * f["mobile_width"] / im.width)), Image.LANCZOS)
    lab = np.asarray(small.convert("LAB")).astype(float)
    lab[..., 0] *= 100 / 255  # Pillow stores L as 0-255
    lab[..., 1:] = (np.asarray(small.convert("LAB")).astype(np.uint8)[..., 1:].view(np.int8))
    inside = _mask(lab.shape[:2], box)
    ring = _mask(lab.shape[:2], (x0 - .12, y0 - .08, x1 + .12, y1 + .08)) & ~inside
    core = _mask(lab.shape[:2], (x0 + (x1 - x0) * .2, y0 + (y1 - y0) * .1, x1 - (x1 - x0) * .2, y1 - (y1 - y0) * .1))
    gy, gx = np.gradient(lab[..., 0])
    edges = np.hypot(gx, gy) > 8
    got = {
        "subject_share": (x1 - x0) * (y1 - y0),
        "separation": float(np.linalg.norm(lab[core].mean(0) - lab[ring].mean(0))) if ring.any() else None,
        "clutter": float((edges & ~inside).mean()),  # share of the whole image, so a thin busy border counts little
        "center_offset": max(abs((x0 + x1) / 2 - .5), abs((y0 + y1) / 2 - .5)),
    }
    fails = []
    if got["subject_share"] < f["min_subject_share"]:
        fails.append("subject too small")
    if got["separation"] is not None and got["separation"] < cfg["min_separation"]:
        fails.append("subject blends into background")
    if got["clutter"] > cfg["max_clutter"]:
        fails.append("scenery too busy")
    if got["center_offset"] > cfg["max_center_offset"]:
        fails.append("subject pushed to the edge")
    if text:
        if len(text.split()) > cfg["max_words"]:
            fails.append("too much text")
        if not text_box:
            fails.append("text box missing, so readability is unchecked")
        else:
            got["text_px"] = (text_box[3] - text_box[1]) * small.height / (text.count("\n") + 1)
            if got["text_px"] < cfg["min_text_px"]:
                fails.append("text unreadable on a phone")
            if text_box[3] > 1 - f["avoid_bottom"]:
                fails.append("text sits under app buttons or the time stamp")
    return {"measures": {k: v if v is None else round(v, 3) for k, v in got.items()}, "fails": fails}


def preview(images, fmt, out):
    """All covers side by side at phone size, for the one-second look test."""
    w = config()["thumbnail"][fmt]["mobile_width"]
    ims = [Image.open(p).convert("RGB") for p in images]
    ims = [i.resize((w, round(i.height * w / i.width)), Image.LANCZOS) for i in ims]
    sheet = Image.new("RGB", (len(ims) * (w + 8) + 8, max(i.height for i in ims) + 16), "#181818")
    for n, i in enumerate(ims):
        sheet.paste(i, (8 + n * (w + 8), 8))
    sheet.save(out)


if __name__ == "__main__":
    if len(sys.argv) < 7:
        sys.exit(__doc__)
    print(json.dumps(measure(sys.argv[1], sys.argv[2], [float(x) for x in sys.argv[3:7]]), indent=1))
    if "--preview" in sys.argv:
        preview([sys.argv[1]], sys.argv[2], sys.argv[sys.argv.index("--preview") + 1])
