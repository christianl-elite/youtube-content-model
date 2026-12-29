#!/bin/bash
# shots.sh KEYS CLIPS [shot...]: renders shots three at a time and makes one clip of each. Finished pictures and clips are kept, so it can be run again.
cd "$(dirname "$0")"; export PYTHONSAFEPATH=1 PYTHONPATH=$PWD:$PWD/../35-ea-nasir-short SCALE=${SCALE:-75} SAMPLES=${SAMPLES:-10} KEYS=$1 CLIPS=$2; shift 2
[ $# -gt 0 ] || set -- $(python3 -c "import cuts; print(*(s for s, _ in cuts.STARTS))")
one() { cd ../35-ea-nasir-short; [ -s "$CLIPS/$1.mp4" ] || { python3 render.py "$KEYS" "$1" && python3 render.py "$KEYS" "$1" --moves && python3 clip.py "$KEYS" "$CLIPS" "$1" && rm -f "$KEYS/$1"-*.exr; }; }
export -f one; printf '%s\n' "$@" | xargs -P 3 -I{} bash -c 'one {} 2>&1 | grep -E "SHOT|clip|Error|error|missing"'
