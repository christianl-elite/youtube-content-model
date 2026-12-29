"""python render.py OUTDIR [shot...] [--still] [--moves] [--mod=i/n] [--extra=a-b]: renders the key pictures of each shot. Finished keys are skipped.

Each key is a graded KEY.png. --moves writes KEY.m.exr instead, a quick pass with everything in focus that holds depth and movement;
clip.py needs both. --extra=a-b draws every video frame from a to b that is not a key, for movement too close or too fast to fill in. --still renders one small middle picture per shot.
"""
import json, os, pathlib, sys, time
import bpy
import motion, shots
from stage import reset

SIZE, SAMPLES = [int(os.environ.get("SCALE", 100)) * q // 100 for q in (1080, 1920)], int(os.environ.get("SAMPLES", 16))  # SCALE=33 makes a quick motion test; compose.py enlarges clips made below 100


def setup(still):
    s = bpy.context.scene; r = s.render
    r.resolution_x, r.resolution_y = SIZE; r.resolution_percentage = 50 if still else 100
    s.cycles.samples = 12 if still else SAMPLES
    r.use_persistent_data = True
    v = bpy.context.view_layer; v.use_pass_vector = v.use_pass_z = True
    return s


def save(base, moves):
    f = bpy.context.scene.render.image_settings; im = bpy.data.images["Render Result"]
    if moves:
        f.media_type, f.file_format, f.color_depth = "MULTI_LAYER_IMAGE", "OPEN_EXR_MULTILAYER", "16"
        im.save_render(base + ".part.exr"); os.replace(base + ".part.exr", base + ".m.exr")
    else:
        f.media_type, f.file_format, f.color_mode, f.color_depth = "IMAGE", "PNG", "RGB", "16"
        im.save_render(base + ".part.png"); os.replace(base + ".part.png", base + ".png")


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x[:2] != "--"]; still, moves = "--still" in sys.argv, "--moves" in sys.argv
    i, n = ([int(q) for x in sys.argv if x[:6] == "--mod=" for q in x[6:].split("/")] or (0, 1))
    extra = [range(int(q[0]), int(q[1]) + 1) for x in sys.argv if x[:8] == "--extra=" for q in [x[8:].split("-")]]
    out = pathlib.Path(a[0]); out.mkdir(parents=True, exist_ok=True)
    for j, (sid, start, end, fn, step) in enumerate(shots.plan()):
        if a[1:] and sid not in a[1:]: continue
        motion.STEP[0] = step; count = end - start; keys = [f for f in extra[0] if f % step] if extra else list(range(0, count + step - 1, step))
        todo = [keys[len(keys) * 6 // 10]] if still else [k for k in keys[i::n] if not (out / f"{sid}-{k:03d}{'x.png' if extra else '.m.exr' if moves else '.png'}").exists()]
        if not todo: continue
        t0 = time.time(); reset(); fn(count / 30); s = setup(still); t1 = time.time()
        if moves: s.cycles.samples, s.cycles.use_denoising, s.camera.data.dof.use_dof = 1, False, False
        for k in todo:
            s.frame_set(k // step, subframe=k % step / step); bpy.ops.render.render()
            base = str(out / (sid if still else f"{sid}-{k:03d}{'x' if extra else ''}"))
            if still:
                f = s.render.image_settings; f.file_format, f.quality = "JPEG", 92; bpy.data.images["Render Result"].save_render(base + ".jpg")
            else: save(base, moves)
        print("SHOT", sid, count, "frames, build", round(t1 - t0), "s,", round((time.time() - t1) / len(todo), 1), "s/key,", len(todo), "keys", flush=True)
