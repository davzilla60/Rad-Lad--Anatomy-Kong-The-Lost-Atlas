"""Find the plants that get in the way of "An Unwelcome Visitor"'s cameras -> anim/uv_clear.json.

  blender -b --python anim/uv_clear.py -- --who f

Walks the film at 4 samples a second; any jungle plant between the camera and a visible
character's head (or her hands in the pouch inserts), or within 6 m of the lens across the
frame, is listed. visitor3d.build hides those. Rerun after changing the set or the cameras.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy                                    # noqa: E402
from mathutils import Vector                  # noqa: E402
import visitor3d as V                          # noqa: E402

PLANT = ('J_', 'CragBushes')


def is_plant(o):
    return o is not None and o.name.startswith(PLANT)


def blockers(dg, a, b, sc):
    out = set()
    d = b - a
    L = d.length
    d.normalize()
    p = a.copy()
    for _ in range(12):
        ok, loc, n, i, ob, m = sc.ray_cast(dg, p, d, distance=max(0.0, L - (p - a).length - .15))
        if not ok:
            break
        if is_plant(ob):
            out.add(ob.name)
        p = loc + d * .05
    return out


def main():
    S = V.build()
    V.setup_marks(S)
    V.OL.set_world_visible(S, True)
    for o in S.hidden_always:
        o.hide_render = True
    sc = bpy.context.scene
    cam = S.cam
    found = {}
    span = os.environ.get('UV_SPAN')
    t, t_end = (float(x) for x in span.split(',')) if span else (0.0, V.LENGTH)
    lens = float(os.environ.get('UV_LENS', '6'))
    while t < t_end:
        V.apply(S, t)
        dg = bpy.context.evaluated_depsgraph_get()
        c = cam.matrix_world.translation.copy()
        targets = []
        for ch in (S.kat, S.doc, S.hero):
            if not ch['arm'].hide_render:
                targets += [ch['rig'].world('head'), ch['rig'].world('chest'), ch['rig'].world('hips')]
        hits = set()
        for tg in targets:
            hits |= blockers(dg, c, tg, sc)
        # the lens: rays across the frame, 3 m
        R = cam.matrix_world.to_3x3()
        for u in (-.6, -.3, 0, .3, .6):
            for v in (-.35, 0, .35):
                d = (R @ Vector((u, v, -1.0))).normalized()
                hits |= blockers(dg, c, c + d * lens, sc)
        for h in hits:
            found.setdefault(h, t)
        t += .25
    cp = os.path.join(HERE, 'uv_clear.json')
    old = json.load(open(cp, encoding='utf-8')) if os.path.exists(cp) else []
    names = sorted(set(found) | set(old))
    with open(os.path.join(HERE, 'uv_clear.json'), 'w', encoding='utf-8') as f:
        json.dump(names, f, indent=0)
    print('CLEAR', len(names), [(n, round(found[n], 1)) for n in names][:40], flush=True)


main()
