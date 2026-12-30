"""A fuller talking mouth for a Tripo face whose smile is painted on.

faces.py opens a mouth over the painted lips, but the painted smile stays put behind it, so she seems to smile with
her mouth shut while she talks. Here a patch of her own skin colour (filled in from round the mouth) hides the painted
one, and lips are drawn on it that open, widen, and bend with her mood. upgrade() swaps it in on a faces.Face.
"""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

import faces

HW, UP, DN = .030, .0115, .0205          # how far the patch reaches from the mouth: sideways, up, down
# a: half width of the shut mouth (mm); lip: how far the lips reach past the opening (sideways, up/down) and how pointed; tint, k: their colour
STYLE = {'radiographer_f': dict(a=10.5, lip=(3.2, 2.4, 2.3), edge=.55, tint=(.80, .52, .50), k=.75, gain=1.55),
         'heroine': dict(a=11.5, lip=(2.6, 6.6, 1.7), edge=.70, tint=(.70, .46, .42), k=.92, gain=1.4),
         'major_tomlin': dict(a=10.0, lip=(1.2, 2.2, 1.6), edge=.55, tint=(.62, .36, .32), k=.6, gain=1.3, beard=True)}
# beard: keep his own chin (bare skin and goatee) and hide only the painted lips; the patch stops where the moustache starts


def _lin(c):
    c = np.asarray(c, float)
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def _mat(name, st):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes, nt.links

    def val(n, v):
        x = N.new('ShaderNodeValue')
        x.name, x.outputs[0].default_value = n, v
        return x.outputs[0]

    def mth(op, a, b=0.0, c=None):
        n = N.new('ShaderNodeMath')
        n.operation = op
        for i, s in enumerate((a, b) if c is None else (a, b, c)):
            if isinstance(s, (int, float)):
                n.inputs[i].default_value = s
            else:
                L.new(s, n.inputs[i])
        return n.outputs[0]

    def mix(k, a, b):
        n = N.new('ShaderNodeMix')
        n.data_type = 'RGBA'
        L.new(k, n.inputs[0])
        for i, s in ((6, a), (7, b)):
            if isinstance(s, tuple):
                n.inputs[i].default_value = (*s, 1)
            else:
                L.new(s, n.inputs[i])
        return n.outputs[2]

    def soft(e, lo, hi):
        """1 where e < lo, 0 where e > hi."""
        x = N.new('ShaderNodeMapRange')
        x.interpolation_type = 'SMOOTHSTEP'
        L.new(e, x.inputs[0])
        for i, v in ((1, lo), (2, hi), (3, 1.0), (4, 0.0)):
            x.inputs[i].default_value = v
        return x.outputs[0]
    op, wd, cv = val('Open', 0.0), val('Wide', .55), val('Curve', 0.0)
    sep = N.new('ShaderNodeSeparateXYZ')
    L.new(N.new('ShaderNodeTexCoord').outputs['UV'], sep.inputs[0])
    x = mth('MULTIPLY', mth('SUBTRACT', sep.outputs[0], .5), 2 * HW * 1000)                     # millimetres on a 1 m figure
    z = mth('SUBTRACT', mth('MULTIPLY', sep.outputs[1], (UP + DN) * 1000), DN * 1000)
    a = mth('ADD', st['a'], mth('MULTIPLY', wd, 9.5))
    b = mth('MULTIPLY', op, 12.5)
    z = mth('SUBTRACT', z, mth('MULTIPLY', cv, mth('MULTIPLY', x, x)))                          # corners up or down
    up = mth('GREATER_THAN', z, 0.0)
    h = mth('MULTIPLY', b, mth('SUBTRACT', 1.0, mth('MULTIPLY', up, .62)))                      # it opens mostly downward

    def ell(grow):
        return mth('ADD', mth('POWER', mth('ABSOLUTE', mth('DIVIDE', x, mth('ADD', a, grow))), 2.3),
                   mth('POWER', mth('ABSOLUTE', mth('DIVIDE', z, mth('ADD', h, grow * .75))), 2.0))
    hole = mth('MULTIPLY', soft(ell(.25), .86, 1.0), mth('MINIMUM', mth('MULTIPLY', op, 14.0), 1.0))
    line = soft(ell(.95), .72, 1.0)                                                             # the lips' dark edge: a line when shut
    gx, gz, pw = st['lip']
    lip = soft(mth('ADD', mth('POWER', mth('ABSOLUTE', mth('DIVIDE', x, mth('ADD', a, gx))), pw),
                   mth('POWER', mth('ABSOLUTE', mth('DIVIDE', z, mth('ADD', h, gz))), 2.0)), st['edge'], 1.0)
    rel = mth('DIVIDE', z, mth('MAXIMUM', h, .3))
    teeth = mth('MULTIPLY', mth('MULTIPLY', up, mth('GREATER_THAN', op, .14)), soft(mth('ABSOLUTE', mth('DIVIDE', x, a)), .74, .86))
    tongue = mth('MULTIPLY', soft(rel, -.62, -.42), mth('GREATER_THAN', op, .2))
    inner = mix(mth('MULTIPLY', tongue, .85), mix(teeth, (.055, .010, .012), (.74, .69, .62)), (.42, .085, .085))
    skin = N.new('ShaderNodeVertexColor')
    skin.layer_name = 'Skin'
    lipc = N.new('ShaderNodeMix')
    lipc.data_type, lipc.blend_type = 'RGBA', 'MULTIPLY'
    lipc.inputs[0].default_value = 1.0
    L.new(skin.outputs[0], lipc.inputs[6])
    lipc.inputs[7].default_value = (*st['tint'], 1)
    col = mix(mth('MULTIPLY', lip, st['k']), skin.outputs[0], lipc.outputs[2])
    col = mix(mth('MULTIPLY', line, .85), col, (.13, .028, .018))
    col = mix(hole, col, inner)
    p = N.new('ShaderNodeBsdfPrincipled')
    p.name = 'Skin BSDF'
    L.new(col, p.inputs['Base Color'])
    u2, v2 = mth('ABSOLUTE', mth('MULTIPLY', mth('SUBTRACT', sep.outputs[0], .5), 2.0)), mth('ABSOLUTE', mth('MULTIPLY', mth('SUBTRACT', sep.outputs[1], .5), 2.0))
    r = mth('ADD', mth('POWER', u2, 3.0), mth('POWER', v2, 3.0))
    L.new(soft(r, .5, .98), p.inputs['Alpha'])
    o = N.new('ShaderNodeOutputMaterial')
    L.new(p.outputs[0], o.inputs['Surface'])
    try:
        m.surface_render_method = 'DITHERED'
    except AttributeError:
        pass
    return m


def upgrade(fc, rig, folder):
    arm, mesh = rig.arm, rig.mesh
    me, mk = mesh.data, faces.MARKS[folder]
    cs = [Vector(c) for c in mk['corners']]
    mouth = Vector(((cs[0].x + cs[1].x) / 2 + .0012, mk['mouth'][1], mk['mouth'][2]))
    es = (Vector(mk['eyes'][0]['c']) - Vector(mk['eyes'][1]['c'])).length
    M = arm.matrix_world.inverted() @ mesh.matrix_world
    src = me.shape_keys.key_blocks['Basis'].data if me.shape_keys else me.vertices
    bvh = BVHTree.FromPolygons([M @ v.co for v in src], [tuple(p.vertices) for p in me.polygons])
    nt = me.materials[0].node_tree
    bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    im = bs.inputs['Base Color'].links[0].from_node.image
    w, h = im.size
    px = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)
    uvl = me.uv_layers.active.data
    fwd = Vector((0, -1, 0))
    nx, nz = 34, 24
    good = []
    verts, uvs, col = [], [], np.zeros((nz + 1, nx + 1, 3))
    from mathutils.geometry import barycentric_transform
    for j in range(nz + 1):
        for i in range(nx + 1):
            q = mouth + Vector(((i / nx * 2 - 1) * HW, 0, -DN + (UP + DN) * j / nz))
            hit = bvh.ray_cast(q + fwd * es, -fwd, es * 4)
            at = hit[0] if hit[0] is not None else q
            verts.append(at + hit[1] * es * .012 * (1 if hit[1].y < 0 else -1) + fwd * es * .030 if hit[0] is not None else at)
            uvs.append((i / nx, j / nz))
            good.append(hit[0] is not None and abs(hit[1].y) > .3 and at.y - mouth.y < es * .75)
            if hit[2] is not None:
                li = list(me.polygons[hit[2]].loop_indices)
                best = None
                for a in range(1, len(li) - 1):                                 # which half of the quad
                    t = [li[0], li[a], li[a + 1]]
                    P = [M @ src[me.loops[k].vertex_index].co for k in t]
                    b = barycentric_transform(at, *P, *(Vector((*uvl[k].uv, 0)) for k in t))
                    g = sum((at - x).length for x in P)
                    if best is None or g < best[0]:
                        best = (g, b)
                b = best[1]
                y0, x0 = int(b.y % 1 * (h - 1)), int(b.x % 1 * (w - 1))
                col[j, i] = np.median(px[max(0, y0 - 3):y0 + 4, max(0, x0 - 3):x0 + 4, :3].reshape(-1, 3), 0)
    src_col = col.copy()
    # skin filled in from the patch's rim
    edge = np.zeros(col.shape[:2], bool)
    edge[:2], edge[-2:], edge[:, :2], edge[:, -2:] = True, True, True, True
    med = np.median(col[edge], 0)
    off = np.abs(col - med).max(-1) > .16                                       # hair, a stray mark: not skin
    col[off] = med
    fill = np.where(edge[..., None], col, med)
    for _ in range(900):
        s = (np.roll(fill, 1, 0) + np.roll(fill, -1, 0) + np.roll(fill, 1, 1) + np.roll(fill, -1, 1)) / 4
        fill = np.where(edge[..., None], fill, s)
    if STYLE[folder].get('beard'):
        zs = np.array([-DN + (UP + DN) * j / nz for j in range(nz + 1)])
        lum = src_col.mean(-1)
        lo = int(np.argmin(np.abs(zs + .0048)))
        fill = src_col.copy()
        skin = np.median(src_col[lo][lum[lo] > np.percentile(lum[lo], 55)], 0)
        for j in range(nz + 1):
            if zs[j] > -.0048:
                fill[j] = np.where((np.abs(np.linspace(-1, 1, nx + 1)) < .62)[:, None], skin, src_col[lo])
        for _ in range(6):                                                      # soften where the two meet
            pad = np.pad(fill, ((1, 1), (1, 1), (0, 0)), 'edge')
            fill = (pad[:-2, 1:-1] + pad[2:, 1:-1] + pad[1:-1, :-2] + pad[1:-1, 2:]) / 4
        for j in range(nz + 1):
            for i in range(nx + 1):
                if zs[j] > .0005 and (lum[j, i] < skin.mean() * .72 or zs[j] > .004):
                    good[j * (nx + 1) + i] = False
    fc_ = []
    for j in range(nz):
        for i in range(nx):
            a = j * (nx + 1) + i
            f = (a, a + 1, a + nx + 2, a + nx + 1)
            if all(good[v] for v in f):                                         # nothing past the edge of her jaw
                fc_.append(f)
    m2 = bpy.data.meshes.new('TalkMouth')
    m2.from_pydata([tuple(v) for v in verts], [], fc_)
    m2.polygons.foreach_set('use_smooth', [True] * len(fc_))
    ul = m2.uv_layers.new(name='UVMap')
    for lp in m2.loops:
        ul.data[lp.index].uv = uvs[lp.vertex_index]
    at = m2.color_attributes.new('Skin', 'FLOAT_COLOR', 'POINT')
    rgb = _lin(fill).reshape(-1, 3)
    for i in range(len(verts)):
        at.data[i].color = (*rgb[i], 1)
    st = STYLE[folder]
    mat = _mat('TalkMouth', st)
    for k in ('Roughness', 'Specular IOR Level', 'Metallic'):
        if not bs.inputs[k].links:
            mat.node_tree.nodes['Skin BSDF'].inputs[k].default_value = bs.inputs[k].default_value
    if bs.inputs['Roughness'].links:
        mat.node_tree.nodes['Skin BSDF'].inputs['Roughness'].default_value = .6
    m2.materials.append(mat)
    ob = bpy.data.objects.new('TalkMouth', m2)
    for c in mesh.users_collection:
        c.objects.link(ob)
    ob.visible_shadow = False
    # the patch's lower half swings with the jaw, as the chin does
    ob.shape_key_add(name='Basis', from_mix=False)
    sk = ob.shape_key_add(name='Jaw', from_mix=False)
    om, hw = Vector(mk['mouth']), mk['mouth_hw']
    piv = Vector((om.x, om.y + es * .75, om.z + es * .12))
    R = Matrix.Rotation(math.radians(11), 3, 'X')
    for i, p in enumerate(verts):
        k = faces._smooth(om.z - p.z, -es * .02, es * .28) * (1 - faces._smooth(abs(p.x - om.x), hw * 1.6, hw * 3.2))
        if k > 0:
            sk.data[i].co = p + (R @ (p - piv) + piv - p) * k
    bone = arm.data.bones[faces.P + 'Head']
    ob.parent, ob.parent_type, ob.parent_bone = arm, 'BONE', bone.name
    ob.matrix_parent_inverse = Matrix.Identity(4)
    ob.matrix_basis = (bone.matrix_local @ Matrix.Translation((0, bone.length, 0))).inverted()
    bpy.data.objects.remove(fc.mouth_obj, do_unlink=True)
    fc.mouth_obj, fc.mouth_mat = ob, mat
    base = fc.set

    def set_(open_=0.0, wide=.55, jaw=0.0, blink=0.0, mood=(0, 0, 0)):
        up, down, smile = mood
        o = min(1.0, open_ * st['gain'])
        gape = .13 * max(0.0, up - down - .4)                                   # shocked: her lips stay parted
        o = max(o, gape)
        base(open_=o, wide=wide, jaw=o * .8, blink=blink, mood=(up, down, smile))
        mat.node_tree.nodes['Curve'].outputs[0].default_value = .007 * smile + .0016 - .0075 * down * (1 - smile) - .004 * up * (1 - smile)
        sk.value = o * .8
    fc.set = set_
    return fc


def cling(fc, rig):
    """Let the lips move with the skin under them, not with the head bone alone: the corners of the mouth are pulled a little by the neck too,
    so when she lifts her chin or turns, the painted mouth would slide out from behind the drawn one. Call it after upgrade()."""
    arm, mesh, ob = rig.arm, rig.mesh, fc.mouth_obj
    me = mesh.data
    M = arm.matrix_world.inverted() @ mesh.matrix_world
    src = me.shape_keys.key_blocks['Basis'].data if me.shape_keys else me.vertices
    co = [M @ v.co for v in src]
    bvh = BVHTree.FromPolygons(co, [tuple(p.vertices) for p in me.polygons])
    names = {g.index: g.name for g in mesh.vertex_groups}
    n = len(ob.data.vertices)
    W = [dict() for _ in range(n)]
    base = ob.data.shape_keys.key_blocks['Basis'].data
    for i in range(n):
        at, _, k, _ = bvh.find_nearest(base[i].co)
        tot = 0.0
        for v in me.polygons[k].vertices:
            q = 1 / ((co[v] - at).length + 1e-5)
            for g in me.vertices[v].groups:
                if names.get(g.group) in arm.data.bones:
                    W[i][names[g.group]] = W[i].get(names[g.group], 0) + g.weight * q
                    tot += g.weight * q
        W[i] = {b: w / tot for b, w in W[i].items()}
    E = [(e.vertices[0], e.vertices[1]) for e in ob.data.edges]                     # even them out a little, so that the lips stay smooth
    for _ in range(3):
        nb = [[] for _ in range(n)]
        for a, b in E:
            nb[a].append(b)
            nb[b].append(a)
        W = [{k: .5 * W[i].get(k, 0) + .5 * sum(W[j].get(k, 0) for j in nb[i]) / len(nb[i]) for k in set(W[i]).union(*(W[j] for j in nb[i]))} if nb[i] else W[i] for i in range(n)]
    ob.parent_type = 'OBJECT'
    ob.parent_bone = ''
    ob.matrix_parent_inverse = Matrix.Identity(4)
    ob.matrix_basis = Matrix.Identity(4)
    for i, w in enumerate(W):
        for b, k in w.items():
            (ob.vertex_groups.get(b) or ob.vertex_groups.new(name=b)).add([i], k, 'REPLACE')
    m = ob.modifiers.new('Armature', 'ARMATURE')
    m.object = arm
    own = next((x for x in mesh.modifiers if x.type == 'ARMATURE'), None)
    if own:
        m.use_deform_preserve_volume = own.use_deform_preserve_volume
