"""Close pictures of the things that must be right before the fight is animated: hands round what they hold, boots and paws on the stone."""
import math, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import vault3d as K, bonefx as BX, bonekit as BK, bonewolf as BW, footing, fighter
import bpy
from mathutils import Matrix, Vector
F, J, C, VG = K.F, K.J, K.C, K.VG
V = C.V
t0 = time.time()
S = K.build()
coll = bpy.data.collections.new('Duel'); bpy.context.scene.collection.children.link(coll)
surf = footing.Surface(('GateGround', 'GateRoad', 'GateTerrace', 'Cheek', 'Newel'))
W = [BX.Wolf(VG, coll, i, s) for i, s in enumerate((1.12, 1.0, 1.05))]
whip = BX.Whip(VG, coll)
rib = BX.thing(VG, coll, 'Rib0', BK.rib_blade())
staff = BX.thing(VG, coll, 'Femur', BK.femur(1.25), .005)
sc = bpy.context.scene; sc.render.resolution_percentage = 50; sc.eevee.taa_render_samples = 24
K.apply(S, 70.0)
S.keeper['arm'].location = (0, -2.9, K.TZ + .012); S.keeper['arm'].rotation_euler = (0, 0, 0)
fi = fighter.Fighter(S.kat, surf)
px = K.px
F.mixamo_layers = lambda ch, v, t: [(F.CLIPS['Breathing Idle'], 1.0, lambda n: 1.0)]
F.GRIP_TIMES.clear()
def clips():
    F.STATE.update(t=70.0, tn=70.0, rec=None, acc={}); p = C.merge(C.REL)
    with J.SceneClock(): F.pose(S.kat, p); F.face(S.kat, 'kat', 27.3, 'angry')
def stand(x, y, yaw, **st):
    a = math.radians(yaw); f, r = V(math.sin(a), -math.cos(a), 0), V(-math.cos(a), -math.sin(a), 0)
    p = V(x, y, 0)
    feet = {'L': (*(p - r * .15 + f * .17)[:2], yaw + 15, 0, 0), 'R': (*(p + r * .15 - f * .16)[:2], yaw - 28, 0, 0)}
    fi.pose(dict(loc=(x, y), yaw=yaw, z=surf.level(x, y), feet=feet, **st), lambda l, w: F.place(S.kat, l, w), clips)
    return fi.body()
def cam(loc, to, lens, f=5.6):
    C.set_cam(S, V(*loc), V(*to), lens); S.cam.data.dof.aperture_fstop = f; S.cam.data.dof.focus_distance = (Vector(to) - Vector(loc)).length
    F.aim_rig(S.rig_k, S.kat['rig'].world('head'), Vector(loc), 9.0)
    VG.animate(S.vg, 70.0, low=.35)
names = []
def shot(nm):
    bpy.context.view_layer.update(); sc.render.filepath = os.path.join(HERE, 'stills_dl', f'h_{nm}.png'); bpy.ops.render.render(write_still=True); names.append(nm); print('LOOK', nm, round(time.time() - t0, 1), flush=True)
def only(*q):
    for o in (rib, staff, *whip.o, whip.cu, whip.grip): o.hide_render = o not in q
for w in W: w.set(BW.pose(), (0, 0, -50), 0, 0, False)
Y = -8.6; X = px(Y)
# 1-3 the staff in both hands
b = stand(X, Y, 180, drop=.10, twist=-24, lean=9, look=(0, -2.9, 2.9), open=1)
only(staff)
R = .0185 * 1.25
c, D = b['C'] + b['F'] * .30 - b['U'] * .10 , (b['U'] * .75 + b['F'] * .25 - b['R'] * .55).normalized()
fi.arms({'R': (1, 'hold', c - D * .16, b['sR'] + b['R'] * .5 - b['U'] * .5, D, R), 'L': (1, 'hold', c + D * .16, b['sL'] - b['R'] * .5 - b['U'] * .4, D, R)})
g, _ = fi.held('R', R); h, _ = fi.held('L', R)
D = (h - g).normalized()
staff.matrix_world = Matrix.Translation(g - D * .42) @ D.to_track_quat('Z', 'Y').to_matrix().to_4x4()
print('HANDS apart', round((h - g).length, 3), 'wanted .32', flush=True)
cam(c + b['F'] * 1.9 + b['R'] * .5 + V(0, 0, .1), c - V(0, 0, .10), 38); shot('staff')
cam(c + b['F'] * .62 + b['R'] * .28 + V(0, 0, .15), c, 45, 8); shot('staffclose')
cam(V(X, Y, .3) + b['F'] * 1.35 + b['R'] * .7, V(X, Y, .22), 34, 8); shot('boots')
# rib about to be thrown
b = stand(X, Y, 180, drop=.06, twist=-46, lean=-4, look=(0, -2.9, 2.9), open=1)
only(rib)
D = (b['U'] * .9 + b['F'] * .1 - b['R'] * .1).normalized()
fi.arms({'R': (1, 'hold', b['sR'] + b['R'] * .20 - b['F'] * .12 + b['U'] * .24, b['sR'] + b['R'] * .6 - b['U'] * .3 - b['F'] * .4, D, .017), 'L': (1, 'point', b['sL'] + b['F'] * .30 - b['U'] * .02, b['sL'] - b['R'] * .5 - b['U'] * .5, b['F'])})
g, a = fi.held('R', .017)
rib.matrix_world = Matrix.Translation(g) @ (a.to_track_quat('X', 'Z')).to_matrix().to_4x4() @ Matrix.Translation((.46 * .5 - .07, 0, -.42 * .46 * .42))
cam(g + b['F'] * 1.0 + b['R'] * .5 + V(0, 0, .1), g.lerp(b['C'], .35), 34); shot('rib')
# the whip
b = stand(X, Y, 180, drop=.04, twist=-20, lean=2, look=(0, -2.9, 2.9), open=1)
only(*whip.o, whip.cu, whip.grip)
D = (b['U'] * .8 + b['R'] * .35 - b['F'] * .2).normalized()
fi.arms({'R': (1, 'hold', b['sR'] + b['R'] * .16 + b['F'] * .10 + b['U'] * .20, b['sR'] + b['R'] * .6 - b['U'] * .5, D, .0165)})
g, a = fi.held('R', .0165)
whip.grip.matrix_world = Matrix.Translation(g) @ a.to_track_quat('Z', 'Y').to_matrix().to_4x4()
p0 = g + a * .11
whip.set([q[0] for q in F.ak.catmull([p0, p0 + a * .35, p0 + a * .6 + b['R'] * .4, p0 + b['R'] * 1.1 + a * .1, p0 + b['R'] * 1.0 - V(0, 0, .8) + b['F'] * .5, p0 - V(0, 0, 1.2) + b['F'] * .9, p0 - b['R'] * 1.2 - V(0, 0, .8) + b['F'] * 1.0], 14)], (0, 1, .3))
cam(g + b['F'] * .75 + b['R'] * .1 + V(0, 0, .0), g + V(0, 0, .03), 40, 8); shot('whip')
# the pack, on the road
only()
ys = ((-7.75, .74), (-7.9, -.72), (-9.75, .1))
fn = (lambda **k: BW.pose(**BW.SNARL, **k), lambda **k: BW.pose(**BW.STALK, **k), lambda **k: BW.walk(.3, **k))
for w, (y, dx), f, yaw in zip(W, ys, fn, (92, 86, 90)): w.put(f, px(y) + dx, y, yaw, surf)
stand(X, Y, 180, twist=-6)
cam((X - .3, -4.9, 1.55), (X, -8.4, .72), 34, 9); shot('pack')
cam((px(-7.8) + .1, -6.55, .42), (px(-7.8) + .15, -7.7, .16), 26, 9); shot('paws')
cam((px(-7.8) + 2.3, -7.6, .55), (px(-7.8) + .6, -7.9, .25), 30, 9); shot('pawside')
import json; json.dump(names, open(os.path.join(HERE, 'stills_dl', 'h.json'), 'w'))
