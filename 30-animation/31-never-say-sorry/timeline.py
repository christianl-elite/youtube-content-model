"""Turns timing.json plus the shot list into frame ranges. Re-time by replacing timing.json."""
import json, re
def plan(shots, fps=30):
    TIM = json.load(open('timing.json')); out = []; pl = None; ph = -9
    for sid, line, anchor, fn in shots:
        L = TIM[line-1]; new = line != pl; ix = 0 if new else pi+1
        while re.sub(r"[^\w']", '', L['words'][ix][0]).lower() != anchor.lower(): ix += 1
        hit = L['words'][ix][2]; cut = L['start'] if new else min(hit, max(hit-.5, ph+.35)); out.append([sid, cut, hit, fn, L['end']]); pl, pi, ph = line, ix, hit
    res = []
    for i, (sid, cut, hit, fn, end) in enumerate(out): b = out[i+1][1] if i+1 < len(out) else end; res.append((sid, round(cut*fps), round(b*fps), round(hit*fps), fn))
    return res
