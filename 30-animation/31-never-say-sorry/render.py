"""render.py <module> <outdir> [--still] [shot ids...]: renders frames; existing frames are skipped."""
import sys, os, time, importlib; sys.path.insert(0, '.')
M = importlib.import_module(sys.argv[1]); from timeline import plan; import bpy
out = sys.argv[2]; still = '--still' in sys.argv; ids = [a for a in sys.argv[3:] if a[0] != '-']; os.makedirs(out, exist_ok=True); M.make()
if still: M.S.sc.render.resolution_percentage = 38
pct = [int(a[6:]) for a in sys.argv if a.startswith('--pct=')]
if pct: M.S.sc.render.resolution_percentage = pct[0]
for sid, a, b, hit, fn in plan(M.SHOTS):
    if ids and sid not in ids: continue
    fr = sorted({min(hit+4,b-1), b-2} if len(M.SHOTS) > 20 else {min(max(hit-3,a),b-1), min(hit+5,b-1), b-2}) if still else range(a, b)
    todo = [f for f in fr if not os.path.exists(f'{out}/{f:05d}.png')]
    if not todo: continue
    t0 = time.time(); fn(0, (hit-a)/30, (b-a)/30, a/30)
    for f in todo:
        fn((f-a)/30 or 1e-6, (hit-a)/30, (b-a)/30, f/30); p = f'{out}/{sid}_{f:05d}.png' if still else f'{out}/{f:05d}.png'
        M.S.sc.render.filepath = os.path.abspath(p) if still else os.path.abspath(p)[:-4]+'.part.png'; bpy.ops.render.render(write_still=True)
        if not still: os.replace(M.S.sc.render.filepath, p)
    print('SHOT', sid, a, b, 'hit', hit, round((time.time()-t0)/len(todo),2), 's/frame', flush=True)
