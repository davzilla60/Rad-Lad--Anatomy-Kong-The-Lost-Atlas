"""Level 10, act 2: Katrina, beaten once, uses the Heart of the Island, and Marrow Master assembles round her.

  blender -b --python anim/boss_act2.py -- --who f [--stills 2,30] [--frames a-b] [--half] [--step n] [--out dir] [--redo]

The set, the two of them and the helpers are boss3d.py's; Marrow Master is lib/marrow_rig.py. He is an avatar made of
displaced bones, not the giant himself, and he mirrors what she does with her arms.
"""
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'lib'))
if '--act' not in sys.argv:
    sys.argv += ['--act', '2']
import boss3d as BD                                 # noqa: E402
import marrow_rig as MR                             # noqa: E402
import talk_mouth                                   # noqa: E402
import bmesh                                        # noqa: E402
import bpy                                          # noqa: E402
from mathutils import Matrix, Quaternion, Vector    # noqa: E402

F, J, C, VV, CR, ak = BD.F, BD.J, BD.C, BD.VV, BD.CR, BD.F.ak
V, seg, take, lerp = C.V, C.seg, C.take, C.lerp
B, LINES, LENGTH, O, REL, IKW, FPS = BD.B, BD.LINES, BD.LENGTH, BD.O, BD.REL, BD.IKW, BD.FPS
K_AT, H_AT = V(.1, 2.0, 0), V(-.25, -1.3, 0)
SCALE = 15.0
MM_AT = V(0, 8.7, .9)                               # Marrow Master's tail tip hangs here, behind the pedestal
FIELD = MM_AT + V(0, -2.2, .475 * SCALE)           # the middle of her protective field, at his heart
FIELD_R = 1.2
GOLD = '#ffb43c'
MMR = {}                                            # Marrow Master, for float_at
SEAT = Vector((0, -.012, .532))                     # the middle of his ribcage, in his own space


def ez(x):
    return C.ease(C.clamp(x))


# ------------------------------------------------------------------ things only this act has
def mat_shell(name, col, power=2.2, halo=False):
    """A bubble of light: clear in the middle, bright at its edge (halo: the other way round, a soft glow). Returns (material, strength socket)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    N.clear()
    o, e, tr, ad, lw, pw, mu, lv, nz, tc = (N.new('ShaderNode' + k) for k in ('OutputMaterial', 'Emission', 'BsdfTransparent', 'AddShader', 'LayerWeight', 'Math',
                                                                              'Math', 'Value', 'TexNoise', 'TexCoord'))
    lw.inputs[0].default_value = .5
    pw.operation, mu.operation = 'POWER', 'MULTIPLY'
    pw.inputs[1].default_value = power
    face = lw.outputs['Facing']
    if halo:
        iv = N.new('ShaderNodeMath')
        iv.operation = 'SUBTRACT'
        iv.inputs[0].default_value = 1.0
        L.new(face, iv.inputs[1])
        face = iv.outputs[0]
    L.new(face, pw.inputs[0])
    nz.inputs['Scale'].default_value = 2.2
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    m2 = N.new('ShaderNodeMath')
    m2.operation = 'MULTIPLY'
    L.new(pw.outputs[0], m2.inputs[0])
    L.new(nz.outputs[0], m2.inputs[1])
    L.new(m2.outputs[0], mu.inputs[0])
    L.new(lv.outputs[0], mu.inputs[1])
    e.inputs['Color'].default_value = ak.lin(col)
    L.new(mu.outputs[0], e.inputs['Strength'])
    L.new(tr.outputs[0], ad.inputs[0])
    L.new(e.outputs[0], ad.inputs[1])
    L.new(ad.outputs[0], o.inputs['Surface'])
    try:
        m.surface_render_method = 'BLENDED'
    except AttributeError:
        pass
    m.use_backface_culling = True
    return m, lv.outputs[0]


def ball(name, coll, mat, segs=48):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=segs // 2, radius=1)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    ob.visible_shadow = False
    coll.objects.link(ob)
    return ob


def make_gem(coll):
    """The Heart of the Island: a cut amber stone, a little heart-shaped, lit from inside."""
    n = 10
    verts, faces = [], []

    def ring(r, z, tw):
        i0 = len(verts)
        for i in range(n):
            a = (i + tw) / n * 2 * math.pi
            x, y = math.cos(a) * r, math.sin(a) * r * .62
            verts.append((x, y, z + (.16 * abs(math.cos(a)) if z > .2 else 0)))
        return i0
    r0, r1, r2 = ring(.55, .62, 0), ring(1.0, .28, .5), ring(.62, -.42, 0)
    tip = len(verts)
    verts.append((0, 0, -1.25))
    faces.append(tuple(r0 + i for i in range(n)))
    for a, b, tw in ((r1, r0, 0), (r2, r1, 1)):
        for i in range(n):
            i2 = (i + 1) % n
            if tw:
                faces += [(a + i, a + i2, b + i), (a + i, b + i, b + (i - 1) % n)]
            else:
                faces += [(a + i, a + i2, b + i2), (a + i, b + i2, b + i)]
    for i in range(n):
        faces.append((tip, r2 + (i + 1) % n, r2 + i))
    me = bpy.data.meshes.new('Heart')
    me.from_pydata(verts, [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    m = bpy.data.materials.new('HeartGem')
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    p = next(x for x in N if x.type == 'BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value = ak.lin('#a83800')
    p.inputs['Roughness'].default_value = .06
    p.inputs['Coat Weight'].default_value = 1.0
    lw, rmp = N.new('ShaderNodeLayerWeight'), N.new('ShaderNodeValToRGB')             # a hot core, deeper amber at the edges
    lw.inputs[0].default_value = .5
    tc, nz, ad, dz = (N.new('ShaderNode' + k) for k in ('TexCoord', 'TexNoise', 'Math', 'Math'))              # clouds of light inside it
    nz.inputs['Scale'].default_value, nz.inputs['Detail'].default_value = 1.5, 3.0
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    dz.operation, ad.operation = 'MULTIPLY', 'MULTIPLY_ADD'
    L.new(nz.outputs[0], dz.inputs[0])
    dz.inputs[1].default_value = .95
    L.new(lw.outputs['Facing'], ad.inputs[0])
    ad.inputs[1].default_value = .75
    L.new(dz.outputs[0], ad.inputs[2])
    els = rmp.color_ramp.elements
    els[0].position, els[0].color = .42, ak.lin('#ffd25e')
    els[1].position, els[1].color = .98, ak.lin('#4a0e00')
    for q, c in ((.58, '#ff8a08'), (.76, '#c83c00')):
        els.new(q).color = ak.lin(c)
    L.new(ad.outputs[0], rmp.inputs[0])
    L.new(rmp.outputs[0], p.inputs['Emission Color'])
    me.materials.append(m)
    ob = bpy.data.objects.new('HeartOfTheIsland', me)
    coll.objects.link(ob)
    return ob, p.inputs['Emission Strength']


def make_sparks(coll, n=340):
    """Specks of light drawn up round him: one mesh, moved by time."""
    r = random.Random(5)
    P = [(r.uniform(0, 6.283), r.uniform(.9, 7.5), r.random(), r.uniform(.1, .24), r.uniform(.006, .017)) for _ in range(n)]
    me = bpy.data.meshes.new('Sparks')
    me.from_pydata([(0, 0, 0)] * (4 * n), [], [f for i in range(n) for f in ((4 * i, 4 * i + 1, 4 * i + 2), (4 * i, 4 * i + 2, 4 * i + 3),
                                                                             (4 * i, 4 * i + 3, 4 * i + 1), (4 * i + 1, 4 * i + 3, 4 * i + 2))])
    me.materials.append(CR.mat_emit('SparkGold', '#ffc65a', 9.0))
    ob = bpy.data.objects.new('Sparks', me)
    ob.location = O
    ob.visible_shadow = False
    coll.objects.link(ob)

    def at(t):
        k = seg(t, B['pulse'], B['asm'])
        ob.hide_render = k <= 0
        if k <= 0:
            return
        co = []
        for a0, rad, ph, sp, s in P:
            u = (ph + (t - B['pulse']) * sp) % 1
            a = a0 + (t - B['pulse']) * (1.6 - .16 * rad) + u * 2
            q = V(MM_AT.x + math.cos(a) * rad * (1 - .45 * u), MM_AT.y - .6 + math.sin(a) * rad * .7 * (1 - .45 * u), .1 + 13 * u)
            s = s * k * math.sin(math.pi * u) ** .5 * (.7 + .3 * math.sin(t * 9 + a0 * 7))
            for e in ((0, 0, 1.6), (.9, 0, -.4), (-.5, .8, -.4), (-.5, -.8, -.4)):
                co += [q.x + e[0] * s, q.y + e[1] * s, q.z + e[2] * s]
        me.vertices.foreach_set('co', co)
        me.update()
    return at


def point(name, coll, col, size, vol=0.0, shadow=False):
    l = bpy.data.lights.new(name, 'POINT')
    l.energy, l.color, l.shadow_soft_size, l.use_shadow, l.volume_factor = 0, ak.lin(col)[:3], size, shadow, vol
    o = bpy.data.objects.new(name, l)
    coll.objects.link(o)
    return o


def make_lids(ch):
    """Eyelids for the one time she keeps her eyes shut: the faces are painted, and a blink held still shows white.
    A skin-coloured patch over each eye with a line of lashes along its bottom."""
    from mathutils.bvhtree import BVHTree
    rig = ch['rig']
    arm, mesh = rig.arm, rig.mesh
    me = mesh.data
    mk = BD.faces.MARKS['heroine']
    M = arm.matrix_world.inverted() @ mesh.matrix_world
    bvh = BVHTree.FromPolygons([M @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    im = next(n.image for n in me.materials[0].node_tree.nodes if n.type == 'TEX_IMAGE' and n.outputs[0].links and
              n.outputs[0].links[0].to_socket.name == 'Base Color')
    w, h = im.size
    es = (Vector(mk['eyes'][0]['c']) - Vector(mk['eyes'][1]['c'])).length
    fwd = Vector((0, -1, 0))

    def skin(p):
        hit = bvh.ray_cast(p + fwd * es, -fwd, es * 3)
        poly = me.polygons[hit[2]]
        uv = sum((me.uv_layers.active.data[i].uv for i in poly.loop_indices), Vector((0, 0))) / poly.loop_total
        i = (int(uv.y % 1 * (h - 1)) * w + int(uv.x % 1 * (w - 1))) * 4
        return [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in im.pixels[i:i + 3]]
    out = []
    for e in mk['eyes']:
        c, ew, eh = Vector(e['c']), e['hw'] * 1.6, e['hh'] * 1.95
        cs = sorted(skin(c + Vector((dx * e['hw'], 0, -e['hh'] * dz))) for dx in (-.5, 0, .5) for dz in (2.6, 3.2))
        col = cs[len(cs) // 2]
        nx, nz, verts, faces, uvs = 12, 10, [], [], []
        for j in range(nz + 1):
            for i in range(nx + 1):
                q = c + Vector(((i / nx * 2 - 1) * ew, 0, (j / nz * 2 - 1) * eh))
                hit = bvh.ray_cast(q + fwd * es, -fwd, es * 3)
                verts.append((hit[0] if hit[0] is not None else q) + fwd * es * .03)
                uvs.append((i / nx, j / nz))
        for j in range(nz):
            for i in range(nx):
                a = j * (nx + 1) + i
                faces.append((a, a + 1, a + nx + 2, a + nx + 1))
        m2 = bpy.data.meshes.new('Lid')
        m2.from_pydata([tuple(v) for v in verts], [], faces)
        m2.polygons.foreach_set('use_smooth', [True] * len(faces))
        ul = m2.uv_layers.new(name='UVMap')
        for poly in m2.polygons:
            for li in poly.loop_indices:
                ul.data[li].uv = uvs[m2.loops[li].vertex_index]
        m = bpy.data.materials.new('Lid')
        m.use_nodes = True
        nt = m.node_tree
        N, L = nt.nodes, nt.links
        p = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
        p.inputs['Roughness'].default_value = .55

        def mth(op, a, b=0.0):
            n = N.new('ShaderNodeMath')
            n.operation = op
            for i, v in enumerate((a, b)):
                if isinstance(v, (int, float)):
                    n.inputs[i].default_value = v
                else:
                    L.new(v, n.inputs[i])
            return n.outputs[0]
        sep = N.new('ShaderNodeSeparateXYZ')
        L.new(N.new('ShaderNodeTexCoord').outputs['UV'], sep.inputs[0])
        u, v = mth('MULTIPLY', mth('SUBTRACT', sep.outputs[0], .5), 2.0), mth('MULTIPLY', mth('SUBTRACT', sep.outputs[1], .5), 2.0)
        rr = mth('ADD', mth('POWER', mth('ABSOLUTE', u), 2.0), mth('POWER', mth('ABSOLUTE', v), 2.0))
        lv = N.new('ShaderNodeValue')
        al = mth('MULTIPLY', mth('MINIMUM', mth('MULTIPLY', mth('MAXIMUM', mth('SUBTRACT', 1.0, rr), 0.0), 4.0), 1.0), lv.outputs[0])
        L.new(al, p.inputs['Alpha'])
        lash = mth('SUBTRACT', v, mth('ADD', -.52, mth('MULTIPLY', mth('MULTIPLY', u, u), .42)))      # a curve, lowest in the middle
        dark = mth('LESS_THAN', mth('ABSOLUTE', lash), mth('SUBTRACT', .11, mth('MULTIPLY', mth('ABSOLUTE', u), .06)))
        mx = N.new('ShaderNodeMix')
        mx.data_type = 'RGBA'
        L.new(mth('MULTIPLY', dark, mth('LESS_THAN', mth('ABSOLUTE', u), .84)), mx.inputs[0])
        mx.inputs[6].default_value, mx.inputs[7].default_value = (*[c_ * .88 for c_ in col], 1), (.012, .008, .008, 1)
        L.new(mx.outputs[2], p.inputs['Base Color'])
        m2.materials.append(m)
        ob = bpy.data.objects.new('Lid', m2)
        for cl in mesh.users_collection:
            cl.objects.link(ob)
        ob.visible_shadow = False
        bone = arm.data.bones[VV.P_ + 'Head']
        ob.parent, ob.parent_type, ob.parent_bone = arm, 'BONE', bone.name
        ob.matrix_parent_inverse = Matrix.Identity(4)
        ob.matrix_basis = (bone.matrix_local @ Matrix.Translation((0, bone.length, 0))).inverted()
        out.append((ob, lv.outputs[0]))
    return out


# when each piece of him lands, seconds after 'asm'
LAND = {'chest': 1.3, 'waist': 1.7, 'pelvis': 2.05, 'tail1': 2.3, 'tail2': 2.45, 'tail3': 2.6, 'tail4': 2.75, 'pauldron.R': 2.5, 'pauldron.L': 2.8,
        'arm.R': 2.95, 'arm.L': 3.2, 'fore.R': 3.3, 'fore.L': 3.6, 'hand.R': 3.6, 'hand.L': 3.95, 'head': 5.35, 'halo': 5.95}
for _s, _d in (('R', 3.8), ('L', 4.12)):
    for _i, _f in enumerate(MR.FINGERS):
        LAND[f'{_f}.{_s}'] = _d + .075 * _i
    LAND[f'charm.{_s}'] = LAND[f'pauldron.{_s}']
    LAND[f'cloth.{_s}'] = LAND[f'cloth2.{_s}'] = LAND['pelvis']
for _s in 'LR':
    LAND[f'rib.{_s}'] = LAND['chest']
FOLLOW = {'rib.L': 'chest', 'rib.R': 'chest', 'charm.L': 'pauldron.L', 'charm.R': 'pauldron.R', 'cloth.L': 'pelvis', 'cloth.R': 'pelvis', 'cloth2.L': 'pelvis', 'cloth2.R': 'pelvis'}
FLY = 1.55
HITS = [(LAND[b], a) for b, a in (('chest', 1.0), ('pelvis', .7), ('pauldron.R', .55), ('pauldron.L', .55), ('hand.R', .4), ('hand.L', .4), ('head', 1.0), ('halo', .6))]


def build():
    BD.grips = grips
    BD.mixamo_layers = mixamo_layers
    BD.GEST.update(GEST)
    S = _build()
    talk_mouth.upgrade(S.hero['face3d'], S.hero['rig'], 'radiographer_f')
    talk_mouth.upgrade(S.kat['face3d'], S.kat['rig'], 'heroine')
    coll = bpy.data.collections.new('Act2')
    bpy.context.scene.collection.children.link(coll)
    S.mm = MR.Marrow(coll, SCALE)
    S.mm.arm.location = O + MM_AT
    MMR['m'] = S.mm
    with open(os.path.join(BD.VOICE, 'boss2_deep.json')) as fh:
        MMR['deep'] = json.load(fh)
    S.cage_l = point('CageLight', coll, '#ffb347', .35)     # the Heart, filling his ribs from inside
    S.gem, S.gem_e = make_gem(coll)
    m, S.halo_e = mat_shell('HeartHalo', '#ff9420', 3.2, halo=True)
    S.halo = ball('HeartHalo', coll, m, 32)
    S.gem_l = point('HeartLight', coll, '#ffae3a', .05, .6)
    S.mm_l = point('MarrowLight', coll, '#ffb550', 1.2, .5)
    S.mm_f = point('MarrowFront', coll, '#ffe2b0', 3.0)
    S.awe = point('Awe', coll, '#ffbe5c', .6)            # his light on the radiographer's face
    S.mm_rim = [point(f'MarrowRim{i}', coll, c, 1.5) for i, c in enumerate(('#ff9a3c', '#9fc4ff'))]
    m, S.field_e = mat_shell('Field', '#ffb640', 4.2)
    S.field = ball('Field', coll, m)
    m, S.wave_e = mat_shell('Pulse', '#ffcf73', 3.0)
    m.use_backface_culling = False
    S.wave = ball('Pulse', coll, m, 64)
    S.sparks = make_sparks(coll)
    r = random.Random(11)
    S.start = {}
    for b in S.mm.names:
        if b in MR.DOOR:
            continue
        # where each piece rises from: under the broken floor round the platform
        a = r.uniform(0, 6.283)
        d = r.uniform(9.8, 13.5)
        S.start[b] = (a, d, r.uniform(2.0, 6.5), Vector([r.uniform(-1, 1) for _ in range(3)]).normalized(), r.uniform(2.0, 4.5), r.uniform(-.25, .25))
    S.fr = []
    for i, o in enumerate(S.cr['frags']):
        p = o.location - O
        S.fr.append(dict(o=o, near=p.y < 2.5, low=r.uniform(.4, 1.3), p=p.copy(), rot=o.rotation_euler.copy(), s=o.scale.x, d=r.uniform(0, 1.6), ax=Vector([r.uniform(-1, 1) for _ in range(3)]).normalized(),
                         spin=r.uniform(.25, .9), h=r.uniform(4.6, 13.5), rad=r.uniform(6.8, 11.0), w=r.uniform(.10, .2), seed=r.uniform(0, 50),
                         eat=B['asm'] + r.uniform(.6, 5.4) if i % 5 < 3 and p.y >= 2.5 else None, to=r.choice(['chest', 'pelvis', 'pauldron.L', 'pauldron.R', 'fore.L', 'fore.R'])))
    S.sun0 = S.cr['sun'].data.energy
    S.sky_e = next(n for n in bpy.data.materials['OutsideSky'].node_tree.nodes if n.type == 'EMISSION').inputs['Strength']
    S.lids = make_lids(S.kat)
    S.fill0 = [o.data.energy for o in S.cr['fills']]
    with open(os.path.join(BD.VOICE, 'boss2_hits.json'), 'w') as fh:            # when his bones lock on, for the sound
        json.dump(dict(land=sorted(round(B['asm'] + v, 3) for b, v in LAND.items() if b not in FOLLOW), big=[(round(B['asm'] + h, 3), a) for h, a in HITS]), fh)
    print('ACT 2 built', LENGTH, flush=True)
    return S


def grips(who, s):
    if who == 'kat':
        g = [(B['lift'], 999, 'open' if s == 'L' else 'pinch')]
        if s == 'R':
            g += [(B['reach'] - .1, B['open'] - .1, 'flat'), (B['open'] - .1, B['lift'], 'pinch')]
        return g
    return [(B['fight'], 999, 'fist')] + ([(LINES[1][0] + .4, LINES[2][0] - .5, 'open')] if s == 'R' else [])


# ------------------------------------------------------------------ gestures
_bf = VV._bf
GEST = {
    'pouch': {'R': (lambda b: b['H'] + b['R'] * .205 + b['F'] * .085 + b['U'] * .035, lambda b: b['sR'] + b['R'] * .45 - b['U'] * .3 - b['F'] * .35,
                    lambda b: -b['U'] * .9 + b['F'] * .25 - b['R'] * .1)},
    'onknee': {'L': (lambda b: b['H'] + b['F'] * .33 - b['R'] * .10 + b['U'] * .10, lambda b: b['sL'] - b['R'] * .5 - b['U'] * .2),
               'R': (lambda b: b['H'] + b['F'] * .10 + b['R'] * .17 + b['U'] * .02, lambda b: b['sR'] + b['R'] * .5 - b['F'] * .3)},
    # the Heart, held close before her
    'hold': {'R': (lambda b: _bf(b, .25, .03, -.03), lambda b: b['sR'] + b['R'] * .35 - b['U'] * .5, lambda b: b['U'] * .7 + b['F'] * .3 - b['R'] * .4)},
    'raise': {'R': (lambda b: b['sR'] + b['U'] * .37 + b['F'] * .11 - b['R'] * .03, lambda b: b['sR'] + b['R'] * .5 + b['U'] * .1, lambda b: b['U'])},
    'aloft': {'L': (lambda b: b['sL'] - b['R'] * .33 + b['F'] * .08 - b['U'] * .10, lambda b: b['sL'] - b['R'] * .2 - b['U'] * .5 - b['F'] * .2)},
    'thrust': {'L': (lambda b: b['sL'] + b['F'] * .36 - b['U'] * .02 + b['R'] * .04, lambda b: b['sL'] - b['R'] * .3 - b['U'] * .5, lambda b: b['F'])},
    'give': {'R': (lambda b: b['sR'] + b['F'] * .32 - b['U'] * .17 - b['R'] * .02, lambda b: b['sR'] + b['R'] * .2 - b['U'] * .5, lambda b: b['F'])},
}


def kneel_k(t):
    return seg(t, B['fall'] + .35, B['down']) * (1 - seg(t, B['stand'], B['stood']))


def mixamo_layers(ch, values, t):
    who = ch['who']
    tn = F.STATE.get('tn', t)
    legs = ('UpLeg', 'Leg', 'Foot', 'ToeBase')
    leg = lambda n: any(n.endswith(x) for x in legs) or n == 'Hips'
    k = kneel_k(t) if who == 'kat' else 0.0
    fl = seg(t, B['lift'], B['lift'] + 1) if who == 'kat' else 0.0
    out = [(F.CLIPS['Breathing Idle'], tn * (1.6 if t < B['glance'] else 1.0) + {'kat': 3.1}.get(who, 0.0),
            lambda n: 0.0 if n in ('Neck', 'Head') else 1 - max(k, fl) if leg(n) else 1.0)]
    line = F.line_now(who, t)
    if line and (who == 'hero' or t < B['reach']):
        env = min(1.0, (t - line[0]) / .3, (line[1] - t) / .3)
        out.append((F.CLIPS['Talking'], tn - line[0] + (3.0 if who == 'hero' else 9.0) + 2.3 * BD.line_n(t),
                    lambda n: env * (.25 if t > B['wake'] else .6) * (1 - k) if F.is_arm(n) else env * .25 if 'Spine' in n else 0.0))
    if who == 'hero':                                 # braced once the ground shakes
        s = seg(t, B['tremble'], B['tremble'] + .5)
        if s > 0:
            out.append((F.CLIPS['Walking'], .52, lambda n: .75 * s if leg(n) and n != 'Hips' else 0.0))
    return out


# ------------------------------------------------------------------ poses
def float_at(t):
    """Where she is once the Heart lifts her."""
    k = seg(t, B['lift'], B['lift_end'])
    p = K_AT.lerp(FIELD + V(0, 0, -.88), k)
    p.y = lerp(K_AT.y, FIELD.y, k * k)
    p = p + V(0, 0, .07 * math.sin(t * 1.5) * k)
    if t > B['chest']:                                # back a little as the ribs swing past her, then in and up between them
        p.y -= .75 * seg(t, B['chest'], B['enter']) * (1 - inside(t))
        q = MMR['m'].arm.matrix_world @ (MMR['m'].D['chest'] @ SEAT) - O - V(0, 0, .86)
        u = inside(t)
        p = V(lerp(p.x, q.x, u), lerp(p.y, q.y, u), lerp(p.z, q.z, ez(min(1, u * 1.5))))
    return p


def inside(t):
    return seg(t, B['enter'], B['enter_end'])


def doors_at(t):
    """How far his ribs stand open: they crack apart, hang, then swing wide; they shut fast, with one small bounce."""
    if t < B['chest'] or t > B['closed'] + .5:
        return 0.0
    if t < B['shut']:
        u = (t - B['chest']) / (B['chest_end'] - B['chest'])
        return .07 * ez(u / .16) + .93 * ez((u - .26) / .74) + .015 * math.sin(t * 7) * ez(u - .9)
    u = (t - B['shut']) / (B['closed'] - B['shut'])
    return 1 - u ** 2.4 if u < 1 else .05 * math.sin(math.pi * (t - B['closed']) / .22) if t < B['closed'] + .22 else 0.0


def deep_at(t):
    d, f = MMR['deep'], t * 24
    i = int(f)
    return lerp(d[i], d[i + 1], f - i) if 0 <= i < len(d) - 1 else 0.0


def kat_state(t):
    k, fl = kneel_k(t), seg(t, B['lift'], B['lift'] + 1.2)
    stag = take(t, .05, B['down'] - .4, .3)
    loc = float_at(t) if t > B['lift'] else K_AT + V(.10 * math.sin(t * 5) * stag, .22 * seg(t, .1, .9), 0) - V(0, .22, 0) * seg(t, .9, B['down'])
    yaw = C.yaw_to(K_AT, H_AT) + 7 * math.sin(t * 4.2) * stag
    p = C.merge(REL)
    for n, v in {'thigh.L': (84, 0, 0), 'shin.L': (-86, 0, 0), 'thigh.R': (-4, 0, 0), 'shin.R': (-92, 0, 0)}.items():
        dn = {'thigh.L': (26, 0, 0), 'shin.L': (-48, 0, 0), 'thigh.R': (4, 0, 0), 'shin.R': (-22, 0, 0)}[n]
        sway = 4 * math.sin(t * 1.3 + (0 if n.endswith('L') else 1.4))
        tk = {'thigh.L': 44, 'shin.L': -78, 'thigh.R': 16, 'shin.R': -58}[n]                 # tucked up a little once she is in his ribs
        dn = (lerp(dn[0], tk, inside(t)), 0, 0)
        p[n] = tuple(a * k + (b + (sway * (1 - .6 * inside(t)) if i == 0 else 0)) * fl for i, (a, b) in enumerate(zip(v, dn)))
    head = [10.0 * k, 0.0, 0.0]
    lean = 16 * stag + 13 * k
    ik = {'onknee': k * (1 - seg(t, B['reach'] - .2, B['reach'] + .3) * .0)}
    # to the pages, then up at the walls
    a, b = take(t, B['glance'], B['glance'] + .85, .35), take(t, B['glance'] + .95, B['glance_end'], .35)
    head[1] -= 58 * a - 34 * b
    head[0] -= 6 * a + 26 * b
    head[0] += 10 * take(t, LINES[2][0] - .2, LINES[3][0] + .3, .4) + 9 * take(t, LINES[4][0] + .6, B['reach'], .5)
    # the pouch, then the Heart in her hand
    po = seg(t, B['reach'], B['reach'] + .8) * (1 - seg(t, B['out'] - .15, B['out'] + .75))
    hold = seg(t, B['out'] - .15, B['out'] + .75) * (1 - seg(t, B['up'], B['up_end']))
    up = seg(t, B['up'], B['up_end'])
    ik['onknee'] *= 1 - max(po, hold, up) if (po + hold + up) > 0 else 1
    ik['pouch'], ik['hold'], ik['raise'] = po, hold, up
    head[0] += 17 * take(t, B['reach'], B['tremble'] + .2, .5) + 7 * seg(t, B['out'], B['out'] + .6) * (1 - seg(t, B['tremble'], B['tremble'] + .6))
    head[0] -= 15 * take(t, B['up'] + .5, LINES[8][0] + .3, .5)
    lean -= 9 * seg(t, B['up'], B['up_end']) - 6 * fl
    th = seg(t, B['fight'] - .1, B['fight'] + .5)
    ik['aloft'] = fl * (1 - th)
    ins = seg(t, B['enter'] - .2, B['enter'] + 1.3)      # the Heart comes down to her own
    ik['raise'], ik['hold'] = up * (1 - ins), max(hold, ins)
    ik['thrust'] = th
    head[0] += 13 * fl * (1 - .6 * seg(t, B['closed'], B['closed'] + .8))                                # floating: she looks down on it all
    ln = BD.line_at(t, 'kat')
    mood = ln[4] if ln else 'sad' if B['reach'] - 1 < t < B['tremble'] or t > B['pulse'] - 1 and t < B['wake'] else 'serious'
    if t > B['fight'] - .3:
        mood = 'angry'
    p['head'] = tuple(head)
    IKW['kat'] = ik
    return loc, yaw, p, lean, mood


def hero_state(t):
    back = V(0, -.35, 0) * seg(t, B['pulse'] + .1, B['pulse'] + .9)
    loc = H_AT + back
    p = C.merge(REL)
    head = [0.0, 0.0, 0.0]
    ik, lean = {'give': take(t, LINES[1][0] + .9, LINES[2][0] - .3, .5)}, 0.0
    lean += 5 * ik['give']
    down = kneel_k(t)
    head[0] += 9 * down
    look = take(t, B['tremble'] + .2, LINES[6][0] + .4, .4)
    head[0] -= 26 * look
    head[1] += 30 * look * math.sin((t - B['tremble']) * 1.5)
    up = seg(t, B['lift'] + .3, B['asm'] + 1.2)
    head[0] -= 27 * up
    lean -= 7 * up
    lean += 13 * take(t, B['pulse'] + .05, B['pulse'] + 1.0, .25)
    ik['shield'] = take(t, B['pulse'] - .05, B['pulse'] + 1.1, .22)
    ik['guard'] = .95 * seg(t, B['fight'] + .6, B['fight'] + 1.5)
    ln = BD.line_at(t, 'hero')
    mood = ln[4] if ln else 'shocked' if t > B['tremble'] and t < B['fight'] + .8 else 'determined'
    p['head'] = tuple(head)
    IKW['hero'] = ik
    return loc, C.yaw_to(loc, K_AT), p, lean, mood


GEST['shield'] = {'R': (lambda b: _bf(b, .27, .06, .27), lambda b: b['sR'] + b['R'] * .5 + b['U'] * .1),
                  'L': (lambda b: _bf(b, .30, -.05, .20), lambda b: b['sL'] - b['R'] * .5)}


def pose_chars(S, t):
    leans = {}
    for ch, who, fn in ((S.hero, 'hero', hero_state), (S.kat, 'kat', kat_state)):
        loc, yaw, p, lean, mood = fn(t)
        F.place(ch, O + loc, yaw)
        F.pose(ch, p)
        if who == 'kat' and t > B['lift']:            # off the floor
            ch['arm'].location.z = lerp(ch['arm'].location.z, O.z + loc.z, seg(t, B['lift'], B['lift'] + .5))
        F.face(ch, who, t, mood)
        leans[who] = lean
    return leans


BD.pose_chars = pose_chars


def foot(ch, name, deg, toe=0.0):
    pbs = ch['arm'].pose.bones
    for n, d in ((name + 'Foot', deg), (name + 'ToeBase', toe)):
        if abs(d) < .1:
            continue
        bpy.context.view_layer.update()
        pb = pbs[VV.P_ + n]
        h = pb.head.copy()
        pb.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(d), 4, 'X') @ Matrix.Translation(-h) @ pb.matrix
    bpy.context.view_layer.update()


# ------------------------------------------------------------------ Marrow Master
# key poses, the left arm's directions (mirrored for the right): (arm, fore, hand, curl), head pitch, lean
LIMP = dict(arm=(.80, -.10, -.62), fore=(.45, -.35, -.85), hand=(.2, -.3, -.95), curl=16, head=26, lean=9)
ROAR = dict(arm=(.96, .06, .22), fore=(.78, -.28, .60), hand=(.55, -.45, .75), curl=-6, head=-15, lean=-11)
CALL = dict(arm=(.95, -.12, -.02), fore=(.80, -.52, .20), hand=(.45, -.80, .25), curl=6, head=24, lean=-7)                # arms wide, looking down at her
FULL = dict(arm=(.93, .02, .10), fore=(.62, -.50, .60), hand=(.30, -.70, .60), curl=30, head=-13, lean=-9)               # she is in: he is whole
LOOM = dict(arm=(.88, -.36, -.24), fore=(.42, -.78, .12), hand=(.05, -.95, .05), curl=24, head=11, lean=2)
STRIKE_L = dict(arm=(.75, -.62, .05), fore=(.18, -.97, .10), hand=(-.05, -.95, -.12), curl=12, head=14, lean=4)      # her thrust, his
STRIKE_R = dict(arm=(.92, .0, .42), fore=(.30, -.25, .92), hand=(.05, -.55, .85), curl=34, head=14, lean=4)          # her raised hand


def mm_state(t, sfx):
    ks = [(B['wake'] - .1, LIMP), (B['wake'] + .9, ROAR), (B['wake'] + 1.7, ROAR), (B['chest'] + 1.1, CALL), (B['shut'] + .3, CALL), (B['closed'] + .45, FULL), (B['closed'] + 1.3, FULL), (LINES[9][0] + .8, LOOM), (B['fight'] + .1, LOOM),
          (B['fight'] + 1.1, STRIKE_L if sfx == 'L' else STRIKE_R)]
    if t <= ks[0][0]:
        return LIMP
    for (a, p), (b, q) in zip(ks, ks[1:]):
        if t < b:
            k = ez((t - a) / (b - a))
            if p is LIMP:                             # it wakes with a snap, and overshoots
                x = (t - a) / (b - a)
                k = 1 - math.exp(-5 * x) * math.cos(7 * x)
            return {n: tuple(lerp(x, y, k) for x, y in zip(p[n], q[n])) if isinstance(p[n], tuple) else lerp(p[n], q[n], k) for n in p}
    return ks[-1][1]


def set_marrow(S, t):
    M = S.mm
    up = t > B['rise']
    done = t > B['asm_end'] + .1
    M.whole.hide_render, M.pieces.hide_render = not (up and done), not (up and not done)
    M.arm.location = O + MM_AT + V(.10 * math.sin(t * .6), 0, .17 * math.sin(t * 1.05))
    turn = {}
    wob = lambda a, w, ph: a * math.sin(t * w + ph)
    X = Vector((1, 0, 0))
    sL, sR = mm_state(t, 'L'), mm_state(t, 'R')
    rad = math.radians
    turn['chest'] = Quaternion(X, rad(sL['lean'] + wob(1.6, 1.05, .6)))
    turn['head'] = Quaternion(X, rad(sL['head'] - sL['lean'] * .5 + wob(2, .9, 2))) @ Quaternion(Vector((0, 0, 1)), rad(wob(4, .5, 0)))
    turn['halo'] = Quaternion(Vector((0, 1, 0)), rad(wob(3, .45, 1)))
    for i, b in enumerate(('waist', 'pelvis', 'tail1', 'tail2', 'tail3', 'tail4')):
        turn[b] = Quaternion(X, rad(-sL['lean'] * (.35 if i < 2 else 0) + wob(2 + 1.3 * i, 1.05, -.55 * i))) @ Quaternion(Vector((0, 1, 0)), rad(wob(1 + i, .7, -.5 * i)))
    for sfx, g, s in (('L', 1, sL), ('R', -1, sR)):
        d = lambda v, a, w, ph: Vector((g * v[0], v[1] + wob(a, w, ph + g), v[2] + wob(a, w * 1.2, ph)))
        up_ = s['arm'][2]
        turn[f'pauldron.{sfx}'] = Quaternion(Vector((0, 1, 0)), rad(-g * (10 + 26 * up_) * .55))
        M.aim(turn, f'arm.{sfx}', d(s['arm'], .035, .9, 0))
        M.aim(turn, f'fore.{sfx}', d(s['fore'], .05, .9, .7))
        M.aim(turn, f'hand.{sfx}', d(s['hand'], .06, .9, 1.4))
        M.curl(turn, sfx, s['curl'] + wob(5, 1.3, g))
        for b, a in (('charm', 5), ('cloth', 5), ('cloth2', 9)):
            turn[f'{b}.{sfx}'] = Quaternion(X, rad(wob(a, 1.25, g + (0 if b != 'cloth2' else -.8)) - (0 if b == 'charm' else sL['lean'] * .3)))
    M.doors(turn, doors_at(t))
    fly = None
    if up and not done:
        fly = {}
        for b in M.names:
            src = FOLLOW.get(b, b)
            land = B['asm'] + LAND[b]
            if t >= land:
                continue
            a, r, h, ax, rot, wv = S.start[src]
            c = (M.head[src] + M.tail[src]) / 2
            tm = t - B['rise']
            an = a + tm * (.28 + wv)
            hov = ez(tm / 2.6)
            r *= lerp(1, .74, hov)
            z0 = float(CR.floor_z(CR.PLAT.x + r * math.cos(a), MM_AT.y + 1.8 + .36 * r * math.sin(a))) - 2.6
            w = Vector((CR.PLAT.x + r * math.cos(an), MM_AT.y + 1.8 + .36 * r * math.sin(an), lerp(z0, h, hov) + .25 * math.sin(t * 1.3 + a * 3)))
            st = (w - MM_AT) / SCALE - c
            k = C.clamp((t - (land - FLY)) / FLY)
            k = k * k * (1.9 - .9 * k)                # drawn in faster and faster, then it locks
            sw = Matrix.Rotation(1.5 * (1 - k) * min(1, k * 4), 4, 'Z')
            off = (sw @ (st * (1 - k)))
            R = Matrix.Rotation(rot * (1 - k) * (1 + .25 * tm), 4, ax)
            fly[b] = Matrix.Translation(c + off) @ R @ Matrix.Translation(-c)
    M.pose(turn, fly)
    lit = seg(t, B['asm'] + 1.0, B['asm'] + 2.5) * .35 + 1.0 * seg(t, B['wake'] - .12, B['wake'] + .12) + 1.6 * math.exp(-max(0, t - B['wake']) * 1.6) * (t > B['wake'])
    lit += 2.0 * math.exp(-max(0, t - B['closed']) * 1.5) * (t > B['closed']) + 1.5 * deep_at(t)      # she takes him over; he speaks with her
    M.glow.default_value = 1.5 * lit * (1 + .10 * math.sin(t * 4.4))
    return lit


# ------------------------------------------------------------------ bones, light, dust
def set_frags(S, t):
    trem = B['tremble']
    for f in S.fr:
        o, p, sd = f['o'], f['p'], f['seed']
        a = .012 * take(t, trem, trem + 1.4, .3) + .02 * seg(t, B['up'], B['pulse']) + .05 * take(t, B['pulse'], B['rise'] + f['d'], .1)
        q = p + V(math.sin(t * 61 + sd), math.sin(t * 53 + 2 * sd), .8 * abs(math.sin(t * 67 + 3 * sd))) * a
        u = t - B['rise'] - f['d']
        s, rot = f['s'], f['rot'].to_quaternion()
        if u > 0:
            k = ez(u / 3.4)
            c = V(MM_AT.x, MM_AT.y - 1.5, 0)
            d0 = V(p.x - c.x, p.y - c.y, 0)
            an = math.atan2(d0.y, d0.x) + f['w'] * u * min(1, u / 2) * 1.6
            r = lerp(d0.length, f['rad'], k)
            if f['near']:
                q = p + V(0, 0, ez(u / 2.5) * f['low'] + .1 * math.sin(t * 1.1 + sd) * k)
            else:
                y = c.y + r * math.sin(an)
                q = V(c.x + r * math.cos(an), lerp(y, max(y, 10.6 - .09 * (r * math.cos(an)) ** 2), k), lerp(p.z, f['h'], k) + .2 * math.sin(t * .9 + sd) * k)
            rot = Quaternion(f['ax'], f['spin'] * u * min(1, u / 2)) @ rot
            if f['eat']:                              # this one becomes part of him
                g = C.clamp((t - f['eat'] + 1.3) / 1.3)
                g = g * g
                q = q.lerp(S.mm.world(f['to']) - O, g)
                s *= 1 - ez((g - .72) / .28)
        o.hide_render = s <= .01
        o.location, o.scale = O + q, (max(s, .001),) * 3
        o.rotation_mode = 'QUATERNION'
        o.rotation_quaternion = rot


def shake_at(t):
    e = lambda t0, a, hold, fall: 0.0 if t < t0 else a * min(1, (t - t0) / .15) * math.exp(-max(0, t - t0 - hold) / fall)
    s = e(B['tremble'], .8, 1.0, .7) + e(B['pulse'], 1.6, .5, .8) + e(B['wake'], 1.5, .6, .7) + e(B['chest'], .7, .1, .25) + e(B['closed'], 1.7, .1, .3) + .5 * deep_at(t) + .3 * take(t, B['up'] + .6, B['pulse'], .5) + .28 * take(t, B['asm'], B['asm_end'], .5)
    return s + sum(e(B['asm'] + h, .9 * a, .02, .16) for h, a in HITS)


def set_heart(S, t):
    """The stone in her hand: inside her fist until she brings it out."""
    a = S.kat['arm']
    pb, mw = a.pose.bones, a.matrix_world
    g = lambda n: mw @ pb[VV.P_ + n].head
    wr, mid, ix, pk = g('RightHand'), g('RightHandMiddle1'), g('RightHandIndex1'), g('RightHandPinky1')
    d = (mid - wr).normalized()
    n = d.cross((ix - pk).normalized()).normalized() * S.kat['hands'].sign['Right']
    up = seg(t, B['up'], B['up_end'])
    # held: against the palm side of her fingers, pinched between their tips and the thumb's, half of it showing above them
    tips = [mw @ pb[VV.P_ + 'RightHand' + f + '3'].tail for f in ('Index', 'Middle')]
    thumb = mw @ pb[VV.P_ + 'RightHandThumb3'].tail
    at = ((tips[0] + tips[1]) / 2).lerp(thumb, .5)
    show = t > B['open'] + .25
    S.gem.hide_render = not show
    S.gem.location = at
    S.gem.scale = (.036,) * 3
    ax = (at - wr).normalized()                          # its point down in her grip, its broad side out: it turns only as her hand does
    side = (thumb - tips[0]).normalized()
    side = (side - ax * side.dot(ax)).normalized()
    S.gem.rotation_mode = 'QUATERNION'
    S.gem.rotation_quaternion = Matrix((ax.cross(side), side, ax)).transposed().to_quaternion()
    S.gem.location = at + ax * .014
    k = seg(t, B['open'] + .2, B['out'] + .4)
    big = seg(t, B['up'], B['pulse'])
    fl = 1 + .13 * math.sin(t * 5.1) + .05 * math.sin(t * 13)
    S.gem_e.default_value = fl * (.8 * k + .7 * big + 5 * math.exp(-((t - B['pulse']) / .25) ** 2))
    S.halo.hide_render = not show
    S.halo.location, S.halo.scale = at, (.125 + .05 * big,) * 3
    S.halo_e.default_value = fl * (.42 * k + .85 * big)
    S.gem_l.location = at + n * .07
    S.gem_l.data.energy = fl * (1.5 * k + 5 * big + 60 * math.exp(-((t - B['pulse']) / .22) ** 2)) * (1 - .35 * seg(t, B['lift'], B['asm']))
    return at


def set_light(S, t, lit, heart):
    storm = seg(t, B['pulse'], B['asm'] + 1.5)
    dim = 1 - .10 * seg(t, B['tremble'], B['up']) - .80 * storm
    S.cr['sun'].data.energy = S.sun0 * dim
    for o, e in zip(S.cr['fills'], S.fill0):
        o.data.energy = e * (1 - .80 * storm)
    S.sky_e.default_value = 5.0 * (1 - .55 * storm)
    M = S.mm.arm.location
    S.mm_l.location = M + V(0, -3.6, .5 * SCALE)
    S.mm_l.data.energy = 170 * lit
    S.mm_f.location = M + V(-5.5, -10.5, 12.5)
    S.mm_f.data.energy = 1500 * storm
    for o, p, e in zip(S.mm_rim, (V(5, 3.4, 11), V(-5.5, 3.4, 12)), (520, 950)):
        o.location, o.data.energy = M + p, e * storm
    S.awe.location, S.awe.data.energy = S.hero['arm'].location + V(-.7, 1.7, 2.7), 42 * min(1.4, lit) * seg(t, B['asm'], B['asm_end'])
    k = seg(t, B['lift'] - .2, B['lift'] + 1.2)
    S.field.hide_render = k <= 0
    S.field.location = S.kat['arm'].location + V(0, 0, .88)
    ins = inside(t)
    S.cage_l.location = S.kat['arm'].location + V(0, -.45, 1.0)
    S.cage_l.data.energy = 26 * ins * (1 + .10 * math.sin(t * 4.4)) + 60 * math.exp(-max(0, t - B['closed']) * 3) * (t > B['closed'])
    S.field.scale = (max(.001, lerp(FIELD_R, .98, ins) * k * (1 + .015 * math.sin(t * 3))),) * 3
    S.field.rotation_euler = (0, 0, t * .4)
    S.field_e.default_value = 2.2 * k * (1 - .62 * ins) + 2.5 * sum(a * math.exp(-max(0, t - B['asm'] - h) * 5) for h, a in HITS if t > B['asm'] + h)
    w = (t - B['pulse']) / 1.5
    S.wave.hide_render = not 0 < w < 1
    if 0 < w < 1:
        S.wave.location = heart
        S.wave.scale = (.3 + 34 * w ** 1.4,) * 3
        S.wave_e.default_value = 7.0 * (1 - w) ** 1.6


# ------------------------------------------------------------------ camera
def camera(S, t):
    kh, hh = BD.headw(S.kat, -.1), BD.headw(S.hero, -.1)
    k0, h0 = S.kat['arm'].location.copy(), S.hero['arm'].location.copy()
    k0.z = h0.z = 0
    sh = shake_at(t)
    S.cam.data.clip_start = .05
    st = lambda p, a, l, s=1.0: C.set_cam(S, p, a, l, shake=sh * s, t=t)
    L = lambda n, i=0: LINES[n][i]
    MW = S.mm.world
    KA = O + K_AT
    if t < L(0) - .15:                                                    # she staggers, and goes down
        k = seg(t, 0, L(0))
        st(O + V(lerp(-4.1, -3.7, k), lerp(-.7, -.5, k), lerp(1.2, 1.0, k)), O + V(0, .42, lerp(1.0, .85, k)), 25)
    elif t < L(1) - .2:
        st(KA + V(-.50, -1.55, .80), kh + V(0, 0, -.02), 42)
    elif t < B['glance'] - .1:                                            # up at the radiographer, from beside Katrina
        st(KA + V(.62, .75, 1.12), hh + V(0, 0, -.06), 38)
    elif t < L(2) - .15:                                                  # her glance: the pages behind her, the walls
        k = seg(t, B['glance'], L(2))
        st(KA + V(lerp(-1.05, -1.15, k), -2.15, .72), kh + V(.18, 0, .22), 30)
    elif t < L(3) - .2:
        st(KA + V(-.34, -1.3, .84), kh, 48)
    elif t < L(4) - .35:
        st(h0 + V(.38, 1.55, 1.40), hh, 46)
    elif t < B['reach'] - .05:
        k = seg(t, L(4) - .3, B['reach'])
        st(KA + V(-.30, lerp(-1.35, -1.15, k), .86), kh, 50)
    elif t < B['eyes'] - .15 or B['open'] - .15 <= t < B['out'] + .15:    # the pouch: the very framing of the cliff scene
        b = VV.body(S.kat)
        hip = b['H'] + b['R'] * .14 + b['F'] * .12 - b['U'] * .06
        st(hip + b['F'] * 1.05 + b['R'] * .45 + V(0, 0, .22), hip, 45)
    elif t < B['open']:                                                   # she shuts her eyes
        st(KA + V(-.16, -1.02, .92), kh, 58)
    elif t < B['tremble'] + .1:                                           # the Heart between us and her face
        k = seg(t, B['out'], B['tremble'])
        g = S.gem.location
        st(KA + V(lerp(-.42, -.28, k), lerp(-1.12, -1.0, k), .90), kh.lerp(g, .36), 46)
    elif t < L(6) - .3:                                                   # the skull trembles
        k = seg(t, B['tremble'], L(6))
        st(O + V(lerp(-6.8, -6.4, k), -8.2, 3.2), O + V(.6, 4.5, 4.6), 20)
    elif t < L(7) - .2:
        st(h0 + V(.42, 1.6, 1.36), hh, 44)
    elif t < B['up'] - .1:                                                # she gets up with it
        k = seg(t, L(7), B['up'])
        st(KA + V(-.62, -1.75, lerp(.9, 1.15, k)), kh + V(0, 0, -.08), 38)
    elif t < L(8) - .25:                                                  # it goes up over her head
        k = seg(t, B['up'], L(8))
        st(KA + V(-.55, -1.7, .62), kh + V(0, 0, lerp(-.05, .25, k)), 30)
    elif t < B['pulse'] - .35:                                            # "Just this once."
        k = seg(t, L(8), B['pulse'])
        st(KA + V(-.30, lerp(-1.4, -1.2, k), 1.40), kh + V(-.02, 0, .03), 46)
    elif t < B['rise'] + 1.15:                                            # the pulse goes through the cranium
        k = seg(t, B['pulse'] - .3, B['rise'] + 1.2)
        st(O + V(-3.2, lerp(-6.6, -7.4, k), 1.5), O + V(.6, 4.0, lerp(2.6, 3.3, k)), 21)
    elif t < B['asm'] - .55:                                              # loose bone lifts off the floor
        k = seg(t, B['rise'] + 1.1, B['asm'])
        st(O + V(-4.2, -3.6, .75), O + V(-10, 5.5, lerp(.8, 3.2, k)), 26)
    elif t < B['asm'] + 1.0:                                              # she is lifted, and does not enjoy it
        st(kh + V(-1.0, -3.3, -.75), kh + V(0, 0, -.35), 38)
    elif t < B['asm'] + 3.55:                                             # he comes together round her
        k = (t - B['asm'] - 1.0) / 2.6
        a = math.radians(lerp(-116, -97, ez(k)))
        c = O + MM_AT
        st(c + V(math.cos(a) * 15.5, math.sin(a) * 14.5, lerp(1.2, 2.0, k)), c + V(0, 0, lerp(7.2, 6.8, k)), 23)
    elif t < B['asm'] + 4.95:                                             # a hand, finger by finger
        k = (t - B['asm'] - 3.55) / 1.4
        h = MW('hand.L').lerp(MW('f21.L', True), .45)
        st(h + V(lerp(-2.0, -1.5, k), -4.6, .7), h, 36, .6)
    elif t < B['wake'] + .55:                                             # the skull settles; its eyes light
        k = seg(t, B['asm'] + 4.95, B['wake'] + .5)
        h = MW('head').lerp(MW('head', True), .45)
        st(h + V(1.6, lerp(-8.6, -7.2, k), .5), h + V(0, 0, .5), 40, .6)
    elif t < B['chest'] - .08:                                            # all of him, over the radiographer
        k = seg(t, B['wake'] + .5, B['chest'])
        st(h0 + V(lerp(-1.1, -1.4, k), lerp(-2.9, -3.7, k), .62), O + V(0, 8, lerp(6.3, 6.7, k)), 22)
    elif t < B['enter'] + .15:                                            # his chest splits down the heart, and the ribs swing out past her
        k = seg(t, B['chest'], B['enter'] + .2)
        c = MW('chest').lerp(MW('chest', True), .4)
        st(c + V(lerp(1.0, .6, k), lerp(-8.6, -9.2, k), lerp(2.3, 2.0, k)), c + V(0, 0, -.45), 33, .7)
    elif t < B['shut'] - .1:                                              # she drifts back and up into the space
        k = seg(t, B['enter'], B['shut'])
        c = MW('chest').lerp(MW('chest', True), .4)
        st(c + V(lerp(-5.6, -4.6, k), lerp(-6.6, -5.9, k), lerp(.5, .9, k)), c.lerp(S.kat['arm'].location + V(0, 0, .95), .45), 33, .7)
    elif t < B['closed'] + .6:                                            # and they shut on her
        k = seg(t, B['shut'] - .1, B['closed'] + .5)
        c = S.kat['arm'].location + V(0, 0, 1.25)
        st(c + V(lerp(-.9, -.7, k), lerp(-5.2, -4.7, k), -.25), c, 40, .7)
    elif t < L(9) - .25:                                                  # whole, over the radiographer
        k = seg(t, B['closed'] + .6, L(9))
        st(h0 + V(lerp(1.3, 1.6, k), lerp(-3.4, -4.0, k), .6), O + V(0, 8, lerp(6.6, 6.9, k)), 21)
    elif t < B['fight'] - .55:                                            # "Okay... that's new."
        st(h0 + V(.35, 1.75, 1.72), hh + V(0, 0, -.03), 42)
    elif t < B['wide'] - .05:                                             # Katrina between his ribs, speaking with his voice
        k = seg(t, B['fight'] - .5, B['wide'])
        st(kh + V(lerp(-.80, -.66, k), lerp(-2.35, -2.15, k), -.12), kh + V(.02, 0, -.10), 46, .2)
        S.cam.data.clip_start = lerp(1.86, 1.64, k)                       # as if from inside: the ribs between us and her are left out
    else:                                                                 # the two sides of phase 2
        k = seg(t, B['wide'], LENGTH)
        st(O + V(lerp(-3.1, -3.4, k), lerp(-5.6, -6.6, k), .62), O + V(.2, 8, lerp(5.7, 6.0, k)), 21.5)


def lights(S, t):
    cam = S.cam.location
    storm = seg(t, B['pulse'], B['asm'] + 1.5)
    low = kneel_k(t)
    for ch, rig, key in ((S.hero, S.rig_h, 8.0), (S.kat, S.rig_k, 11.0 + 7 * low)):
        hd = ch['rig'].world('head')
        behind = ch is S.hero and cam.y < hd.y
        F.aim_rig(rig, hd, cam.copy(), key * (1 + 1.6 * storm if behind else 1 - .35 * storm))
        far = (hd - cam).length > 14
        for o in rig.values():
            o.hide_render = far
        rig['Rim'].data.energy *= 1.5 + storm
        rig['Fill'].data.energy *= 1.8 + (2.2 * low if ch is S.kat else 0)


def apply(S, t):
    F.SMOOTH = False
    BD.reset_poses(S)
    lit = set_marrow(S, t)                             # first: she rides in his ribs
    bpy.context.view_layer.update()
    with J.SceneClock():
        F.STATE['acc'] = {}
        BD.gather(S, t)
        F.STATE['t'] = F.STATE['tn'] = t
        F.STATE['rec'] = None
        leans = pose_chars(S, t)
        for who, ch in (('hero', S.hero), ('kat', S.kat)):
            J.bend(ch['rig'], leans[who])
        F.STATE['acc'] = {}
    k, fl = kneel_k(t), seg(t, B['lift'], B['lift'] + 1.0)
    foot(S.kat, 'Right', 62 * k + 48 * fl, -55 * k)
    foot(S.kat, 'Left', 40 * fl)
    shut = seg(t, B['eyes'] + .25, B['eyes'] + .65) - seg(t, B['open'] + 1.4, B['open'] + 1.7)
    bl = S.kat['face3d'].keys['Blink']
    bl.value = max(bl.value, shut)
    for o, lv in S.lids:
        o.hide_render = shut < .35
        lv.default_value = C.clamp((shut - .3) / .5)
    bpy.context.view_layer.update()
    kat_state(t)
    hero_state(t)
    BD.ik_arms(S)
    bpy.context.view_layer.update()
    heart = set_heart(S, t)
    set_frags(S, t)
    CR.set_pages(S.cr, .35 + .3 * seg(t, B['pulse'], B['pulse'] + 1), t, S.page_glow)
    CR.set_display(S.cr, 0.0, t)
    S.cr['drop'](t - B['pulse'] if t > B['pulse'] - .05 else t - B['tremble'] if t > B['tremble'] else None)
    S.sparks(t)
    bpy.context.view_layer.update()
    set_light(S, t, lit, heart)
    camera(S, t)
    lights(S, t)
    bpy.context.view_layer.update()


def render(S, t, path):
    apply(S, t)
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


_build = BD.build
BD.build, BD.render = build, render


def main():
    BD.main()


if __name__ == '__main__':
    main()
