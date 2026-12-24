import sys, glob; from PIL import Image
f = sorted(glob.glob(sys.argv[1]+'/*.png'), key=lambda p: p.rsplit('_',1)[-1]); n = int(sys.argv[3]); w = 240; h = 427
im = Image.new('RGB', (n*w, -(-len(f)//n)*h))
for i, p in enumerate(f): im.paste(Image.open(p).resize((w,h)), (i%n*w, i//n*h))
im.save(sys.argv[2])
