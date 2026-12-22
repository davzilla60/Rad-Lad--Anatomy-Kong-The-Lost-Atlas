"""Tutorial Scenes 7-8, "The giant of Fossil Falls" and "Jasper's little trick": the 3D
cutscene at the end of the playable tutorial, on the ridge overlooking Fossil Falls.

  blender --background --python anim/overlook3d.py -- --who f|m [--stills 9,37.5] [--frames 0-3451] [--out frames_j78] [--redo]
  blender --background --python anim/overlook3d.py -- --who f --portrait [--frames a-b]   Jasper's panel portrait

Same rigs, faces, hands, cane and mug as Scene 1 (jasper3d.py); the vault is hidden
and the overlook set (sets/overlook.py) is built away from it. The clock, lines and
beats come from voice/jasper78_schedule.json (jasper78_mix.py), from the user's script.

The trick: he lifts the stick, strikes the ground and is gone (frames_j78_gone/ holds the same
frames without him; encode_j78.py dissolves one into the other in gold dust, using
frames_j78_gone/<who>/where.json). His hands really hold the stick and the mug: hold_stick and
hold_mug move the prop, and arm_to brings the arm to it.

The portrait pass: from then on Jasper talks from a dialogue panel. The panel's portrait is a second
render of him, animated (mouth on the voice, blinks, brows, a lean toward us, a wink),
with nothing else in it and a transparent background; encode_j78.py lays it into the
panel. It doesn't depend on the radiographer, so it is rendered once (frames_j78p/).
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'sets'))
import jasper3d as J                            # noqa: E402  (builds nothing on import)
import overlook as OV                           # noqa: E402
import bpy                                      # noqa: E402
from mathutils import Matrix, Quaternion, Vector            # noqa: E402

F, C, faces = J.F, J.C, J.faces
WHO = F.WHO
V = C.V
FPS = 24

VOICE = os.path.join(HERE, '..', 'voice')
with open(os.path.join(VOICE, 'jasper78_schedule.json'), encoding='utf-8') as f:
    SCHED = json.load(f)
LENGTH, B = SCHED['length'], SCHED['beats']
ROWS = SCHED['lines']
LINES = [(r['start'], r['end'], r['who'], r['text'], r['mood']) for r in ROWS]
WHERE = [r['where'] for r in ROWS]
with open(os.path.join(VOICE, 'jasper78_lipsync.json'), encoding='utf-8') as f:
    SYNC = json.load(f)
FADES = [(0.0, 1.4, 'in'), (LENGTH - 1.2, LENGTH, 'out')]
O = V(600.0, 0.0, 0.0)                          # where the overlook is built (away from the vault)
L = lambda x, y, z=0.0: O + V(x, y, z)          # local -> world

# ------------------------------------------------------------------ where everyone stands (local x, y)
J_START, J_MARK = (-3.7, -1.7), (-.8, 1.0)
H_START, H_MARK = (-4.7, -3.5), (.35, .1)
WALK = (2.4, B['stop'])                         # they come up the path while we look at the view
OUT = V(.12, 1, 0)                              # the way the view is
PATH_DOWN = V(5.0, 4.3, 0).normalized()         # where the path goes on, down into the valley
SCENE8 = B['scene8']
TAP = B['tap']
VANISH = (TAP + .10, TAP + 1.0)                 # he turns to gold dust, boots first
HER_SHOT = TAP + 1.3                            # then the cut to her, alone
FREEZE = TAP + 1.6                              # his body's clock stops (he is gone by then)
PANEL = (B['panel_up'] - .1, B['panel_down'] + .7)
ln_idx = lambda n: LINES[n]


def line_at(t, who=None):
    for a, b, w, text, mood in LINES:
        if a - .25 <= t <= b + .5 and (who is None or w == who):
            return a, b, w, text, mood
    return None


def P2(xy):
    return L(xy[0], xy[1])


def walk_pos(a, b, t):
    k = C.clamp((t - WALK[0]) / (WALK[1] - WALK[0]))
    k = C.ease(k) * .25 + k * .75
    return P2(a).lerp(P2(b), k)


def yaw_dir(src, d):
    return C.yaw_to(src, src + d)


# ------------------------------------------------------------------ build
def build():
    S = J.build()
    # this scene's script replaces Scene 1's
    C.LINES[:] = LINES
    faces.SYNC = SYNC
    keep = set()
    for ch in (S.hero, S.jas):
        keep.add(ch['arm'])
        keep.update(ch['arm'].children_recursive)
    keep.update([S.cane, S.mug, S.cam])
    for rig in (S.rig_h, S.rig_j):
        keep.update(rig.values())
    for o in bpy.context.scene.objects:
        if o not in keep:
            o.hide_render = True
    S.old = [o for o in bpy.context.scene.objects if o not in keep]
    coll = bpy.data.collections.new('Overlook')
    bpy.context.scene.collection.children.link(coll)
    S.ov = OV.build(coll, O)
    S.set_obs = list(coll.objects)
    S.cam.data.clip_end = 5000
    S.cam.data.clip_start = .05
    bpy.context.view_layer.update()
    # the ridge's real height under the feet
    rid = S.ov['ridge']
    S.ground_bvh = rid
    # walking clips for this scene
    F.WALKS['hero'] = [(WALK[0], WALK[1], 'Walking', lambda: P2(H_START), None)]
    F.WALKS['jasper'] = [(WALK[0], WALK[1], 'Walking', lambda: P2(J_START), 'not_right')]
    F.ACTS['hero'], F.ACTS['jasper'] = [(TAP + .25, TAP + 2.6, 'Surprised', 0.0)], []
    F.GRIP_TIMES[('hero', 'R')] = []
    F.GRIP_TIMES[('hero', 'L')] = []
    F.GRIP_TIMES[('jasper', 'R')] = [(-1, 999, 'fist')]
    F.GRIP_TIMES[('jasper', 'L')] = [(B['unhook'] + .3, B['rehook'] if 'rehook' in B else 42.0, 'fist')]
    S.tea = tea_disc(S)
    S.wink = add_wink(S.jas)
    S.spark = spark_parts(coll)
    # the portrait camera's own lights (only in that pass)
    S.port_rig = F.light_rig('Portrait', '#fff2dc', '#ffd8a0')
    for o in S.port_rig.values():
        o.hide_render = True
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    print('OVERLOOK built', len(LINES), 'lines', LENGTH, 's', flush=True)
    return S


def feet_z(S, p):
    """Height of the ridge's surface (world) under world point p."""
    ob = S.ground_bvh
    mi = ob.matrix_world.inverted()
    ok, loc, n, i = ob.ray_cast(mi @ V(p.x, p.y, 50.0), V(0, 0, -1))
    return (ob.matrix_world @ loc).z if ok else 0.0


def add_wink(ch):
    """A one-eyed blink (his left eye, our right) from the face's Blink key."""
    rig = ch['rig']
    mesh = rig.mesh
    kb = mesh.data.shape_keys.key_blocks
    basis, blink = kb['Basis'], kb['Blink']
    mk = faces.MARKS['jasper']
    mx = mk['mouth'][0]
    M = rig.arm.matrix_world.inverted() @ mesh.matrix_world
    w = mesh.shape_key_add(name='Wink', from_mix=False)
    for i, v in enumerate(mesh.data.vertices):
        p = M @ v.co
        k = 1.0 if p.x > mx else 0.0
        w.data[i].co = basis.data[i].co.lerp(blink.data[i].co, k * 1.15)
    w.slider_max = 1.5
    w.value = 0
    return w


def spark_parts(coll):
    m = bpy.data.materials.new('SparkGold')
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    e = nt.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value = (1.0, .72, .22, 1)
    e.inputs['Strength'].default_value = 14.0
    nt.links.new(e.outputs[0], o.inputs['Surface'])
    obs = []
    for k in range(9):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0)
        s = bpy.context.object
        s.name = f'Spark{k}'
        s.data.materials.append(m)
        for c in list(s.users_collection):
            c.objects.unlink(s)
        coll.objects.link(s)
        s.visible_shadow = False
        s.hide_render = True
        obs.append(s)
    li = bpy.data.lights.new('SparkLight', 'POINT')
    li.color, li.energy, li.shadow_soft_size, li.use_shadow = (1.0, .78, .35), 0.0, .05, False
    lo = bpy.data.objects.new('SparkLight', li)
    coll.objects.link(lo)
    return dict(obs=obs, light=lo)


# ------------------------------------------------------------------ poses
REL = C.REL
CANE_R = J.CANE_R
MUG_HOLD = C.arm('L', 28, 22, 92)              # the mug in front of his chest
HIP_L = C.arm('L', -12, 26, 40)                # hand to the mug on his hip
POINT_R = C.arm('R', 84, 4, 6)
MUG_SCALE = 1.45                 # stick out at arm's length, down the path


def stick_beat(t):
    """(how far the stick is raised 0..1, the weight of the blow 0..1)"""
    if t < TAP - 1.45 or t > TAP + 1.2:
        return 0.0, 0.0
    if t < TAP:
        up = .9 * C.seg(t, TAP - 1.4, TAP - .65) + .1 * C.seg(t, TAP - .5, TAP - .22)      # up, a beat, a last inch
        down = C.clamp((t - TAP + .2) / .2)
        return up * (1 - down ** 2), down ** 2
    u = t - TAP
    return .07 * math.exp(-u * 9) * abs(math.sin(u * 17)), 1 - C.seg(t, TAP + .15, TAP + .8)


def sip_at(t):
    """0..1: the mug from his chest to his lips, and down again."""
    return C.seg(t, B['sip'] - .95, B['sip'] + .05) * (1 - C.seg(t, B['lower'], B['lower'] + .95))


def sip_tilt(t):
    """0..1: how far the mug is tipped: a first sip, then three good gulps."""
    a, b = B['mug'], B['lower']
    k = .3 * C.seg(t, a - .15, a + .3)
    for i in range(3):
        k += .23 * C.seg(t, a + .5 + i * .85, a + 1.0 + i * .85)
    return k * (1 - C.seg(t, b - .3, b + .3))


def jasper_state(t):
    """(location, yaw, code pose, spine lean, mood, mug: 'hip'|'hand'|'sip' weight)"""
    p = C.merge(REL, CANE_R, {'head': (4, 0, 0)})
    lean = 7.0
    loc = walk_pos(J_START, J_MARK, t)
    jm = P2(J_MARK)
    hm = P2(H_MARK)
    out = yaw_dir(jm, OUT)
    to_her = C.yaw_to(jm, hm)
    if t < WALK[1]:
        yaw = C.yaw_to(P2(J_START), jm)
        yaw = C.ang_lerp(yaw, out, C.seg(t, WALK[1] - .5, WALK[1] + .6))
    else:
        yaw = out
        # from her first question on he turns halfway to her, and further in Scene 8
        yaw = C.ang_lerp(yaw, C.ang_lerp(out, to_her, .55), C.seg(t, LINES[1][0] - .6, LINES[1][0] + .4))
        yaw = C.ang_lerp(yaw, C.ang_lerp(out, to_her, .85), C.seg(t, SCENE8 - .8, SCENE8 + .6))
    # the mug: unhooked as he stops, held, the sip on the name, lowered, hooked back on
    mug = 'hip'
    k_hold = C.take(t, B['unhook'], B['rehook'], .7)
    if k_hold > 0:
        k_hip = max(C.take(t, B['unhook'] - .1, B['unhook'] + .6, .3), C.take(t, B['rehook'] - .7, B['rehook'] + .1, .3))
        p = C.mix(p, C.merge(p, HIP_L), k_hip)
        p = C.mix(p, C.merge(p, MUG_HOLD), k_hold * (1 - k_hip))
        mug = 'hand' if B['unhook'] + .35 <= t <= B['rehook'] - .35 else 'hip'
    k = C.take(t, B['sip'] - .5, B['lower'] + .2, .45)
    sipk = 0.0
    if k > 0:
        p = C.mix(p, C.merge(p, {'head': (-2 - 13 * sip_tilt(t), 0, 0)}), k)
        lean = C.lerp(lean, 2.0, k)
        sipk = C.ease(k)
    # "Ahhh, Fossil Falls!": he straightens, fond
    k = C.take(t, LINES[0][0] - .4, LINES[0][0] + 4.0, .8)
    lean -= 5 * k
    # BUT!: points down the path with his stick
    k = C.take(t, B['point'], B['point'] + 2.4, .45)
    if k > 0:
        yaw = C.ang_lerp(yaw, yaw_dir(jm, PATH_DOWN), k * .8)
        p = C.mix(p, C.merge(p, POINT_R, {'head': (-4, 0, 0)}), k)
        lean = C.lerp(lean, 1.0, k)
    # the tap
    up, hit = stick_beat(t)
    p['head'] = tuple(a + b for a, b in zip(p.get('head', (0, 0, 0)), (-9 * up + 7 * hit, 0, 0)))
    lean += -7 * up + 6 * hit
    ln = line_at(t, 'jasper')
    mood = ln[4] if ln else ('amused' if t < 20 or t > B['tap'] - 1 else 'wry')
    return loc, yaw, p, lean, mood, (mug, sipk)


def hero_state(t):
    """(location, yaw, code pose, mood)"""
    hm, jm = P2(H_MARK), P2(J_MARK)
    loc = walk_pos(H_START, H_MARK, t)
    out = yaw_dir(hm, OUT)
    to_j = C.yaw_to(hm, jm)
    p = C.merge(REL, {'head': (0, 0, 0)})
    head_x = 0.0
    if t < WALK[1]:
        yaw = C.yaw_to(P2(H_START), hm)
        yaw = C.ang_lerp(yaw, out, C.seg(t, WALK[1] - .4, WALK[1] + .7))
        head_x = -6 * C.seg(t, WALK[1] - .4, WALK[1] + .7)        # looking up at the view
    else:
        yaw = out
        head_x = -6.0
        yaw = C.ang_lerp(yaw, C.ang_lerp(out, to_j, .65), C.seg(t, LINES[1][0] - .8, LINES[1][0] + .2))
        head_x = C.lerp(head_x, 0.0, C.seg(t, LINES[1][0] - .8, LINES[1][0] + .2))
        yaw = C.ang_lerp(yaw, to_j, C.seg(t, SCENE8 - .8, SCENE8 + .6))
    # she glances where he points
    k = C.take(t, B['point'] + .3, B['point'] + 2.2, .4)
    if k > 0:
        yaw = C.ang_lerp(yaw, yaw_dir(hm, PATH_DOWN), k * .6)
    # the panel: she looks down at it (toward the camera, low), then around for him
    cam_dir = C.yaw_to(hm, hm + V(.8, 1.9, 0))                    # where the camera is in those shots
    k = C.take(t, B['look_ui'], PANEL[1] - .4, .5)
    if k > 0:
        yaw = C.ang_lerp(yaw, cam_dir, k)
        head_x = C.lerp(head_x, 24.0, k)
    k = C.take(t, LINES[17][0] - .2, LINES[17][1] + .4, .35)        # "Jasper? Where are you?"
    if k > 0:
        swing = math.sin((t - LINES[17][0]) * 2.4) * 48
        yaw = yaw + swing * k
        head_x = C.lerp(head_x, -4.0, k)
    k = C.take(t, B['panel_down'] + .2, LENGTH, .6)                # quietly, to herself, half to where he stood
    if k > 0:
        yaw = C.ang_lerp(yaw, C.ang_lerp(cam_dir, to_j, .45), k)
        head_x = C.lerp(head_x, 6.0, k)
    p['head'] = (head_x, 0, 0)
    ln = line_at(t, 'hero')
    mood = ln[4] if ln else ('neutral' if t < LINES[1][0] else 'wry' if t > B['panel_down'] else 'neutral')
    return loc, yaw, p, mood


def pose_chars(S, t, tj=None, port=False):
    """Pose both for scene time t. Jasper on his own clock tj (frozen after the tap)."""
    tj = t if tj is None else tj
    h, j = S.hero, S.jas
    if not port:
        loc, yaw, p, mood = hero_state(t)
        F.place(h, loc, yaw)
        F.pose(h, p)
        F.STATE['tn'] = t
        F.face(h, 'hero', t, mood)
    loc, yaw, p, lean, mood, mug = jasper_state(tj)
    if port:
        mood = port_mood(t, mood)
    F.place(j, loc, yaw)
    F.pose(j, p)
    keep = F.STATE.get('tn', t)
    F.STATE['tn'] = t if port else tj
    F.face(j, 'jasper', t if port else tj, mood)
    F.STATE['tn'] = keep
    S._mug = mug
    return lean


def port_mood(t, mood):
    """The portrait's brows: up on 'THIS!' and a merry look between lines."""
    if B['panel_up'] < t < LINES[16][0] + 1.0:
        return 'shocked' if t > LINES[16][0] - .2 else 'amused'
    return 'amused' if mood in ('wry', 'neutral') else mood


def gather(S, t, tj, port=False):
    acc = {}
    for dt, w in F.KERNEL:
        st = min(max(t + dt, 0.0), LENGTH)
        stj = min(max(tj + dt, 0.0), FREEZE) if not port and tj >= FREEZE - 1e-6 else min(max(tj + dt, 0.0), LENGTH)
        if not port and tj >= FREEZE - 1e-6:
            stj = FREEZE
        F.STATE['t'] = F.STATE['tn'] = st
        F.STATE['rec'] = {}
        pose_chars(S, st, stj, port)
        for who, qs in F.STATE['rec'].items():
            acc.setdefault(who, []).append((w, qs))
    F.STATE['rec'] = None
    F.STATE['acc'] = acc


# ------------------------------------------------------------------ props
def arm_to(S, side, palm_c, palm_n, palm_a, pole, w=1.0):
    """Bring a hand to a place: palm centre, palm normal and thumb side in world space.

    Two-bone reach for shoulder and elbow (the elbow falls towards pole); the forearm takes
    part of the hand's turn, so the wrist doesn't wring. w blends from the pose he is in."""
    arm, hs = S.jas['arm'], S.jas['hands']
    pbs, mw = arm.pose.bones, arm.matrix_world
    up, fo, ha = (pbs['mixamorig:' + side + n] for n in ('Arm', 'ForeArm', 'Hand'))
    c, n, d, a = hs.palm(side)
    frame = lambda n_, a_: Matrix((n_, a_, (a_.cross(n_)).normalized())).transposed()
    pn = palm_n.normalized()
    pa = (palm_a - pn * palm_a.dot(pn)).normalized()
    turn = (frame(pn, pa) @ frame(n, a).inverted()).to_quaternion()
    turn = Quaternion().slerp(turn, w)
    hand_w = mw @ ha.head
    goal = c.lerp(palm_c, w) + turn @ (hand_w - c)
    inv = mw.inverted()
    rot = mw.to_quaternion()
    qa = rot.inverted() @ turn @ rot                            # the same turn, in the rig's own space
    want = qa @ ha.matrix.to_quaternion()
    G, s0, e0, w0 = inv @ goal, up.head.copy(), fo.head.copy(), ha.head.copy()
    l1, l2 = (e0 - s0).length, (w0 - e0).length
    dist = min(max((G - s0).length, abs(l1 - l2) * 1.05), (l1 + l2) * .995)
    u = (G - s0).normalized()
    pl = (inv.to_3x3() @ pole).normalized()
    old = (e0 - s0).normalized().lerp(pl, w)                    # from the elbow he has to the elbow we want
    side_v = (old - u * old.dot(u)).normalized()
    ca = (l1 * l1 + dist * dist - l2 * l2) / (2 * l1 * dist)
    e1 = s0 + u * (l1 * ca) + side_v * (l1 * math.sqrt(max(0.0, 1 - ca * ca)))
    w1 = s0 + u * dist

    def spin(pb, q):
        h = pb.head.copy()
        pb.matrix = Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h) @ pb.matrix
        bpy.context.view_layer.update()
    spin(up, (e0 - s0).rotation_difference(e1 - s0))
    spin(fo, (ha.head - fo.head).rotation_difference(w1 - fo.head))
    ax = (ha.head - fo.head).normalized()
    dq = want @ ha.matrix.to_quaternion().inverted()
    tw = 2 * math.atan2(Vector((dq.x, dq.y, dq.z)).dot(ax), dq.w)
    tw = (tw + math.pi) % (2 * math.pi) - math.pi
    spin(fo, Quaternion(ax, tw * .55))
    spin(ha, want @ ha.matrix.to_quaternion().inverted())


def facing(S):
    yaw = S.jas['arm'].rotation_euler.z
    f = Vector((math.sin(yaw), -math.cos(yaw), 0))
    return f, Vector((f.y, -f.x, 0))                            # the way he faces, and his right


def place_cane(S, t, point_k):
    c, n, d, a = S.jas['hands'].palm('Right')
    top = c + n * .026
    L_ = S.cane['L']
    ahead, right = facing(S)
    tip_ground = Vector((top.x, top.y, feet_z(S, top))) + ahead * .1
    axis_g = top - tip_ground
    up, hit = stick_beat(t)
    if up > 0:                                       # the trick: hand and stick lift together, and strike
        ln = axis_g.length
        top1 = top + V(0, 0, .34 * up) + ahead * (.13 * up) + right * (.05 * up)
        ax0 = axis_g.normalized()
        ax1 = (ax0 + (-ahead * .30 + right * .05) * up).normalized()      # the foot of it swings forward
        q = ax0.rotation_difference(ax1)
        arm_to(S, 'Right', top1 - (q @ n) * .026, q @ n, q @ a, right * .9 - ahead * .5 - V(0, 0, .5))
        c, n, d, a = S.jas['hands'].palm('Right')
        axis = ax1 * ln
        tip = c + n * .026 - axis
    elif point_k > 0:                                # along the forearm, out past the fist
        rig = S.jas['rig']
        fore = (rig.world('hand.R') - rig.world('forearm.R')).normalized()
        tip_point = top + fore * (L_ * .8)
        tip = tip_ground.lerp(tip_point, point_k)
        axis = top - tip
        axis = axis.normalized() * L_ if point_k > .5 else axis
    else:
        tip, axis = tip_ground, axis_g
    S.cane.location = tip
    S.cane.rotation_euler = axis.to_track_quat('Z', 'Y').to_euler()
    S.cane.scale = (1, 1, axis.length / L_)
    return tip


def mouth_world(S):
    rig = S.jas['rig']
    pb = rig.arm.pose.bones['mixamorig:Head']
    rest = Vector(faces.MARKS['jasper']['mouth'])
    return rig.arm.matrix_world @ pb.matrix @ pb.bone.matrix_local.inverted() @ rest


def tea_disc(S):
    """What is in the mug: a dark disc just inside the rim."""
    m = bpy.data.materials.new('Tea')
    m.use_nodes = True
    q = m.node_tree.nodes['Principled BSDF']
    q.inputs['Base Color'].default_value = J.ak.lin('#4a2410')
    q.inputs['Roughness'].default_value = .15
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=.029, depth=.002, location=(0, 0, 0))
    o = bpy.context.object
    o.name = 'JasperTea'
    o.data.materials.append(m)
    for c in list(o.users_collection):
        c.objects.unlink(o)
    bpy.context.scene.collection.objects.link(o)
    return o


MUG_R, MUG_H, MUG_GRIP = .034 * MUG_SCALE, .075 * MUG_SCALE, .026 + .040 * MUG_SCALE


def place_mug(S, t):
    mode, _ = S._mug
    S.tea.hide_render = mode == 'hip'
    if mode == 'hip':
        J.place_mug(S)
        S.mug.matrix_world = S.mug.matrix_world @ Matrix.Scale(MUG_SCALE, 4)
        return
    # his fist is round the handle; the mug decides where the hand goes
    w = C.take(t, B['unhook'] + .35, B['rehook'] - .75, .4)
    fwd, right = facing(S)
    c, n, d, a = S.jas['hands'].palm('Left')
    k, tilt = sip_at(t), math.radians(16 + 46 * sip_tilt(t)) * C.seg(t, B['sip'] - .4, B['sip'] + .1)
    tilt *= k
    Z = V(0, 0, 1)
    up = Z * math.cos(tilt) - fwd * math.sin(tilt)              # its open top comes round to his face
    to_face = -(fwd * math.cos(tilt) + Z * math.sin(tilt))
    th = math.radians(C.lerp(38, 48, k))
    out = (-right * math.cos(th) - to_face * math.sin(th)).normalized()     # where the handle points: his left, and out
    lip = mouth_world(S) + fwd * .022 - V(0, 0, .004)
    at_lips = lip - up * (MUG_H / 2) - to_face * MUG_R
    sway = V(0, 0, .012 * math.sin(t * 2.1)) + right * .008 * math.sin(t * 1.3)
    chest = c - out * MUG_GRIP + fwd * .02 + sway
    ctr = chest.lerp(at_lips, k) + fwd * (.07 * math.sin(math.pi * k))      # an arc, clear of the beard
    if w > 0:
        arm_to(S, 'Left', ctr + out * MUG_GRIP, -out, up, -right * .75 - V(0, 0, .8) + fwd * .15, w)
    c, n, d, a = S.jas['hands'].palm('Left')
    x = -n
    m = Matrix((x, a.cross(x), a)).transposed().to_4x4() @ Matrix.Scale(MUG_SCALE, 4)
    m.translation = c + n * MUG_GRIP
    S.mug.matrix_world = m
    S.tea.matrix_world = m @ Matrix.Translation(V(0, 0, .0372))


def spark(S, tip, t):
    k = (t - TAP) / .7
    sp = S.spark
    on = 0 <= k <= 1
    for i, s in enumerate(sp['obs']):
        s.hide_render = not on
        if not on:
            continue
        if i == 0:                                   # the flash at the tip
            r = .05 * math.sin(math.pi * min(1, k * 1.6)) + .004
            s.location, s.scale = tip + V(0, 0, .02), (r, r, r)
        else:                                        # little stars flying out
            a = i * 2 * math.pi / 8
            dv = V(math.cos(a), math.sin(a), .9 + .3 * math.sin(i * 1.7)) * (.55 * k + .03)
            s.location = tip + dv + V(0, 0, -.18 * k * k)
            r = .016 * (1 - k)
            s.scale = (r, r, r)
    sp['light'].location = tip + V(0, 0, .08)
    sp['light'].data.energy = 22.0 * max(0.0, 1 - abs(k - .2) / .8) if on else 0.0


# ------------------------------------------------------------------ camera
def head(ch, up=0.0):
    return ch['rig'].world('head') + V(0, 0, .08 + up)


def camera(S, t):
    h, j = S.hero, S.jas
    hh, jh = head(h, -.12), head(j, -.1)
    jm, hm = P2(J_MARK), P2(H_MARK)
    hj = (jm - hm)
    hj.z = 0
    hj.normalize()
    side = Vector((hj.y, -hj.x, 0))                    # her right of the line her -> him... (toward the view side)
    if side.dot(OUT) < 0:
        side = -side
    s = C.set_cam
    if t < B['arrive']:                                # the view: a slow pan across Fossil Falls, from the ribs to the skull
        k = C.seg(t, 0, B['arrive'])
        k = C.ease(k) * .4 + k * .6
        pos = L(1.0, 5.0, 3.2).lerp(L(2.4, 8.0, 2.4), k)
        tgt = L(-260, 380, 60).lerp(L(20, 760, 30), k)
        s(S, pos, tgt, C.lerp(22, 26, k))
        return
    n = next((i for i, l in enumerate(LINES) if l[0] - .3 <= t < (LINES[i + 1][0] - .3 if i + 1 < len(LINES) else 1e9)), -1)
    if t < LINES[0][0] + 3.5:                          # up the path, they stop and look out: from behind, the view beyond
        k = C.seg(t, B['arrive'], LINES[0][0] + 3.5)
        mid = (P2(J_MARK) + P2(H_MARK)) / 2
        s(S, mid + V(-3.9, -2.4, 1.6).lerp(V(-1.5, -3.9, 1.65), C.ease(k)), mid + V(.4, 6.0, .9), 30)
        return
    if B['sip'] - 4.2 <= t < B['mug_end'] + 2.9:       # "His name was-" (slurp) "-and quite the history": on him
        k = C.seg(t, B['sip'] - 4.2, B['mug_end'] + 2.9)
        fw, rt = facing(S)                             # from his right, so the hand is behind the mug
        s(S, jm + (fw * .93 + rt * .37).normalized() * C.lerp(2.1, 1.8, k) + V(0, 0, 1.3), jh + V(0, 0, -.2), C.lerp(35, 38, k))
        return
    if B['point'] - .2 <= t < B['point'] + 3.2:        # the point: wide, from the side, down the path he points
        mid = (jm + hm) / 2
        s(S, mid - side * 4.2 - OUT * .8 + V(0, 0, 1.35), mid + PATH_DOWN * 2.4 + V(0, 0, .8), 26)
        return
    if TAP - 1.75 <= t < HER_SHOT:                     # the trick: both of them, head to boots, the giant beyond
        k = C.ease(C.seg(t, TAP - 1.75, HER_SHOT))
        to_her = -hj
        s(S, jm + to_her * C.lerp(1.05, .95, k) - side * C.lerp(3.0, 2.75, k) + V(0, 0, .8), jm + to_her * .5 + V(0, 0, .74), 32)
        return
    if t >= HER_SHOT:                                  # from here on the camera stays on her: she is alone
        k = C.seg(t, HER_SHOT, HER_SHOT + 2.3)
        front = (hm + V(.8, 1.9, 0) - hm).normalized()
        cpos = hm + front * C.lerp(2.6, 2.1, k) + V(0, 0, 1.5)
        s(S, cpos, hh.lerp(jh, .22) + V(0, 0, -.05), C.lerp(30, 34, k))
        return
    if t < SCENE8 - .2 or n < 11:
        pass
    who = LINES[n][2] if n >= 0 else 'jasper'
    a, b = (LINES[n][0], LINES[n][1]) if n >= 0 else (t, t + 1)
    if n in (0,):                                      # the rest of his first line: close, three-quarter, the view behind him
        s(S, jm + OUT * 1.6 + side * .55 + V(0, 0, 1.5), jh, 42)
    elif who == 'hero':                                # her lines: over his shoulder onto her
        s(S, jm + hj * .2 + side * .5 - OUT * .1 + V(0, 0, 1.34), hh + V(0, 0, .04), 44)
    elif n in (10, 8) or (b - a) > 9:                  # his long speeches: a slow push in
        k = C.seg(t, a, b)
        s(S, jm + (OUT * .7 - hj * .7).normalized() * C.lerp(1.9, 1.45, k) + V(0, 0, 1.45), jh, 42)
    elif n >= 11:                                      # Scene 8, before the trick: the two of them, low, the light later
        mid = (jm + hm) / 2
        s(S, mid + side * 3.2 + OUT * .9 + V(0, 0, 1.25), mid + V(0, 0, 1.15), 34)
    else:
        s(S, jm + (OUT * .7 - hj * .7).normalized() * 1.55 + side * .25 + V(0, 0, 1.5), jh, 42)


# ------------------------------------------------------------------ lights
def lights(S, t):
    sun = S.ov['sun']
    later = C.seg(t, SCENE8 - .5, SCENE8 + 2.5)        # Scene 8: a warmer, lower afternoon
    sun.data.energy = C.lerp(4.2, 3.6, later)
    sun.data.color = tuple(C.lerp(a, b, later) for a, b in zip((1.0, .94, .84), (1.0, .82, .62)))
    cam = S.cam.location
    for ch, rig in ((S.hero, S.rig_h), (S.jas, S.rig_j)):
        F.aim_rig(rig, ch['rig'].world('head'), cam.copy(), 7.0)
        for o in rig.values():
            o.hide_render = False
    for o in S.port_rig.values():
        o.hide_render = True


def feet_on_ground(S):
    for ch in (S.hero, S.jas):
        a = ch['arm']
        a.location.z += feet_z(S, a.location)


def apply(S, t, port=False):
    F.SMOOTH = False
    tj = min(t, FREEZE) if not port else t
    with J.SceneClock():
        F.STATE['acc'] = {}
        gather(S, t, tj, port)
        F.STATE['t'] = F.STATE['tn'] = t
        F.STATE['rec'] = None
        lean = pose_chars(S, t, tj, port)
        if port:                                     # "...like THIS!": he leans in toward us
            lean += 14 * C.take(t, LINES[16][0] - .3, LINES[16][1] + .3, .3)
        J.bend(S.jas['rig'], lean)
        F.STATE['acc'] = {}
    bpy.context.view_layer.update()
    feet_on_ground(S)
    bpy.context.view_layer.update()
    pk = C.take(tj, B['point'] + .15, B['point'] + 2.3, .35)
    tip = place_cane(S, tj, pk)
    place_mug(S, tj)
    S.wink.value = 1.3 * C.take(t, B['wink'], B['wink'] + .5, .12) if port else 0.0
    OV.flow(S.ov, t)
    if not port:
        spark(S, tip, t)
        camera(S, t)
        lights(S, t)
    bpy.context.view_layer.update()


def set_world_visible(S, on):
    for o in S.set_obs:
        if o.get('keep_hidden'):
            continue
        if o.name.startswith(('GrassTuft', 'Flower')) and o.type == 'MESH' and o.location.z < -100:
            o.hide_render = True
            continue
        o.hide_render = not on if not o.name.startswith('Spark') else o.hide_render
    for o in S.parts['hero']:
        o.hide_render = not on
    for rig in (S.rig_h, S.rig_j):
        for o in rig.values():
            o.hide_render = not on
    S.ov['sun'].hide_render = False


def portrait(S, t, path):
    """Jasper alone, head and shoulders, for the panel."""
    apply(S, t, port=True)
    set_world_visible(S, False)
    for o in S.spark['obs']:
        o.hide_render = True
    S.spark['light'].data.energy = 0
    j = S.jas
    hd = j['rig'].world('head')
    yaw = j['arm'].rotation_euler.z
    fwd = Vector((math.sin(yaw), -math.cos(yaw), 0))
    sidev = Vector((fwd.y, -fwd.x, 0))
    cam = hd + fwd * 1.08 + sidev * .12 + V(0, 0, .1)
    C.set_cam(S, cam, hd + V(0, 0, -.04), 46)
    F.aim_rig(S.port_rig, hd + V(0, 0, .1), cam.copy(), 20.0)
    for o in S.port_rig.values():
        o.hide_render = False
    for o in S.rig_j.values():
        o.hide_render = True
    sc = bpy.context.scene
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = 'RGBA'
    sc.render.resolution_x = sc.render.resolution_y = 520
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    sc.render.film_transparent = False
    sc.render.image_settings.color_mode = 'RGB'
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    set_world_visible(S, True)


def show_jasper(S, on):
    for o in [S.jas['arm'], *S.jas['arm'].children_recursive, S.cane, S.mug, S.tea, *S.rig_j.values()]:
        if not on:
            if not o.hide_render:
                o.hide_render = True
                S.gone.append(o)
    if on:
        for o in S.gone:
            o.hide_render = False
        S.gone = []


def where(S):
    """His outline on screen (px): left, top, right, bottom, and the tip of the stick."""
    from bpy_extras.object_utils import world_to_camera_view as wc
    sc = bpy.context.scene
    pts = [S.jas['rig'].world('head') + V(0, 0, .28), S.jas['arm'].location.copy()]
    mid = (pts[0] + pts[1]) / 2
    r_ = S.cam.matrix_world.to_3x3() @ V(1, 0, 0)
    pts += [mid + r_ * .62, mid - r_ * .62, S.cane.location.copy()]
    q = [wc(sc, S.cam, p) for p in pts]
    q = [(p.x * 1280, (1 - p.y) * 720) for p in q]
    return [q[3][0], q[0][1], q[2][0], q[1][1], *q[4]]


def render(S, t, path):
    S.gone = getattr(S, 'gone', [])
    show_jasper(S, True)
    apply(S, t)
    if t >= VANISH[0]:
        sc = bpy.context.scene
        if t < HER_SHOT:                               # both, for the dissolve
            sc.render.filepath = path
            bpy.ops.render.render(write_still=True)
            out = os.path.join(HERE, 'frames_j78_gone', WHO)
            os.makedirs(out, exist_ok=True)
            path = os.path.join(out, os.path.basename(path))
            with open(path[:-4] + '.json', 'w') as f:
                json.dump(where(S), f)
        show_jasper(S, False)
    if C.opt('--debug'):
        c = S.jas['hands'].palm('Left')[0]
        print('DBG', t, S._mug, 'mouth', tuple(round(x, 2) for x in mouth_world(S)), 'mug', tuple(round(x, 2) for x in S.mug.matrix_world.translation),
              'palmL', tuple(round(x, 2) for x in c), 'head', tuple(round(x, 2) for x in S.jas['rig'].world('head')),
              'cane', tuple(round(x, 2) for x in S.cane.location), round(S.cane.scale.z, 2), flush=True)
    sc = bpy.context.scene
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def main():
    S = build()
    set_world_visible(S, True)
    if C.opt('--half'):
        bpy.context.scene.render.resolution_percentage = 50
    port = C.opt('--portrait')
    if C.val('--stills'):
        out = os.path.join(HERE, 'stills_j78', 'p' if port else WHO)
        os.makedirs(out, exist_ok=True)
        for s in C.val('--stills').split(','):
            t = float(s)
            (portrait if port else render)(S, t, os.path.join(out, f't{t:06.2f}.png'))
            print(f'STILL {t}', flush=True)
    if C.val('--frames'):
        spans = [tuple(int(x) for x in r.split('-')) for r in C.val('--frames').split(',')]
        out = os.path.join(HERE, C.val('--out') or ('frames_j78p' if port else 'frames_j78'), '' if port else WHO)
        os.makedirs(out, exist_ok=True)
        for a, b in spans:
            for f in range(a, b + 1):
                if port and not (PANEL[0] <= f / FPS <= PANEL[1]):
                    continue
                p = os.path.join(out, f'f{f:04d}.png')
                if os.path.exists(p) and not C.opt('--redo'):
                    continue
                (portrait if port else render)(S, f / FPS, p)
                print(f'FRAME {f}', flush=True)


if __name__ == '__main__':
    main()
