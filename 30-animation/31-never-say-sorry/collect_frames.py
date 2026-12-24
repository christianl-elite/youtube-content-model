"""collect_frames.py: copy helpers' frames into final/ by number until 0-2622 all load; prints what is missing if time runs out."""
import glob, os, shutil, time
from PIL import Image
R = '/mnt/project-files/20-production/21-never-say-sorry/21.06-render-parts/part-*/'; T0 = time.time()
def ok(p):
    try: im = Image.open(p); im.load(); return im.size == (720, 1280)
    except Exception: return False
while True:
    for d in glob.glob(R):
        for n in os.listdir(d):
            o = 'final/'+n
            if len(n) == 9 and n.endswith('.png') and not os.path.exists(o) and ok(d+n): shutil.copyfile(d+n, o+'.tmp'); os.replace(o+'.tmp', o)
    miss = [f for f in range(2623) if not os.path.exists(f'final/{f:05d}.png')]
    if not miss or time.time()-T0 > 1500: break
    time.sleep(10)
bad = [f for f in range(2623) if f not in miss and not ok(f'final/{f:05d}.png')]
print('missing', miss, 'bad', bad)
