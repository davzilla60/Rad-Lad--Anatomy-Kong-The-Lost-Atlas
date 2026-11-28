"""Tutorial Scene 1, "The stranger with a walking stick": the 3D cutscene that plays
straight after the opening film, in the same vault, look and rigs.

  blender --background --python anim/jasper3d.py -- --who f|m [--stills 5,20.5] [--frames 0-2224] [--out frames_j1] [--redo]

The vault is set exactly as the opening film leaves it (film3d at its last moment:
Doc and his portal gone, the door open, the radiographer by the stone holding the
last page). On top of that this script poses the radiographer and Jasper, frames the
shots and lights them, on the clock in voice/jasper_schedule.json (jasper_mix.py),
whose lines and beats come from the user's script
(cinematic/jasper/Anatomy_Kong_Complete_Jasper_Tutorial_Script.docx).
Stills go to anim/stills_j1/<who>/, frames to anim/<out>/<who>/ at 24 fps.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
if '--mixamo' not in sys.argv:
    sys.argv.append('--mixamo')               # the rigs move on their Mixamo clips, as in the opening film
import film3d as F                             # noqa: E402  (builds nothing on import)
import bpy                                     # noqa: E402
from mathutils import Matrix, Vector           # noqa: E402

C = F.C
TL = F.TL
faces, hands, tripo_rig, ak = F.faces, F.hands, F.tripo_rig, F.ak
WHO = F.WHO
V = C.V
FPS = 24

VOICE = os.path.join(HERE, '..', 'voice')
with open(os.path.join(VOICE, 'jasper_schedule.json'), encoding='utf-8') as f:
    SCHED = json.load(f)
LENGTH, B = SCHED['length'], SCHED['beats']
LINES = [(r['start'], r['end'], r['who'], r['text'], r['mood']) for r in SCHED['lines']]
with open(os.path.join(VOICE, 'jasper_lipsync.json'), encoding='utf-8') as f:
    SYNC = json.load(f)
END_OLD = 131.6                                # the opening film's last moment (old clock): the world as it is left
FADES = [(0.0, 1.4, 'in'), (LENGTH - 1.2, LENGTH, 'out')]

# ------------------------------------------------------------------ where everyone stands
HERO_AT = C.HERO_STONE.copy()                  # where the opening film leaves her
HERO_LOOK0 = V(0.2, 36.0, 0)                   # and the way she faces
J_START = V(0.3, 32.15, 0)                     # in the corridor's shadow, just short of the doorway
J_SPOT = V(-0.15, 36.45, 0)                    # in front of her, a conversation apart
J_END = V(-2.75, 37.45, 0)                     # a few steps on, "ahead of the player" in the side-on view
WALK_IN = (6.4, LINES[0][0] + 3.2)             # tap, tap, tap... the shuffle in (matches jasper_mix's step cues)
FIRST_J = LINES[-1]                            # "Then an old fellow might... Come along!"
WALK_ON = (FIRST_J[1] - 2.4, FIRST_J[1] + .9)  # he leads off as the line ends
J_HEIGHT = 1.62


def line_at(t, who=None):
    for a, b, w, text, mood in LINES:
        if a - .25 <= t <= b + .5 and (who is None or w == who):
            return a, b, w, text, mood
    return None


def lerp_path(a, b, k):
    return a.lerp(b, k)


# ------------------------------------------------------------------ Jasper's props
def cane_mesh(M):
    """A gnarled-straight wooden walking stick: shaft, rounded top, two brass bands."""
    L = .8
    wood = bpy.data.materials.new('CaneWood')
    wood.use_nodes = True
    p = wood.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = ak.lin('#5a3720')
    p.inputs['Roughness'].default_value = .55
    brass = bpy.data.materials.new('CaneBrass')
    brass.use_nodes = True
    q = brass.node_tree.nodes['Principled BSDF']
    q.inputs['Base Color'].default_value = ak.lin('#c99a3e')
    q.inputs['Metallic'].default_value = 1.0
    q.inputs['Roughness'].default_value = .3
    bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=.019, depth=L, location=(0, 0, L / 2))
    shaft = bpy.context.object
    shaft.data.materials.append(wood)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=.027, location=(0, 0, L))
    knob = bpy.context.object
    knob.data.materials.append(wood)
    bands = []
    for z in (.62 * L, .2 * L, .015):
        bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=.0215, depth=.024, location=(0, 0, z))
        b = bpy.context.object
        b.data.materials.append(brass)
        bands.append(b)
    for o in [knob] + bands:
        o.select_set(True)
    shaft.select_set(True)
    bpy.context.view_layer.objects.active = shaft
    bpy.ops.object.join()
    cane = bpy.context.object
    cane.name = 'JasperCane'
    # the joined object's origin is the shaft's middle: move it to the tip, on the floor
    off = cane.location.copy()
    cane.data.transform(Matrix.Translation(off))
    cane.location = (0, 0, 0)
    bpy.ops.object.shade_smooth()
    for c in list(cane.users_collection):
        c.objects.unlink(cane)
    bpy.context.scene.collection.objects.link(cane)
    cane['L'] = L
    return cane


def mug_mesh():
    """The small tin mug on his belt (Scene 7 needs it; it is part of him from the start)."""
    tin = bpy.data.materials.new('MugTin')
    tin.use_nodes = True
    p = tin.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = ak.lin('#d8cfc0')
    p.inputs['Roughness'].default_value = .35
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=.034, depth=.075, location=(0, 0, 0))
    body = bpy.context.object
    body.data.materials.append(tin)
    bpy.ops.mesh.primitive_torus_add(major_radius=.022, minor_radius=.006, location=(.038, 0, 0), rotation=(math.pi / 2, 0, 0))
    handle = bpy.context.object
    handle.data.materials.append(tin)
    body.select_set(True)
    handle.select_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.join()
    mug = bpy.context.object
    mug.name = 'JasperMug'
    bpy.ops.object.shade_smooth()
    for c in list(mug.users_collection):
        c.objects.unlink(mug)
    bpy.context.scene.collection.objects.link(mug)
    return mug


# ------------------------------------------------------------------ build
def build():
    S = F.build()
    F.load_clips()
    # this scene's script replaces the opening film's: talking, moods and mouths follow it
    C.LINES[:] = LINES
    faces.SYNC = SYNC
    F.WALKS['hero'], F.ACTS['hero'] = [], []
    F.GRIP_TIMES[('hero', 'R')] = [(-1, 999, 'pinch')]
    F.GRIP_TIMES[('hero', 'L')] = [(-1, 999, 'pinch')]
    F.GRIP_TIMES[('jasper', 'R')] = [(-1, 999, 'fist')]
    F.GRIP_TIMES[('jasper', 'L')] = []
    F.HEAD_FIX['jasper'] = 3.0
    F.BLINK_SEED['jasper'] = 5
    F.WALKS['jasper'] = [(WALK_IN[0], WALK_IN[1], 'Walking', lambda: J_START, 'not_right'),
                         (WALK_ON[0], WALK_ON[1], 'Walking', lambda: J_SPOT, 'not_right')]
    F.ACTS['jasper'] = []
    rig = tripo_rig.Rig('jasper', J_HEIGHT)
    S.jas = dict(arm=rig.arm, face={}, expressions={}, rig=rig, who='jasper')
    S.jas['face3d'] = faces.Face(rig, 'jasper', 'jasper')
    S.jas['hands'] = hands.Hands(rig)
    S.rig_j = F.light_rig('Jasper')
    S.cane = cane_mesh(S.v['M'])
    S.mug = mug_mesh()
    # the mug rides on his left hip: its place in the hip bone's frame, from the rest pose
    a = rig.arm
    a.location, a.rotation_euler, a.scale = (0, 0, 0), (0, 0, 0), (rig.base,) * 3
    bpy.context.view_layer.update()
    hips = a.data.bones['mixamorig:Hips']
    left = a.data.bones['mixamorig:LeftUpLeg'].head_local
    side = 1 if left.x > 0 else -1
    hip_w = a.matrix_world @ hips.matrix_local
    spot = a.matrix_world @ Vector((side * .2 / rig.base, -.045 / rig.base, hips.head_local.z - .05 / rig.base))
    S.mug_off = hip_w.inverted() @ Matrix.Translation(spot)
    S.mug_scale = 1.0
    print('JASPER built', len(LINES), 'lines', LENGTH, 's', flush=True)
    return S


# ------------------------------------------------------------------ poses
REL = C.REL
CANE_R = C.arm('R', 14, 10, 22)                # forearm forward, hand at hip height: the stick hand
H_PAGE = C.HERO_P['hold_page']


def bend(rig, deg, bones=('Spine', 'Spine1', 'Spine2'), axis=(1, 0, 0)):
    """Lean the spine forward (+) or back (-) on top of whatever the clips did."""
    if abs(deg) < .05:
        return
    pbs = rig.arm.pose.bones
    for n in bones:
        pb = pbs['mixamorig:' + n]
        bpy.context.view_layer.update()
        h = pb.head.copy()
        R = Matrix.Rotation(math.radians(deg / len(bones)), 4, Vector(axis))
        pb.matrix = Matrix.Translation(h) @ R @ Matrix.Translation(-h) @ pb.matrix
    bpy.context.view_layer.update()


def jasper_state(t):
    """(location, yaw, code pose, spine lean, mood)"""
    to_her = C.yaw_to(J_SPOT, HERO_AT)
    p = C.merge(REL, CANE_R, {'head': (4, 0, 0)})
    lean = 7.0                                 # an old fellow's stoop
    loc, yaw = J_START.copy(), C.yaw_to(J_START, J_SPOT)
    if t < WALK_IN[0]:
        pass
    elif t < WALK_IN[1]:
        k = (t - WALK_IN[0]) / (WALK_IN[1] - WALK_IN[0])
        loc = lerp_path(J_START, J_SPOT, C.ease(k) * .3 + k * .7)
        lean = 10.0
    elif t < WALK_ON[0]:
        loc = J_SPOT.copy()
        yaw = C.ang_lerp(C.yaw_to(J_START, J_SPOT), to_her, C.seg(t, WALK_IN[1] - .5, WALK_IN[1] + .6))
    else:
        k = C.clamp((t - WALK_ON[0]) / (WALK_ON[1] - WALK_ON[0]))
        loc = J_SPOT.lerp(J_END, C.ease(k) * .25 + k * .75)
        out = C.yaw_to(J_SPOT, J_END)
        yaw = C.ang_lerp(to_her, out, C.seg(t, WALK_ON[0] - .5, WALK_ON[0] + .3))
        # at his mark he turns back to her, half towards us: "come along"
        yaw = C.ang_lerp(yaw, C.yaw_to(J_END, HERO_AT) - 35, C.seg(t, WALK_ON[1] - .1, WALK_ON[1] + .8))
    # the back stretch: left hand to the small of his back, arching; then up with surprising cheer
    k = C.take(t, B['stretch'], B['straighten'] - .2, .6)
    if k > 0:
        p = C.mix(p, C.merge(p, C.arm('L', -28, 34, 96), {'head': (-14, 0, 0)}), k)
        lean = C.lerp(lean, -13.0, k)
    k = C.take(t, B['straighten'], B['straighten'] + 1.6, .35)
    lean -= 6 * k
    # he peers at the page in her hands
    k = C.take(t, B['peer'], B['peer'] + 1.9, .5)
    if k > 0:
        p = C.merge(p, {'head': (C.lerp(4, 16, k), 0, 0)})
        lean = C.lerp(lean, 20.0, k)
    # "Come along!": a beckon with the free hand, then he leads off
    beck = FIRST_J[0] + (FIRST_J[1] - FIRST_J[0]) * .55
    k = C.take(t, beck, beck + 1.6, .35)
    if k > 0:
        wave = math.sin((t - beck) * 7.5) * 18 * k
        p = C.mix(p, C.merge(p, C.arm('L', 70, 30, 55 + wave)), k)
    ln = line_at(t, 'jasper')
    mood = ln[4] if ln else ('wry' if t < WALK_IN[1] else 'amused')
    return loc, yaw, p, lean, mood


def hero_state(t):
    """(yaw, code pose, mood)"""
    yaw0 = C.yaw_to(HERO_AT, HERO_LOOK0)
    to_door = C.yaw_to(HERO_AT, V(0.25, 33.0, 0))
    to_j = C.yaw_to(HERO_AT, J_SPOT)
    yaw = yaw0
    p = dict(H_PAGE)
    head_x = 14.0                              # reading the page
    # she looks up at the empty oculus, then sighs and looks back down
    up = C.take(t, 1.4, 3.7, .7)
    head_x = C.lerp(head_x, -42.0, up)
    # tap, tap, tap: she turns towards the doorway; then to him as he arrives
    yaw = C.ang_lerp(yaw, to_door, C.seg(t, 4.8, 6.0))
    yaw = C.ang_lerp(yaw, C.ang_lerp(to_door, to_j, .5), C.seg(t, 8.0, 10.5))
    yaw = C.ang_lerp(yaw, to_j, C.seg(t, WALK_IN[1] - 1.5, WALK_IN[1] + .3))
    if t > 4.8:
        head_x = C.lerp(head_x, 0.0, C.seg(t, 4.8, 5.6))
    # when he peers at the page she lifts it a little for him
    k = C.take(t, B['peer'], B['peer'] + 1.9, .5)
    if k > 0:
        p = C.mix(p, C.merge(p, C.arm('L', 52, 24, 62, curl=10), C.arm('R', 52, 24, 62, curl=10)), k)
        head_x = C.lerp(head_x, 10.0, k)
    # the side-on view at the end: she faces the way they will go
    out = C.yaw_to(HERO_AT, J_END)
    yaw = C.ang_lerp(yaw, out, C.seg(t, WALK_ON[0] + .6, WALK_ON[1] + .4))
    p['head'] = (head_x, 0, 0)
    ln = line_at(t, 'hero')
    mood = ln[4] if ln else ('wry' if t < 4.8 else 'shocked' if t < WALK_IN[1] else 'neutral')
    return yaw, p, mood


def pose_chars(S, t):
    """Place, pose and face both characters for scene time t (smoothed in time like the film)."""
    h, j = S.hero, S.jas
    yaw, p, mood = hero_state(t)
    F.place(h, HERO_AT, yaw)
    F.pose(h, p)
    F.face(h, 'hero', t, mood)
    loc, yaw, p, lean, mood = jasper_state(t)
    F.place(j, loc, yaw)
    F.pose(j, p)
    F.face(j, 'jasper', t, mood)
    return lean


def gather(S, t):
    acc = {}
    for dt, w in F.KERNEL:
        st = min(max(t + dt, 0.0), LENGTH)
        F.STATE['t'] = F.STATE['tn'] = st
        F.STATE['rec'] = {}
        pose_chars(S, st)
        for who, qs in F.STATE['rec'].items():
            acc.setdefault(who, []).append((w, qs))
    F.STATE['rec'] = None
    F.STATE['acc'] = acc


class SceneClock:
    """While the characters are posed the clocks are this scene's own (no stretch)."""

    def __enter__(self):
        self.saved = TL.old_of, TL.new_of
        TL.old_of = TL.new_of = lambda x: x

    def __exit__(self, *a):
        TL.old_of, TL.new_of = self.saved


# ------------------------------------------------------------------ props per frame
def place_cane(S):
    c, n, d, a = S.jas['hands'].palm('Right')
    top = c + n * .026                             # through the closed fist, not the palm's skin
    yaw = S.jas['arm'].rotation_euler.z
    ahead = Vector((math.sin(yaw), -math.cos(yaw), 0))   # the way he faces (-Y of the rig)
    tip = Vector((top.x, top.y, 0)) + ahead * .1
    axis = top - tip
    L = S.cane['L']
    S.cane.location = tip
    S.cane.rotation_euler = axis.to_track_quat('Z', 'Y').to_euler()
    S.cane.scale = (1, 1, axis.length / L)


def place_mug(S):
    a = S.jas['arm']
    pb = a.pose.bones['mixamorig:Hips']
    S.mug.matrix_world = a.matrix_world @ pb.matrix @ S.mug_off


def hold_page(S):
    """The page between her two pinches, printed side to her (film3d.hold_page, fully taken)."""
    ob, hs = S.pages['obs'][0], S.hero['hands']
    pin = {s: (hs.tip(s, 'Index') + hs.tip(s, 'Thumb')) / 2 for s in ('Left', 'Right')}
    xa = pin['Right'] - pin['Left']
    gap = xa.length
    xa.normalize()
    za = Vector((0, 0, 1))
    za = (za - xa * za.dot(xa)).normalized()
    ya = za.cross(xa)
    head = S.hero['rig'].world('head')
    mid = (pin['Left'] + pin['Right']) / 2
    if ya.dot(head - mid) > 0:
        xa, ya = -xa, -ya
    m = Matrix((xa, ya, za)).transposed().to_4x4()
    m = m @ Matrix.Rotation(math.radians(-28 if ya.dot(head - mid) < 0 else 28), 4, 'X')
    m.translation = mid + za * .02 - (head - mid).normalized() * .03
    ob.matrix_world = m
    ob.hide_render = False
    bow = math.sqrt(max(0.0, 3 * gap * (.2 - gap) / 8))
    S.flutter.bend(0, F.STATE['t'], .03, bow=-bow)


# ------------------------------------------------------------------ camera
def head(ch, up=0.0):
    return ch['rig'].world('head') + V(0, 0, .08 + up)


def toward(a, b):
    d = b - a
    d.z = 0
    return d.normalized()


def camera(S, t):
    h, j = S.hero, S.jas
    hh, jh = head(h, -.12), head(j, -.1)
    hl, jl = HERO_AT, j['arm'].location.copy()
    jl.z = 0
    hj = toward(hl, J_SPOT)                        # her to him
    side = Vector((hj.y, -hj.x, 0))                # to the right of that line (the door side)
    s = C.set_cam
    if t < 4.6:                                    # open on her, alone with the page; she looks up
        to = toward(hl, HERO_LOOK0)
        s(S, hl + to * 1.6 + Vector((to.y, -to.x, 0)) * .35 + V(0, 0, 1.45 - .1 * C.seg(t, 0, 4.6)),
          hh + V(0, 0, .12 * C.take(t, 1.4, 3.7, .7)), C.lerp(36, 40, C.seg(t, 0, 4.6)))
    elif t < 9.4:                                  # tap... tap... tap: the pan to the doorway
        k = C.seg(t, 4.6, 7.4)
        tgt = hh.lerp(V(0.25, 32.6, 1.15), k)
        s(S, hl + V(1.1, .55, 1.6), tgt, C.lerp(40, 32, k))
    elif t < WALK_IN[1] - .4:                      # he shuffles in, muttering: we back away in front of him
        ahead = toward(J_START, J_SPOT)
        s(S, jl + ahead * 2.3 + Vector((ahead.y, -ahead.x, 0)) * .5 + V(0, 0, 1.35), jh + V(0, 0, -.15), 34)
    elif t < LINES[0][1]:                          # arrived: a close three-quarter on him
        s(S, J_SPOT - hj * 1.35 - side * .5 + V(0, 0, 1.5), jh, 44)
    else:
        n = next((i for i, l in enumerate(LINES) if l[0] - .3 <= t < (LINES[i + 1][0] - .3 if i + 1 < len(LINES) else 1e9)), 0)
        a, b, who = LINES[n][0], LINES[n][1], LINES[n][2]
        pull = C.seg(t, B['pull_back'], B['pull_back'] + 2.4)
        if t >= B['stretch'] - .2 and t < LINES[3][0] - .3:          # the stretch: both, full figure
            mid = (hl + J_SPOT) / 2
            s(S, mid - side * 3.4 + hj * .2 + V(0, 0, 1.25), mid + V(0, 0, .95), 30)
        elif t >= B['peer'] - .2 and t < LINES[6][0] - .3:            # he peers at the page
            pg = S.pages['obs'][0].matrix_world.translation
            s(S, pg - side * 1.0 - hj * .25 + V(0, 0, .35), pg.lerp(jh, .45), 40)
        elif who == 'hero':                        # her lines: over his shoulder onto her
            s(S, J_SPOT + hj * -.15 - side * .45 + V(0, 0, 1.55), hh, 46)
        elif n in (2, 6):                          # his longer speeches: a slow push in, three-quarter
            k = C.seg(t, a, b)
            s(S, J_SPOT - hj * C.lerp(1.55, 1.25, k) + side * .55 + V(0, 0, 1.45), jh, 42)
        elif n == 5:                               # "Scrubs, an anatomical page...": over her shoulder onto him
            s(S, hl + hj * -.25 + side * .4 + V(0, 0, 1.6), jh + V(0, 0, -.1), 36)
        elif n == len(LINES) - 1:                  # "Come along!" then the pull back to the side-on view
            two = hl.lerp(J_SPOT, .5)
            c0, t0 = two - side * 2.6 + V(0, 0, 1.45), two + V(0, 0, 1.1)
            ctr = (hl + J_END) / 2 + V(-.45, 0, 0)      # off the altar, a little room ahead of him
            c1, t1 = ctr + V(0, 7.4, 1.4), ctr + V(0, 0, .98)
            s(S, c0.lerp(c1, pull), t0.lerp(t1, pull), C.lerp(34, 30, pull))
        else:                                      # his other lines: a close three-quarter on him
            s(S, J_SPOT - hj * 1.35 - side * .5 + V(0, 0, 1.5), jh, 44)


# ------------------------------------------------------------------ the frame
def lights(S):
    cam = S.cam.location
    in_corridor = cam.y < 31.5 and abs(cam.x) < 30
    for o in S.corridor:
        o.hide_render = not in_corridor
    for o in S.tomb:
        o.hide_render = in_corridor
    for ch, rig, key in ((S.hero, S.rig_h, 24.0), (S.jas, S.rig_j, 22.0)):
        k = 0.0 if in_corridor else key
        F.aim_rig(rig, ch['rig'].world('head'), cam.copy(), k)
        for o in rig.values():
            o.hide_render = k == 0
    for o in S.rig_d.values():
        o.hide_render = True


def apply(S, t):
    # 1: the world, as the opening film leaves it
    F.SMOOTH = False
    F.STATE['acc'] = {}
    F.apply(S, TL.new_of(END_OLD))
    # 2: this scene's people, on this scene's clock
    with SceneClock():
        F.STATE['acc'] = {}
        gather(S, t)
        F.STATE['t'] = F.STATE['tn'] = t
        F.STATE['rec'] = None
        lean = pose_chars(S, t)
        bend(S.jas['rig'], lean)
        F.STATE['acc'] = {}
    bpy.context.view_layer.update()
    for o in S.parts['doc']:
        o.hide_render = True
    hold_page(S)
    place_cane(S)
    place_mug(S)
    camera(S, t)
    lights(S)
    bpy.context.view_layer.update()


def render(S, t, path):
    apply(S, t)
    sc = bpy.context.scene
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def main():
    S = build()
    if C.opt('--half'):                            # quick motion tests
        bpy.context.scene.render.resolution_percentage = 50
    if C.val('--stills'):
        out = os.path.join(HERE, 'stills_j1', WHO)
        os.makedirs(out, exist_ok=True)
        for s in C.val('--stills').split(','):
            t = float(s)
            render(S, t, os.path.join(out, f't{t:06.2f}.png'))
            print(f'STILL {t}', flush=True)
    if C.val('--frames'):
        spans = [tuple(int(x) for x in r.split('-')) for r in C.val('--frames').split(',')]
        out = os.path.join(HERE, C.val('--out') or 'frames_j1', WHO)
        os.makedirs(out, exist_ok=True)
        for a, b in spans:
            for f in range(a, b + 1):
                p = os.path.join(out, f'f{f:04d}.png')
                if os.path.exists(p) and not C.opt('--redo'):
                    continue
                render(S, f / FPS, p)
                print(f'FRAME {f}', flush=True)


if __name__ == '__main__':
    main()
