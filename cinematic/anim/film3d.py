"""The smooth-3D opening film: cinematic.py's timeline, on the rigged Tripo models.

  blender --background --python anim/film3d.py -- --who f|m [--stills 12,30.5] [--frames 0-3239] [--redo]

Stills go to anim/stills3d/<who>/, frames to anim/frames3d/<who>/ at FPS.
Fades are applied when encoding (anim/encode3d.py), not rendered.
"""
import os
import sys
import math
import types

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy                     # noqa: E402
from mathutils import Matrix, Quaternion, Vector   # noqa: E402
import cinematic as C          # noqa: E402
import vault                   # noqa: E402
import extras                  # noqa: E402
import sky_paint               # noqa: E402
import smooth_look             # noqa: E402
import akcore as ak            # noqa: E402
import tripo_rig               # noqa: E402
import mixamo_clip             # noqa: E402
import hands                   # noqa: E402
import atlas3d                 # noqa: E402
import portal3d                # noqa: E402
import faces                   # noqa: E402
import timeline as TL          # noqa: E402
import glob                    # noqa: E402

argv = C.argv
WHO = C.val('--who', 'f')
FPS = 24
W, H = 1280, 720
HEIGHTS = {'doc': 1.86, 'f': 1.68, 'm': 1.80}
STATE = dict(t=0.0)


def rig_module(key, folder):
    def build(coll, *_):
        rig = tripo_rig.Rig(folder, HEIGHTS[key])
        return dict(arm=rig.arm, face={}, expressions={}, rig=rig, who='doc' if key == 'doc' else 'hero')
    return types.SimpleNamespace(build=build)


sys.modules['doc'] = rig_module('doc', 'dr_dissection')
sys.modules['hero'] = rig_module(WHO, f'radiographer_{WHO}')


# ------------------------------------------------------------------ cinematic.py's character calls, re-pointed
def place(ch, loc, yaw, scale=1.0):
    a, b = ch['arm'], ch['rig'].base * scale
    a.location = Vector(loc)
    a.rotation_euler = (0, 0, math.radians(yaw))
    a.scale = (b, b, b)
    ch['small'] = scale < .95


def speaking(who, t):
    return any(t0 <= t <= t1 and w == who for t0, t1, w, _, _ in C.LINES)


MIXAMO = C.opt('--mixamo')
CLIPS = {}
# walks in the timeline: (start, end, clip, where it starts, which bones it moves).
# The clip's time follows the distance covered, so the feet stay planted at any pace.
WALKS = {
    'doc': [(14.0, 18.2, 'Walking', lambda: C.V(0.3, 21.0, 0), 'all'),
            (18.6, 23.2, 'Walking', lambda: C.V(-0.2, 33.6, 0), 'all'),
            (95.2, 97.0, 'Walking', lambda: C.DOC_PED, 'all'),
            (111.8, 114.8, 'Walking Backwards', lambda: C.DOC_NEAR, 'legs')],
    'hero': [(38.0, 41.0, 'Jogging', None, 'all'),
             (121.6, 124.6, 'Walking', lambda: C.HERO_SPOT + C.V(0.35, -0.35, 0), 'all')],
}
# (start, end, clip, offset into the clip): one-off reactions
ACTS = {'doc': [(105.4, 107.2, 'Laughing', 3.2)], 'hero': [(119.0, 121.5, 'Surprised', 0.0)]}
# the idle leans the spine back a little: tip the head forward to keep the eyeline level
HEAD_FIX = {'doc': 4.2, 'f': 2.5, 'm': 4.7}
BLINK_SEED = {'doc': 1, 'hero': 2}
def load_clips():
    for f in glob.glob(os.path.join(HERE, '..', 'mixamo', '*.fbx')):
        c = mixamo_clip.Clip(f)
        CLIPS[c.name] = c
        print('CLIP', c.name, len(c.frames), 'frames', round(c.duration, 2), 's', flush=True)


def on_side(n, side):
    return n.startswith('Left' if side == 'L' else 'Right')


def is_arm(n):
    return n.startswith(('Left', 'Right')) and not any(x in n for x in ('UpLeg', 'Leg', 'Foot', 'Toe'))


def line_now(who, t):
    return next(((a, b) for a, b, w, _, _ in C.LINES if a <= t <= b and w == who), None)


def mixamo_layers(ch, values, t):
    who = ch['who']
    book = who == 'doc' and t >= 29.3              # the book hand stays on its code pose
    free = {s: values.get(f'upper_arm.{s}') == C.REL.get(f'upper_arm.{s}') and not (book and s == C.G) for s in 'LR'}
    side = lambda n: 'L' if n.startswith('Left') else 'R'

    def idle_w(n):
        if is_arm(n):
            return 1.0 if free[side(n)] else 0.0
        return 0.0 if n in ('Neck', 'Head') else 1.0

    offset = 1.7 if who == 'doc' else 0.0
    tn = STATE.get('tn', t)                        # gestures keep real time where the action is stretched
    layers = [(CLIPS['Breathing Idle'], tn + offset, idle_w)]
    line = line_now(who, t)
    if line:
        env = min(1.0, (t - line[0]) / .3, (line[1] - t) / .3)

        def talk_w(n):
            if is_arm(n):
                return env if free[side(n)] else 0.0
            return env * .45 if 'Spine' in n else 0.0
        layers.append((CLIPS['Talking'], tn - TL.new_of(line[0]) + (3.0 if who == 'doc' else 6.0), talk_w))
    for a, b, name, start, parts in WALKS[who]:
        if a <= t < b + .3:
            env = min(1.0, (t - a) / .2, (b + .3 - t) / .3)
            clip = CLIPS[name]
            if start is None:                      # the run in follows a bent path
                dist = C.hero_run(min(t, b))[2]
            else:
                here, s0 = ch['arm'].location.copy(), start()
                here.z = s0.z = 0
                dist = (here - s0).length
            ct = dist / mixamo_clip.ground_speed(ch['rig'], clip)

            def walk_w(n, env=env, parts=parts):
                if parts == 'legs' and (is_arm(n) or 'Spine' in n):
                    return 0.0
                if parts == 'not_right' and is_arm(n) and side(n) == 'R':      # that hand holds a cane
                    return 0.0
                if book and is_arm(n) and side(n) == C.G:
                    return 0.0
                return env
            layers.append((clip, ct, walk_w))
    for a, b, name, off in ACTS[who]:
        if a <= t < b:
            env = min(1.0, (t - a) / .25, (b - t) / .35)

            def act_w(n, env=env):
                return 0.0 if book and is_arm(n) and side(n) == C.G else env
            layers.append((CLIPS[name], t - a + off, act_w))
    return layers


# palm up for the opening (found with --palm), so the book lies open towards the camera
OPEN_ARM = C.merge(C.arm(C.G, 60, 34, 65), {f'forearm.{C.G}': (65, 90, 0)})


def pose(ch, values):
    t = STATE['t']
    if ch['who'] == 'doc':
        k = C.seg(t, 54.9, 55.4) * (1 - C.seg(t, 65.15, 65.6))
        if k > 0:
            values = dict(values)
            for n, v in OPEN_ARM.items():
                v0 = values.get(n, (0, 0, 0))
                values[n] = tuple(C.lerp(x, y, k) for x, y in zip(v0, v))
    if speaking(ch['who'], t):                     # no mouth yet: let the head carry the delivery
        values = dict(values)
        x, y, z = values.get('head', (0, 0, 0))
        tn = STATE.get('tn', t)
        values['head'] = (x + 2.6 * math.sin(tn * 5.3) + 1.4 * math.sin(tn * 8.1), y + 3 * math.sin(tn * 1.7), z)
    if MIXAMO and not ch.get('small'):
        values = dict(values)
        x, y, z = values.get('head', (0, 0, 0))
        values['head'] = (x + HEAD_FIX.get(ch['who'], HEAD_FIX[WHO]), y, z)
        mixamo_clip.pose_layered(ch['rig'], values, mixamo_layers(ch, values, t))
    else:
        ch['rig'].pose(values, keep_on_floor=not ch.get('small'))
    apply_grips(ch, values, t)
    smooth_pose(ch)


# ------------------------------------------------------------------ smoothing over time
# The timeline switches poses outright in places and the Mixamo layers cut in and out;
# each frame is the weighted mean of the pose a moment either side, so nothing snaps.
SMOOTH = not C.opt('--raw')
KERNEL = [(dt, math.exp(-dt * dt / (2 * .14 ** 2))) for dt in (-.3, -.18, -.08, .08, .18, .3)]


def smoothed(n):
    return is_arm(n) or n in ('Spine', 'Spine1', 'Spine2', 'Neck', 'Head')


def smooth_pose(ch):
    pbs = ch['rig'].arm.pose.bones
    rec = STATE.get('rec')
    if rec is not None:                            # a sample a moment away: just note it
        rec[ch['who']] = {pb.name: pb.rotation_quaternion.copy() for pb in pbs if smoothed(pb.name[len(P_):])}
        return
    acc = STATE.get('acc', {}).get(ch['who']) or []
    for pb in (pbs if acc else ()):
        if not smoothed(pb.name[len(P_):]):
            continue
        q0 = pb.rotation_quaternion.copy()
        s = [x * 1.0 for x in q0]
        tot = 1.0
        for w, qs in acc:
            q = qs.get(pb.name)
            if q is None:
                continue
            sg = 1.0 if q.dot(q0) >= 0 else -1.0
            s = [a + w * sg * b for a, b in zip(s, q)]
            tot += w
        pb.rotation_quaternion = Quaternion(s).normalized()
    if ch['who'] == 'hero' and ch.get('hands') and not ch.get('small'):
        bpy.context.view_layer.update()
        clear_torso(ch)


def gather_samples(S, tn):
    acc = {}
    for dt, w in KERNEL:
        sn = min(max(tn + dt, 0.0), TL.length() - .01)
        ts = TL.old_of(sn)
        STATE['t'], STATE['tn'], STATE['rec'] = ts, sn, {}
        C.apply(S, ts)
        for who, qs in STATE['rec'].items():
            acc.setdefault(who, []).append((w, qs))
    STATE['rec'] = None
    STATE['acc'] = acc


# ------------------------------------------------------------------ faces
def voice_timing():
    """Move the line windows, Doc's laugh and the lieutenants' entrances onto the voices.

    C.LINES are rewritten (in old time) to where each take actually plays, so the
    talking gestures and moods follow the audio; each lieutenant steps out on its word."""
    if not TL.LINES:
        return
    by_t0 = {round(r['t0'], 3): r for r in TL.LINES}
    for i, (t0, t1, who, text, mood) in enumerate(C.LINES):
        r = by_t0.get(round(t0, 3))
        if r:
            C.LINES[i] = (TL.old_of(r['start']), TL.old_of(r['end']), who, text, mood)
    for r in TL.LINES:
        if r['ids'].get('doc', '').endswith('laugh'):
            a = TL.old_of(r['start']) - .1
            ACTS['doc'][:] = [(a, a + 1.8, 'Laughing', 3.2)]
    for ln in faces.SYNC.get(WHO, []):
        s = ''.join(ln['chars']).lower()
        if 'bones' in s and 'organs' in s:
            words = []
            for wd in ('bones', 'muscles', 'vessels', 'brain', 'organs'):
                k = s.index(wd)
                words.append(TL.old_of(ln['start'] + ln['t0'][k]))
            C.LIEUT_WORDS[:] = words
            print('LIEUT_WORDS', [round(w, 2) for w in words], flush=True)


def face(ch, who, t, expr):
    """Mouth from the voice, brows and smile from the line's mood, blinks."""
    fc = ch.get('face3d')
    if fc is None:
        return
    mood = faces.MOODS.get(expr, faces.MOODS['neutral'])
    rec = STATE.get('rec')
    if rec is not None:                            # a sample a moment away: moods ease, not cut
        rec['mood_' + who] = mood
        return
    acc = STATE.get('acc', {}).get('mood_' + who) or []
    if acc:
        tot = 1.0 + sum(w for w, _ in acc)
        mood = tuple((m + sum(w * s[i] for w, s in acc)) / tot for i, m in enumerate(mood))
    tn = STATE.get('tn', t)
    if ch.get('small'):
        fc.set(mood=mood)
        return
    o, wd = faces.speech(WHO, who, tn)
    if expr == 'shouting':
        o = min(1.0, o * 1.3)
    fc.set(open_=o, wide=wd, jaw=o * .9, blink=faces.blink_at(BLINK_SEED.get(who, 2), tn), mood=mood)


# ------------------------------------------------------------------ fingers
# (start, end, grip) per hand; between them a relaxed hand. Hands the Mixamo idle or
# talking clips move keep the clip's own fingers.
GRIP_TIMES = {
    ('doc', 'R'): [(26.6, 29.05, 'open'), (29.05, 999, 'book')],
    ('doc', 'L'): [(23.6, 26.4, 'pinch'), (51.5, 75.6, 'open'), (75.6, 77.0, 'flat'), (81.1, 83.4, 'open'),
                   (109.1, 111.0, 'pinch'), (114.7, 999, 'point')],
    ('hero', 'R'): [(41.1, 43.6, 'point'), (56.8, 65.6, 'open'), (96.0, 103.6, 'fist'), (103.6, 105.6, 'point'),
                    (105.6, 119.0, 'fist'), (119.0, 121.5, 'open'), (127.2, 999, 'pinch')],
    ('hero', 'L'): [(56.8, 65.6, 'open'), (96.0, 119.0, 'fist'), (119.0, 121.5, 'open'), (127.2, 999, 'pinch')],
}


def grip_at(who, side, t, r=.25):
    g = dict(hands.GRIPS['relaxed'])
    for a, b, name in GRIP_TIMES[(who, side)]:
        w = C.clamp((t - a) / r) * C.clamp((b - t) / r)
        if w > 0:
            g = hands.mix(g, hands.GRIPS[name], w)
    if who == 'doc' and side == C.O:                # fingers that never quite stop
        for i, f in enumerate(('Index', 'Middle', 'Ring', 'Pinky')):
            g[f] += 3 * math.sin(t * 1.3 + i * .9)
    return g


def apply_grips(ch, values, t):
    hs = ch.get('hands')
    if hs is None or ch.get('small'):
        return
    who = ch['who']
    for s, side in (('L', 'Left'), ('R', 'Right')):
        held = who == 'doc' and s == C.G and t >= 26.6
        free = MIXAMO and values.get(f'upper_arm.{s}') == C.REL.get(f'upper_arm.{s}') and not held
        if not free:
            hs.apply(side, grip_at(who, s, t))
    bpy.context.view_layer.update()


class Body:
    """The skin itself: is any forearm or hand vertex inside the torso surface?"""

    TORSO = ('Hips', 'Spine', 'Spine1', 'Spine2', 'Neck')

    def __init__(self, rig):
        self.rig, mesh = rig, rig.mesh
        names = {g.index: g.name[len(P_):] for g in mesh.vertex_groups if g.name.startswith(P_)}
        owner = []
        for v in mesh.data.vertices:
            gs = [(g.weight, names.get(g.group, '')) for g in v.groups]
            owner.append(max(gs)[1] if gs else '')
        tv = {i for i, n in enumerate(owner) if n in self.TORSO}
        self.faces = [tuple(p.vertices) for p in mesh.data.polygons if all(i in tv for i in p.vertices)]
        self.arm = {}
        bones = rig.arm.data.bones
        mi = rig.arm.matrix_world.inverted() @ mesh.matrix_world
        for side in ('Left', 'Right'):
            ids = [(i, .012) for i, n in enumerate(owner) if n.startswith(side + 'ForeArm') or n.startswith(side + 'Hand')]
            up = bones[P_ + side + 'Arm']
            a, b = up.head_local, up.tail_local
            for i, n in enumerate(owner):              # the upper arm, away from the armpit
                if n == side + 'Arm':
                    p = mi @ mesh.data.vertices[i].co
                    if (p - a).dot(b - a) / (b - a).length_squared > .4:
                        ids.append((i, .03))     # it rests against the ribs: only a real push-in counts
            self.arm[side] = ids[::3]
        self.used = sorted({i for f in self.faces for i in f})
        remap = {i: k for k, i in enumerate(self.used)}
        self.faces = [tuple(remap[i] for i in f) for f in self.faces]
        print('BODY', len(self.used), 'torso verts', {s: len(v) for s, v in self.arm.items()}, 'arm samples', flush=True)

    def depth(self, sides=('Left', 'Right')):
        """{side: deepest any of its skin goes inside the torso, m (<=0 means clear)}."""
        from mathutils.bvhtree import BVHTree
        dg = bpy.context.evaluated_depsgraph_get()
        ob = self.rig.mesh.evaluated_get(dg)
        me = ob.to_mesh()
        mw = ob.matrix_world
        vs = me.vertices
        bvh = BVHTree.FromPolygons([mw @ vs[i].co for i in self.used], self.faces)
        # inside = boxed in: rays every way round the horizontal all meet the torso
        # (the normals can't be trusted, and the mesh is open at neck, arms and legs)
        dirs = [Vector((math.cos(a), math.sin(a), 0)) for a in (k * math.pi / 4 for k in range(8))]
        out = {}
        for side in sides:
            worst = -1.0
            for i, tol in self.arm[side]:
                p = mw @ vs[i].co
                hits = []
                for d in dirs:
                    h = bvh.ray_cast(p, d, .6)
                    if h[0] is None:
                        break
                    hits.append(h[3])
                else:
                    worst = max(worst, min(hits) - tol)
                    continue
                if worst < 0:
                    loc = bvh.find_nearest(p, .2)
                    if loc[0] is not None:
                        worst = max(worst, -loc[3])
            out[side] = worst
        ob.to_mesh_clear()
        return out


def arm_gap(rig, side, body):
    """Clearance (m) between the forearm/hand skin and the torso; <0 is inside."""
    return -body.depth((side,))[side]


def clear_torso(ch, want=0.0, step=3.0):
    """Swing an upper arm out from the body until the forearm and hand are clear of the chest."""
    rig = ch['rig']
    r0 = ch.get('body') or ch.setdefault('body', Body(rig))
    pb = rig.arm.pose.bones
    moved = False
    for side in ('Left', 'Right'):
        g = arm_gap(rig, side, r0)
        if g >= want:
            continue
        up = pb[P_ + 'Neck'].head - pb[P_ + 'Hips'].head
        across = pb[P_ + 'RightArm'].head - pb[P_ + 'LeftArm'].head
        fwd = up.cross(across).normalized()
        arm = pb[P_ + side + 'Arm']
        h = arm.head.copy()
        sign = None
        for _ in range(10):
            tries = [sign] if sign else [1, -1]
            best = None
            keep = arm.matrix.copy()
            for sg in tries:
                R = Matrix.Translation(h) @ Matrix.Rotation(math.radians(step * sg), 4, fwd) @ Matrix.Translation(-h)
                arm.matrix = R @ keep
                bpy.context.view_layer.update()
                gg = arm_gap(rig, side, r0)
                if best is None or gg > best[0]:
                    best = (gg, sg, arm.matrix.copy())
                arm.matrix = keep
            g, sign, m = best
            arm.matrix = m
            bpy.context.view_layer.update()
            moved = True
            if g >= want:
                break
    return moved


def bone_head(ch, name):
    return ch['rig'].world(name)


def bone_tail(ch, name):
    return ch['rig'].world(name, tail=True)


C.W, C.H = W, H
C.place, C.pose, C.bone_head, C.bone_tail = place, pose, bone_head, bone_tail
C.face = lambda ch, who, t, expr: face(ch, who, t, expr)
_walk, _bob = C.walk, C.bob


def stride(phase):
    # the walk up the corridor covers more ground than the cycle allows: step faster so the feet stay planted
    return phase * 1.65 if STATE['t'] < 18.6 else phase


C.walk = lambda phase, amp=1.0, run=False: _walk(stride(phase), amp, run)
C.bob = lambda phase, amp=1.0, run=False: _bob(stride(phase), amp, run)
# the new heads are bigger: bring the hand to the goggles on his forehead
GOG = [float(x) for x in os.environ.get('GOGGLES', '120,0,100').split(',')]
C.DOC_P['glasses'] = C.merge(C.REL, C.arm(C.O, *GOG, curl=20), {'head': (8, 0, 0)})
C.DOC_P['adjust'] = C.merge(C.REL, C.HOLD, C.arm(C.O, *GOG, curl=20))


# ------------------------------------------------------------------ light that follows the camera
def light_rig(name, col_key='#fff0dc', col_rim='#bcd2ff'):
    out = {}
    for tag, col, size, shadow in (('Key', col_key, 1.4, True), ('Fill', '#ffe4c8', 2.2, False), ('Rim', col_rim, 1.0, False)):
        l = bpy.data.lights.new(f'{name}_{tag}', 'AREA')
        l.size, l.color, l.volume_factor, l.use_shadow = size, ak.lin(col)[:3], 0.0, shadow
        o = bpy.data.objects.new(l.name, l)
        bpy.context.scene.collection.objects.link(o)
        out[tag] = o
    return out


def aim_rig(rig, head, cam, key):
    to_cam = (cam - head)
    to_cam.z = 0
    to_cam.normalize()
    side = Vector((to_cam.y, -to_cam.x, 0))
    for tag, off, e in (('Key', to_cam * 1.7 + side * 1.5 + Vector((0, 0, .85)), key),
                        ('Fill', to_cam * 2.2 - side * 1.7 + Vector((0, 0, -.1)), key * .3),
                        ('Rim', -to_cam * 1.8 - side * .9 + Vector((0, 0, .8)), key * 1.7)):
        o = rig[tag]
        o.data.energy = e
        o.location = head + off
        o.rotation_euler = (head - o.location).to_track_quat('-Z', 'Y').to_euler()


def new_light(name, kind, loc, energy, col, target=None, volume=0.0, shadow=False):
    l = bpy.data.lights.new(name, kind)
    l.energy, l.color, l.volume_factor, l.use_shadow = energy, ak.lin(col)[:3], volume, shadow
    o = bpy.data.objects.new(name, l)
    o.location = Vector(loc)
    if target is not None:
        o.rotation_euler = (Vector(target) - o.location).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.collection.objects.link(o)
    return o


def haze_box(name, x, y0, y1, h, mat, at=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-x, y0, 0), (x, y0, 0), (x, y1, 0), (-x, y1, 0), (-x, y0, h), (x, y0, h), (x, y1, h), (-x, y1, h)], [],
                   [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    o.location = at
    bpy.context.scene.collection.objects.link(o)
    return o


def emission_of(m):
    return next(n for n in m.node_tree.nodes if n.type == 'EMISSION')


def restyle_portal(S):
    for i in range(5):
        emission_of(bpy.data.materials[f'PortalRing{i}']).inputs['Strength'].default_value = .85
    m = bpy.data.materials['PortalCore']
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out, emi = nt.nodes.new('ShaderNodeOutputMaterial'), nt.nodes.new('ShaderNodeEmission')
    tc, noise, ramp = nt.nodes.new('ShaderNodeTexCoord'), nt.nodes.new('ShaderNodeTexNoise'), nt.nodes.new('ShaderNodeValToRGB')
    noise.noise_dimensions = '4D'
    noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 2.6, 7.0
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = .32, .72
    ramp.color_ramp.elements[0].color = ak.lin('#0c0420')
    ramp.color_ramp.elements[1].color = ak.lin('#7a2cc4')
    nt.links.new(tc.outputs['Object'], noise.inputs['Vector'])
    nt.links.new(noise.outputs[0], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs[0], emi.inputs['Color'])
    nt.links.new(emi.outputs[0], out.inputs['Surface'])
    emi.inputs['Strength'].default_value = .8
    S.portal_w = noise.inputs['W']


def cloak(mb, base, h, lean, hood_tilt, mat):
    """A broad-shouldered hooded cloak, falling in a wide hem: still nobody in particular."""
    import numpy as np
    rings = []
    for t, r in ((0.0, 0.66), (0.14, 0.56), (0.42, 0.44), (0.66, 0.44), (0.76, 0.52), (0.81, 0.47), (0.86, 0.22)):
        rings.append([Vector((base.x + lean * t + math.cos(a) * r, base.y + math.sin(a) * r * .62, base.z + h * t))
                      for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)])
    mb.add(ak.loft(rings, closed=True, cap_end=True), mat)
    hc = Vector((base.x + lean * .95, base.y, base.z + h * .9))
    mb.add(ak.uv_sphere(hc, (.2, .21, .24), segs=20, rings=12), mat)
    mb.add(ak.tube([hc + Vector((0, .08, .1)), hc + Vector((lean * .2, .2, .3 + hood_tilt))], [.16, .015], ring=12, per=4), mat)


extras._cloak = cloak


def restyle_lieutenants(S):
    """Five anonymous outlines against a lit haze: the figures stay pure black."""
    O = extras.LIEUT_STAGE
    wall = bpy.data.meshes.new('LieutWall')
    wall.from_pydata([(-24, 10, -1), (24, 10, -1), (24, 10, 14), (-24, 10, 14)], [], [(0, 1, 2, 3)])
    m = ak.flat('LieutWall', '#6a6090', .55)
    nt = m.node_tree
    e = emission_of(m)
    tc, nz, rp = nt.nodes.new('ShaderNodeTexCoord'), nt.nodes.new('ShaderNodeTexNoise'), nt.nodes.new('ShaderNodeValToRGB')
    nz.inputs['Scale'].default_value, nz.inputs['Detail'].default_value = .22, 7.0
    rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = .34, .68
    rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = ak.lin('#12101e'), ak.lin('#8a7cae')
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    nt.links.new(nz.outputs[0], rp.inputs['Fac'])
    nt.links.new(rp.outputs[0], e.inputs['Color'])
    wall.materials.append(m)
    w = bpy.data.objects.new('LieutWall', wall)
    w.location = O
    bpy.context.scene.collection.objects.link(w)
    v = bpy.data.materials['TombHaze'].copy()
    v.name = 'LieutHazeVol'
    next(n for n in v.node_tree.nodes if 'Density' in n.inputs).inputs['Density'].default_value = .09
    haze_box('LieutHazeBox', 12, 0.5, 9.5, 7, v, at=O)


def build():
    extras._sky_image = sky_paint.load
    S = C.build()
    smooth_look.apply(S.v)
    sc = bpy.context.scene
    S.corridor = [o for o in sc.objects if o.type == 'LIGHT' and o.hide_render and o.name != 'PortalLight']
    # the shaft and the mural stay lit in every shot: they are seen through the open door
    S.tomb = [o for o in sc.objects if o.type == 'LIGHT' and not o.hide_render
              and o.name not in ('AtlasLight', 'Oculus', 'MuralFill', 'PortalLight')]
    S.portal['light'].hide_render = False
    M = S.v['M']
    new_light('TombFill', 'POINT', (0, 39, 5.4), 420, '#e8e4dc')
    S.door_key = new_light('DoorKey', 'POINT', (1.3, 28.5, 3.0), 150, '#ffdcb0')
    S.door_spill = new_light('DoorSpillLight', 'SPOT', (0, 34.2, 3.0), 0, '#ffe2b4', target=(0, 20, 0.4), volume=1.1, shadow=True)
    S.door_spill.data.spot_size, S.door_spill.data.shadow_soft_size = math.radians(58), .5
    haze_box('CorridorHaze', 3.6, 18.0, 32.5, 5.2, bpy.data.materials['TombHaze'])
    restyle_portal(S)
    S.portal3d = portal3d.Portal(S.portal, S.portal['root'].users_collection[0])
    S.doc['face3d'] = faces.Face(S.doc['rig'], 'dr_dissection', 'doc')
    S.hero['face3d'] = faces.Face(S.hero['rig'], f'radiographer_{WHO}', 'hero')
    voice_timing()
    S.book =atlas3d.Book(S.v['atlas'].users_collection[0], S.v['M'])
    S.flutter = atlas3d.Flutter(S.pages['obs'])
    for ch_ in (S.doc, S.hero):
        ch_['hands'] = hands.Hands(ch_['rig'])
    restyle_lieutenants(S)
    for n in bpy.data.materials['NightSky'].node_tree.nodes:
        if n.type == 'TEX_IMAGE':
            n.interpolation = 'Cubic'
        elif n.type == 'EMISSION':
            n.inputs['Strength'].default_value = 2.3
    p = next(n for n in M['page'].node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    p.inputs['Emission Color'].default_value = ak.lin('#ffc860')
    S.page_glow = p.inputs['Emission Strength']
    g = M['glow_gold']
    g.use_nodes = True
    g.node_tree.nodes.clear()
    go, ge = g.node_tree.nodes.new('ShaderNodeOutputMaterial'), g.node_tree.nodes.new('ShaderNodeEmission')
    ge.inputs['Color'].default_value, ge.inputs['Strength'].default_value = ak.lin('#ffc050'), 2.5
    g.node_tree.links.new(ge.outputs[0], go.inputs['Surface'])
    S.sky_sprites = list(S.pages['glows']) + [o for row in S.trails for o in row]
    S.oculus_e = S.v['chamber']['oculus'].data.energy
    S.atlas_light = bpy.data.objects['AtlasLight']
    S.rig_d, S.rig_h = light_rig('Doc'), light_rig('Hero')
    S.sprites = [o for o in sc.objects if o.get('px_sprite') and o not in S.sky_sprites]
    r = sc.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100
    r.film_transparent, r.filter_size = False, 1.5
    r.image_settings.file_format, r.image_settings.color_mode = 'PNG', 'RGB'
    sc.eevee.taa_render_samples = 32
    return S


def apply(S, tn):
    """Set the scene for film time tn (the voiced clock); the action runs on old time."""
    STATE['acc'] = {}
    if SMOOTH:
        gather_samples(S, tn)
    t = TL.old_of(tn)
    STATE['t'], STATE['tn'] = t, tn
    C.apply(S, t)
    STATE['acc'] = {}
    # the banded light shapes come back on through the timeline: real light does this job now
    for o in S.sprites:
        o.hide_render = True
    ch = S.v['chamber']
    ch['beam'].hide_render = ch['dust'].hide_render = True
    sky = 67.0 <= t < 75.0
    for o in S.pages['glows'] if sky else S.sky_sprites:
        o.hide_render = True
    if sky:
        for row in S.trails:
            for o in row:
                o.scale = tuple(x * .3 for x in o.scale)
        for o in S.pages['obs']:
            o.scale = tuple(x * .55 for x in o.scale)
    S.page_glow.default_value = 2.2 if sky else 0.0
    S.portal_w.default_value = t * .55
    S.portal['light'].data.energy *= .3 * (1 + .18 * math.sin(t * 9.1) + .1 * math.sin(t * 23.7))
    S.portal3d.update(STATE['tn'])
    S.v['spill'].hide_render = True
    open_k = C.seg(t, 12.0, 14.6)
    S.door_spill.data.energy = 2600 * open_k
    S.door_key.data.energy = C.lerp(150, 60, open_k)
    book = S.v['atlas']
    if t >= 29.3:
        book.scale = tuple(x * .8 for x in book.scale)
    d, h = S.doc, S.hero
    open_k = place_book(S, t)
    S.v['atlas_glow'].hide_render = True           # the book's own light does this now
    if 55.0 <= t < 57.0:                           # the book opening, framed on the book
        at = S.book.root.matrix_world.translation.lerp(bone_head(d, 'head'), .3)
        out = h['arm'].location - d['arm'].location
        out.z = 0
        out.normalize()
        side = Vector((out.y, -out.x, 0))
        k = C.seg(t, 55.0, 57.0)
        C.set_cam(S, at + out * C.lerp(1.5, 1.05, k) + side * .35 + Vector((0, 0, .34)), at, 42)
    elif 126.4 <= t < 129.0:                       # the page reaches the radiographer: seen from in front
        to = C.STONE - C.HERO_STONE
        to.z = 0
        to.normalize()
        side = Vector((to.y, -to.x, 0))
        C.set_cam(S, C.HERO_STONE + to * 1.5 + side * 1.1 + Vector((0, 0, 1.5)), bone_head(h, 'head') + Vector((0, 0, -.22)), 38)
    if WHO == 'm' and 100.6 <= t < 103.0:          # he is tall enough for his head to fill this close-up of Doc
        for o in h['arm'].children_recursive:
            o.hide_render = True
    cam = S.cam.location
    in_corridor = cam.y < 31.5 and abs(cam.x) < 30
    for o in S.corridor:
        o.hide_render = not in_corridor
    for o in S.tomb:
        o.hide_render = in_corridor
    root = S.book.root.matrix_world
    face = (root.to_3x3() @ Vector((0, -1, 0))).normalized()
    S.atlas_light.location = root.translation + face * .3 + Vector((0, 0, .1))
    S.atlas_light.data.energy = (6 + 10 * open_k) if not S.book.back.hide_render else 0
    S.atlas_light.data.color = (1.0, .82, .5)
    if not sky:
        S.page_glow.default_value = .5 * open_k
    fly_pages(S, t)
    S.portal['light'].hide_render = False
    for ch_, rig in ((d, S.rig_d), (h, S.rig_h)):
        vis = not ch_['arm'].children_recursive[0].hide_render
        key = 24.0 if vis and not in_corridor else 0.0
        head = ch_['rig'].world('head')
        aim_rig(rig, head, cam.copy(), key)
        for o in rig.values():
            o.hide_render = key == 0
    bpy.context.view_layer.update()


def book_open(t):
    """(cover 0..1+, [leaf turns]) for time t."""
    shut = 1 - C.seg(t, 65.2, 65.5)
    x = C.clamp((t - 55.45) / .5)
    cover = (1 + 2.70158 * (x - 1) ** 3 + 1.70158 * (x - 1) ** 2) if x > 0 else 0.0     # ease out, a little overshoot
    leaves = [C.ease((t - (55.95 + i * .09)) / .32) * shut for i in range(atlas3d.LEAVES)]
    return cover * shut, leaves


def hand_frame(S):
    """Where the Atlas sits on Doc's open palm: a matrix without scale."""
    c, n, d, a = S.doc['hands'].palm('Right')
    yb = -n
    zb = (d - yb * d.dot(yb)).normalized()
    xb = yb.cross(zb)
    m = Matrix((xb, yb, zb)).transposed().to_4x4()
    m.translation = c
    return m, n


def place_book(S, t):
    old = S.v['atlas']
    vis = not old.hide_render
    old.hide_render = True
    S.book.show(vis)
    s = old.scale.x
    if t >= 27.8:
        m, n = hand_frame(S)
        m.translation = m.translation + n * (.024 + atlas3d.D / 2 * s)
        k = C.seg(t, 27.8, 29.3)
        if k < 1:
            f = old.matrix_world.normalized()
            loc = f.translation.lerp(m.translation, k)
            q = f.to_quaternion().slerp(m.to_quaternion(), k)
            m = q.to_matrix().to_4x4()
            m.translation = loc
            s = C.lerp(1.0, .8, k)
        S.book.root.matrix_world = m @ Matrix.Scale(s, 4)
    else:
        S.book.root.matrix_world = old.matrix_world
    cover, leaves = book_open(t)
    S.book.open(cover, leaves)
    return min(1.0, cover) if 55.4 <= t < 65.5 else 0.0


def fly_pages(S, t):
    """Pages peel off the open book into the orbit; every loose page ripples."""
    spot = S.book.page_spot()
    sq = spot.to_quaternion()
    up = (spot.to_3x3() @ Vector((0, -1, 0))).normalized()
    for i, ob in enumerate(S.pages['obs']):
        if ob.hide_render:
            continue
        born = 56.6 + i * .05
        u = (t - born) / .55
        if 0 <= u < 1 and t < 65.0:
            k = C.ease(u)
            q = sq.slerp(ob.rotation_euler.to_quaternion(), k)
            ob.location = spot.translation.lerp(ob.location, k) + up * (.12 * math.sin(math.pi * k))
            ob.rotation_euler = q.to_euler()
            ob.scale = (C.lerp(.85, 1, k),) * 3
        if 65.0 <= t < 67.0:
            through_oculus(S, i, ob, t)
        amp = .35 if 124.0 <= t < 126.4 else 1.0
        S.flutter.bend(i, t, amp)
    if t >= 127.2:
        hold_page(S, t)


OCULUS = Vector((C.PED.x, C.PED.y, vault.ROOM['h']))    # the hole in the ceiling, about 1 m across


def orbit_at(S, i, t):
    """Where page i is on its orbit round Doc at time t (cinematic.py's orbit, without the burst)."""
    q = S.page_seed[i]
    u = t - (56.6 + i * .05)
    r = C.lerp(.15, q['r1'], C.ease(u / 1.4))
    a = q['a0'] + u * q['w']
    return C.DOC_PED + Vector((0, 0, 1.2)) + Vector((math.cos(a) * r, math.sin(a) * r, C.lerp(.1, q['h1'], C.ease(u / 1.4))))


def through_oculus(S, i, ob, t):
    """The burst: each page leaves its orbit, spirals in under the oculus and shoots up through it."""
    q = S.page_seed[i]
    start = 65.0 + (i * 7 % 36) * .035
    if t < start:
        ob.location = orbit_at(S, i, t)
        return
    dur = 1.05 + (i % 5) * .06
    x = min(1.0, (t - start) / dur)
    p0 = orbit_at(S, i, start)
    rel = p0 - OCULUS
    r_s, th = Vector((rel.x, rel.y)).length, math.atan2(rel.y, rel.x)
    r_end = .12 + (i % 6) * .08                    # inside the hole, never more than .55 m out
    r = C.lerp(r_s, r_end, C.ease(x / .62))
    th += (2.4 if q['w'] > 0 else -2.4) * x
    z = p0.z + (OCULUS.z + 2.5 - p0.z) * x ** 1.7
    ob.location = Vector((OCULUS.x + math.cos(th) * r, OCULUS.y + math.sin(th) * r, z))
    sp = ob['spin']
    ob.rotation_euler = (sp[0] * t * 4, sp[1] * t * 4, th + math.pi / 2)
    ob.hide_render = z > OCULUS.z + 1.5


def hold_page(S, t):
    """The last page, pinched at its two edges by the radiographer."""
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
    if ya.dot(head - mid) > 0:                     # the printed side (-Y) faces her
        xa, ya = -xa, -ya
    m = Matrix((xa, ya, za)).transposed().to_4x4()
    m = m @ Matrix.Rotation(math.radians(-28 if ya.dot(head - mid) < 0 else 28), 4, 'X')   # top tipped away, so she reads down onto it
    m.translation = mid + za * .02 - (head - mid).normalized() * .03
    k = C.seg(t, 127.2, 127.8)
    q = ob.rotation_euler.to_quaternion().slerp(m.to_quaternion(), k)
    ob.location = ob.location.lerp(m.translation, k)
    ob.rotation_euler = q.to_euler()
    bow = math.sqrt(max(0.0, 3 * gap * (.2 - gap) / 8)) * k
    S.flutter.bend(0, t, .25 * (1 - k) + .03, bow=-bow)
    S.PAGE_GAP = gap


def render(S, t, path):
    apply(S, t)
    sc = bpy.context.scene
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def search_goggles(S):
    rig, base = S.doc['rig'], S.doc['rig'].base
    S.doc['arm'].location, S.doc['arm'].rotation_euler = (0, 0, 0), (0, 0, 0)
    S.doc['arm'].scale = (base, base, base)
    rig.pose({})
    head = rig.world('head')
    top = rig.world('head', tail=True)
    h = (top - head).length
    goal = head + Vector((-.32 * h, -.62 * h, .62 * h))         # his right lens, in front of the forehead
    best = None
    for ux in range(60, 171, 10):
        for uz in range(-30, 91, 15):
            for fx in range(70, 156, 10):
                rig.pose(C.merge(C.REL, C.arm(C.G, ux, uz, fx, curl=20)), keep_on_floor=False)
                hand = (rig.world('hand.R') + rig.world('hand.R', tail=True)) / 2
                elbow = rig.world('forearm.R')
                # the elbow should stay out to the side and below the hand, not across the face
                e = (hand - goal).length + (.25 if elbow.x > -.08 else 0) + (.2 if elbow.z > hand.z else 0)
                if best is None or e < best[0]:
                    best = (e, ux, uz, fx)
    print('GOGGLE_BEST', best, flush=True)


P_ = 'mixamorig:'


def scan_clipping(S):
    """Times where the radiographer's forearms or hands go inside the chest."""
    rig = S.hero['rig']
    body = S.hero.get('body') or S.hero.setdefault('body', Body(rig))
    t = 38.0
    while t < 135.0:
        apply(S, t)
        if not S.hero['arm'].children_recursive[0].hide_render and not S.hero.get('small'):
            dp = body.depth()
            m = max((round(v, 3), k[0]) for k, v in dp.items())
            if m[0] > 0.0:
                print('CLIP', round(t, 2), m, flush=True)
        t += .25


SNAP_BONES = ('Arm', 'ForeArm', 'Hand')


def scan_snaps(S, t0=0.0, t1=135.0):
    """Frames where an arm bone swings faster than a person would move it."""
    prev = {}
    f = int(t0 * FPS)
    while f < t1 * FPS:
        t = f / FPS
        apply(S, t)
        for who, ch in (('doc', S.doc), ('hero', S.hero)):
            if ch['arm'].children_recursive[0].hide_render:
                prev.pop(who, None)
                continue
            mw, pb = ch['rig'].arm.matrix_world, ch['rig'].arm.pose.bones
            now = {}
            for side in ('Left', 'Right'):
                for b in SNAP_BONES:
                    p = pb[P_ + side + b]
                    now[side[0] + b] = (mw.to_3x3() @ (p.tail - p.head)).normalized()
            if who in prev:
                worst = max((math.degrees(now[k].angle(prev[who][k], 0)), k) for k in now)
                if worst[0] > 9.0:
                    print('SNAP', who, round(t, 3), round(worst[0], 1), worst[1], flush=True)
            prev[who] = now
        f += 1


def search_palm(S):
    """A forearm twist that turns Doc's book hand palm-up, the book in front of his chest."""
    d = S.doc
    C.place(d, C.DOC_PED, 0)
    best = []
    for ux in range(20, 71, 10):
        for uz in (20, 34, 48):
            for fx in range(50, 111, 15):
                for tw in range(-180, 180, 15):
                    vals = C.merge(C.REL, C.arm(C.G, ux, uz, fx), {f'forearm.{C.G}': (fx, tw, 0)})
                    d['rig'].pose(vals, keep_on_floor=False)
                    c, n, dd, a = d['hands'].palm('Right')
                    chest = d['rig'].world('spine', tail=True)
                    e = -n.z + abs(c.z - (chest.z - .12)) * 2 + max(0, .25 - (c - chest).length) * 3 + abs(dd.z) * .5
                    best.append((round(e, 3), ux, uz, fx, tw, round(n.z, 2)))
    best.sort()
    print('PALM_BEST', best[:8], flush=True)


def step_cues(S):
    """Footstep sounds where the radiographer's feet actually land, written into timing.json."""
    rig, out = S.hero['rig'], []
    for a, b, *_ in WALKS['hero']:
        prev, t = None, a
        while t < b + .2:
            apply(S, t)
            mw = rig.arm.matrix_world
            z = [(mw @ pb.head).z for pb in rig.feet]
            low = 0 if z[0] < z[1] else 1
            if prev is not None and low != prev and (not out or t - out[-1] > .25):
                out.append(round(t, 3))
            prev, t = low, t + 1 / 120
    C.CUES[:] = [c for c in C.CUES if c[1] != 'step'] + [(t, 'step') for t in out]
    C.write_timing()
    print('STEPS', len(out), out, flush=True)


def main():
    S = build()
    if MIXAMO:
        load_clips()
        if C.opt('--steps'):
            step_cues(S)
            return
    if C.opt('--clip'):
        scan_clipping(S)
        return
    if C.opt('--snaps'):
        scan_snaps(S, *[float(x) for x in (C.val('--span') or '0-135').split('-')])
        return
    if C.opt('--palm'):
        search_palm(S)
        return
    if C.opt('--search'):
        search_goggles(S)
        return
    if C.val('--stills'):
        out = os.path.join(HERE, 'stills_mixamo' if MIXAMO else 'stills3d', WHO)
        os.makedirs(out, exist_ok=True)
        for s in C.val('--stills').split(','):
            t = float(s)
            render(S, t, os.path.join(out, f't{t:06.1f}.png'))
            print(f'STILL {t}', flush=True)
    if C.val('--frames'):
        spans = [tuple(int(x) for x in r.split('-')) for r in C.val('--frames').split(',')]
        out = os.path.join(HERE, C.val('--out') or ('frames_mixamo' if MIXAMO else 'frames3d'), WHO)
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
