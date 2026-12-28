"""python render.py OUTDIR [shot...] [--still] [--mod=i/n]: renders the key pictures of each shot. Finished keys are skipped.

Each key is KEY.png (graded picture) and KEY.exr (depth and movement). --still renders one small middle picture per shot.
"""
import json, os, pathlib, sys, time
import bpy
import motion, shots
from stage import reset

SIZE, SAMPLES = [int(os.environ.get("SCALE", 100)) * q // 100 for q in (1080, 1920)], 16  # SCALE=33 makes a quick motion test


def setup(still):
    s = bpy.context.scene; r = s.render
    r.resolution_x, r.resolution_y = SIZE; r.resolution_percentage = 50 if still else 100
    s.cycles.samples = 12 if still else SAMPLES
    r.use_persistent_data = True
    v = bpy.context.view_layer; v.use_pass_vector = v.use_pass_z = True
    return s


def save(base):
    f = bpy.context.scene.render.image_settings; im = bpy.data.images["Render Result"]
    f.media_type, f.file_format, f.color_depth = "MULTI_LAYER_IMAGE", "OPEN_EXR_MULTILAYER", "16"; f.exr_codec = "DWAA"
    im.save_render(base + ".exr")
    f.media_type, f.file_format, f.color_mode = "IMAGE", "PNG", "RGB"
    im.save_render(base + ".part.png"); os.replace(base + ".part.png", base + ".png")


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x[:2] != "--"]; still = "--still" in sys.argv
    i, n = ([int(q) for x in sys.argv if x[:6] == "--mod=" for q in x[6:].split("/")] or (0, 1))
    out = pathlib.Path(a[0]); out.mkdir(parents=True, exist_ok=True)
    for j, (sid, start, end, fn, step) in enumerate(shots.plan()):
        if a[1:] and sid not in a[1:]: continue
        motion.STEP[0] = step; count = end - start; keys = list(range(0, count + step - 1, step))
        todo = [k for k in keys if not (out / f"{sid}-{k:03d}.png").exists()]
        if still: todo = [keys[len(keys) * 6 // 10]]
        else: todo = todo[i::n]
        if not todo: continue
        t0 = time.time(); reset(); fn(count / 30); s = setup(still); t1 = time.time()
        for k in todo:
            s.frame_set(k // step); bpy.ops.render.render()
            base = str(out / (sid if still else f"{sid}-{k:03d}"))
            if still:
                f = s.render.image_settings; f.file_format, f.quality = "JPEG", 92; bpy.data.images["Render Result"].save_render(base + ".jpg")
            else: save(base)
        print("SHOT", sid, count, "frames, build", round(t1 - t0), "s,", round((time.time() - t1) / len(todo), 1), "s/key,", len(todo), "keys", flush=True)
