#!/bin/bash
# worker.sh CLIPDIR shot...: sets up a fresh Linux machine, renders the given shots and copies the finished clips to CLIPDIR
set -e; cd "$(dirname "$0")"; out=$1; shift; keys=${KEYS:-/tmp/ea-nasir-keys}; mkdir -p "$keys" "$keys-clips2" "$out" /tmp/mh/ara3d-data
[ -d /tmp/mh/ara3d-data/package ] || curl -sf https://registry.npmjs.org/ara3d-data/-/ara3d-data-1.4.0.tgz | tar xz -C /tmp/mh/ara3d-data
python3 -c "import bpy, OpenEXR, cv2, scipy" 2>/dev/null || pip install --break-system-packages -q bpy==5.3.1 numpy scipy pillow OpenEXR opencv-python-headless
for s in "$@"; do  # one shot at a time, so finished clips arrive as early as possible
  if [ -s "$out/$s.mp4" ]; then continue; fi
  python3 render.py "$keys" "$s" --mod=0/2 & a=$!; python3 render.py "$keys" "$s" --mod=1/2 & b=$!; wait $a; wait $b
  python3 render.py "$keys" "$s"  # anything one of the two missed
  python3 render.py "$keys" "$s" --moves; python3 clip.py "$keys" "$keys-clips2" "$s"; cp "$keys-clips2/$s.mp4" "$out/$s.part"; mv "$out/$s.part" "$out/$s.mp4"; rm -f "$keys/$s"-*.exr; echo "DELIVERED $s"
done
