"""covers.py <outdir> [--draft|--concept] [ids...]: renders the Shorts covers for episode one at 1080x1920."""
import os, sys
import shots_b as M
from shots_b import *


def crush():
    p = S.pel[0]; scene('town', S.tob.root, p.root); hat(.7)
    S.tob.pose((0,-2.2,0), 0, arms=((2.7,.35,0),(2.7,.35,0))); S.tob.face(open=1, big=1.3, brow=1.3, tilt=.9)
    p.pose((0,-2.2,1.5), .2, pouch=1.3, scale=1.15); aim(S.cam, (0,-6.2,1.3), (0,-2.2,1.55), 48, dof=2)

def swallowed(close=False):
    p, m = S.pel[0], S.mar; scene('cls', p.root, m.root); show(S.clock, False)
    p.pose(X+Vector((-.75,.5,0)), .95, mouth=1.25, pouch=2.1, scale=2.1); m.pose(X+Vector((.16,-.16,.72)), .1, arms=((.2,.2,0),(2.75,.45,0)))
    [show(l, False) for l in m.legs]
    m.face('smile', 0 if close else .55, brow=1.2 if close else .6, big=1.3 if close else 1, tilt=.9 if close else 0)
    if close: m.face(open=.95, big=1.3, brow=1.3, tilt=.9); m.pose(X+Vector((.16,-.16,.78)), .1, arms=((2.75,.35,0),(2.75,.35,0))); aim(S.cam, X+Vector((0,-4.6,1.75)), X+Vector((-.12,.2,1.5)), 41)
    else: aim(S.cam, X+Vector((0,-5.9,1.9)), X+Vector((-.1,.2,1.55)), 40)

def buried(close=False):
    scene('town', S.crowd, S.bex.root); bexuse()
    S.bex.pose((0,-3.4,1.35), 0, arms=((0,.5,0),(2.75,.4,0))); S.bex.face('smile', brow=.8, big=1.1); aim(S.cam, (0,-6.9,3.0), (0,-3.0,2.3), 46) if close else aim(S.cam, (0,-8.2,3.5), (0,-2.6,2.35), 42)

def gilda_leans():
    g = S.gil; scene('town', g.root, teal=1)
    g.pose((0,-2.0,0), .3, lean=(.16,0,0), head=(.1,.18,0), arms=((0,.12,0),(2.35,-.42,0))); g.face('flat', lid=.6, brow=.5); aim(S.cam, (.05,-5.6,2.0), (.03,-2.0,1.95), 48)

def egg_eye():
    scene('town', S.egg, S.bex.root); bexuse(); [show(s_, True) for s_ in S.crk]; show(S.eye, True); M.eggclose(); S.lid.location.z = .17; S.lid.scale = (.27,.15,.12)
    S.bex.pose((1.25,-3.3,0), 2.6, head=(-.35,0,0), arms=((0,.4,0),(0,.4,0))); S.bex.face(open=.8, big=1.2); aim(S.cam, (.55,-8.0,2.1), (.55,-2.0,2.3), 44)

COVERS = {'crushed-hat': crush, 'swallowed': swallowed, 'buried-town': buried, 'villain-ear': gilda_leans, 'giant-egg': egg_eye,
          'buried-close': lambda: buried(True), 'swallowed-close': lambda: swallowed(True)}

if __name__ == '__main__':
    out = os.path.abspath(sys.argv[1]); os.makedirs(out, exist_ok=True); ids = [a for a in sys.argv[2:] if a[0] != '-'] or list(COVERS)
    make(); r = S.sc.render; r.resolution_x, r.resolution_y = 1080, 1920; r.resolution_percentage = 33 if '--draft' in sys.argv else 75 if '--concept' in sys.argv else 100; S.sc.cycles.samples = 8 if '--draft' in sys.argv else 16 if '--concept' in sys.argv else 48
    for n in ids: COVERS[n](); r.filepath = f'{out}/{n}.png'; bpy.ops.render.render(write_still=True); print('COVER', n, flush=True)
