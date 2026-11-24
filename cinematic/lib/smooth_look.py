"""The smooth 3D look for the cinematic: turns the cel-shaded vault into a lit,
textured set so it sits with the Tripo characters.

apply(S) rebuilds the set's materials as physically based surfaces with
procedural detail, swaps the banded light shapes for real light and volume,
and sets up the renderer. Call it once after vault.build().
"""
import bpy
from mathutils import Vector
import akcore as ak

# key in vault.materials(): (colour, kind). kind: stone, slab, metal, cloth, plain, dark
TABLE = {
    'cs0': ('#2e3443', 'stone'), 'cs1': ('#373d4c', 'stone'), 'cs2': ('#292f3c', 'stone'), 'cs3': ('#323a44', 'stone'),
    'cstain': ('#22262e', 'stone'), 'cf0': ('#3a3e49', 'slab'), 'cf1': ('#32363f', 'slab'), 'cf2': ('#2c3038', 'slab'),
    'crubble': ('#3c414c', 'stone'), 'frame0': ('#4a4a54', 'stone'), 'frame1': ('#5a5a65', 'stone'),
    'cmortar': ('#0f1115', 'dark'), 'niche': ('#171a21', 'dark'), 'cgrout': ('#0d0e11', 'dark'), 'ceil': ('#0c0d10', 'dark'),
    'wood': ('#3e2e1a', 'plain'), 'wood_rot': ('#33261a', 'plain'), 'rail': ('#4e5260', 'metal'),
    'gold': ('#d0993a', 'metal'), 'gold_dk': ('#9c6a1e', 'metal'), 'gold_lt': ('#e2b85a', 'metal'),
    'iron': ('#2a2622', 'metal'), 'corner': ('#b88a3a', 'metal'),
    'ts0': ('#8f7a60', 'stone'), 'ts1': ('#806c55', 'stone'), 'ts2': ('#9a856a', 'stone'), 'ts3': ('#887560', 'stone'),
    'tstain': ('#665342', 'stone'), 'trubble': ('#806e58', 'stone'),
    'tmortar': ('#241a12', 'dark'), 'tgrout': ('#1a120c', 'dark'), 'tniche': ('#4a3828', 'stone'),
    'tf0': ('#7c6a54', 'slab'), 'tf1': ('#6e5e4a', 'slab'), 'tf2': ('#88745c', 'slab'),
    'tceil': ('#3a2e22', 'stone'), 'tceil2': ('#332819', 'stone'),
    'column': ('#96826a', 'stone'), 'column_cap': ('#7e6c56', 'stone'), 'plaster': ('#b09a78', 'stone'),
    'altar0': ('#a89a84', 'stone'), 'altar1': ('#938572', 'stone'), 'altar2': ('#b4a692', 'stone'), 'stone': ('#8a7c68', 'stone'),
    'root': ('#3a2a1a', 'plain'), 'scroll': ('#d8c898', 'plain'), 'scroll_end': ('#a88a5a', 'plain'),
    'tablet': ('#9a6a44', 'stone'), 'tablet_dk': ('#7a5034', 'stone'), 'skull': ('#e2d6b8', 'plain'),
    'jar0': ('#c8b48a', 'plain'), 'jar1': ('#a88e64', 'plain'), 'jarlid0': ('#5a7a8a', 'plain'), 'jarlid1': ('#8a5a3a', 'plain'),
    'leather': ('#4a2a1c', 'plain'), 'pages': ('#ddd0aa', 'plain'),
}
IMAGE_KEYS = ('cover', 'page', 'first')


def _surface(m, color, kind, image=None):
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes, nt.links
    out = N.new('ShaderNodeOutputMaterial')
    p = N.new('ShaderNodeBsdfPrincipled')
    L.new(p.outputs[0], out.inputs['Surface'])
    base = ak.lin(color) if color else (1, 1, 1, 1)
    rough = {'stone': .92, 'slab': .78, 'metal': .36, 'plain': .7, 'dark': 1.0}[kind]
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = 1.0 if kind == 'metal' else 0.0
    p.inputs['Base Color'].default_value = base
    if image is not None:
        t = N.new('ShaderNodeTexImage')
        t.image = image
        t.interpolation = 'Linear'
        L.new(t.outputs['Color'], p.inputs['Base Color'])
    if kind not in ('stone', 'slab'):
        return
    tc = N.new('ShaderNodeTexCoord')
    # broad mottling of the colour
    big = N.new('ShaderNodeTexNoise')
    big.inputs['Scale'].default_value = 1.7
    big.inputs['Detail'].default_value = 7.0
    big.inputs['Roughness'].default_value = .62
    L.new(tc.outputs['Object'], big.inputs['Vector'])
    ramp = N.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = .3, .7
    ramp.color_ramp.elements[0].color = tuple(c * .52 for c in base[:3]) + (1,)
    ramp.color_ramp.elements[1].color = tuple(min(1, c * 1.32) for c in base[:3]) + (1,)
    L.new(big.outputs[0], ramp.inputs['Fac'])
    if image is None:
        L.new(ramp.outputs[0], p.inputs['Base Color'])
    # pitted surface: fine grain plus chips and cracks
    fine = N.new('ShaderNodeTexNoise')
    fine.inputs['Scale'].default_value = 34.0
    fine.inputs['Detail'].default_value = 9.0
    fine.inputs['Roughness'].default_value = .68
    L.new(tc.outputs['Object'], fine.inputs['Vector'])
    chip = N.new('ShaderNodeTexVoronoi')
    chip.feature = 'DISTANCE_TO_EDGE'
    chip.inputs['Scale'].default_value = 2.6
    warp = N.new('ShaderNodeVectorMath')
    warp.operation = 'ADD'
    L.new(tc.outputs['Object'], warp.inputs[0])
    L.new(big.outputs['Color'], warp.inputs[1])       # wander the cracks so they stop looking like cells
    L.new(warp.outputs[0], chip.inputs['Vector'])
    crack = N.new('ShaderNodeMapRange')
    crack.inputs['From Min'].default_value = 0.0
    crack.inputs['From Max'].default_value = .012
    crack.inputs['To Min'].default_value = .62
    L.new(chip.outputs['Distance'], crack.inputs['Value'])
    mul = N.new('ShaderNodeMath')
    mul.operation = 'MULTIPLY'
    L.new(fine.outputs[0], mul.inputs[0])
    L.new(crack.outputs[0], mul.inputs[1])
    bump = N.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = .6
    bump.inputs['Distance'].default_value = .035
    L.new(mul.outputs[0], bump.inputs['Height'])
    L.new(bump.outputs[0], p.inputs['Normal'])


def _image_of(m):
    if not m.node_tree:
        return None
    for n in m.node_tree.nodes:
        if n.type == 'TEX_IMAGE' and n.image:
            return n.image
    return None


def apply(S):
    sc = bpy.context.scene
    M = S['M']
    for k, (c, kind) in TABLE.items():
        if k in M:
            _surface(M[k], c, kind)
    for k, m in M.items():
        if k in IMAGE_KEYS or k.startswith('panel_'):
            im = _image_of(m)
            if im:
                _surface(m, None, 'plain', image=im)
    # banded light shapes make way for real light
    for ob in sc.objects:
        if ob.get('px_sprite'):
            ob.hide_render = True
    S['chamber']['beam'].hide_render = True
    S['chamber']['dust'].hide_render = True           # the motes read as big diamonds close up; particles later
    # the set's lights were sized for flat shading: dim them, keep shadows only where they count
    for l in bpy.data.lights:
        if l.name == 'Oculus':
            l.energy, l.volume_factor = 2600, 3.6
            l.color, l.spot_size = (.82, .9, 1.0), 0.62          # daylight, against the torches' warmth
        else:
            l.energy *= 2.6 if l.name == 'MuralFill' else .7
            l.volume_factor = 0.0
            l.use_shadow = False
            l.color = tuple(c + (n - c) * .6 for c, n in zip(l.color, (1.0, .93, .84)))    # calm the orange
    sc.world.node_tree.nodes['Background'].inputs[1].default_value = .2
    for k, col, st in (('glyphring', '#ff8a18', .75), ('thread', '#ff9428', .8)):
        e = next(n for n in M[k].node_tree.nodes if n.type == 'EMISSION')
        e.inputs['Color'].default_value, e.inputs['Strength'].default_value = ak.lin(col), st
    # lights in the other half of the set only fill Eevee's shadow budget
    for ob in sc.objects:
        if ob.type == 'LIGHT' and ob.location.y < 32.0:
            ob.hide_render = True
    # a thin haze across the tomb so the oculus light becomes a visible shaft
    me = bpy.data.meshes.new('TombHaze')
    x, y0, y1, h = 7.2, 32.5, 46.2, 8.2
    me.from_pydata([(-x, y0, 0), (x, y0, 0), (x, y1, 0), (-x, y1, 0), (-x, y0, h), (x, y0, h), (x, y1, h), (-x, y1, h)], [],
                   [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    v = bpy.data.materials.new('TombHaze')
    v.use_nodes = True
    v.node_tree.nodes.clear()
    o = v.node_tree.nodes.new('ShaderNodeOutputMaterial')
    pv = v.node_tree.nodes.new('ShaderNodeVolumePrincipled')
    pv.inputs['Density'].default_value = .012
    pv.inputs['Anisotropy'].default_value = .25
    pv.inputs['Color'].default_value = (.9, .85, .75, 1)
    v.node_tree.links.new(pv.outputs[0], o.inputs['Volume'])
    me.materials.append(v)
    hz = bpy.data.objects.new('TombHaze', me)
    sc.collection.objects.link(hz)
    book = S['atlas'].location
    glow = bpy.data.lights.new('AtlasLight', 'POINT')
    glow.energy, glow.color, glow.shadow_soft_size = 9, ak.lin('#ffd890')[:3], .15
    glow.use_shadow, glow.volume_factor = False, 0.0
    g = bpy.data.objects.new('AtlasLight', glow)
    g.location = Vector(book) + Vector((0, -.25, .15))
    sc.collection.objects.link(g)
    # renderer
    e = sc.eevee
    e.use_raytracing = True
    e.volumetric_tile_size = '4'
    e.volumetric_samples = 96
    e.volumetric_end = 60
    sc.view_settings.view_transform = 'AgX'
    for look in ('AgX - Medium High Contrast', 'Medium High Contrast'):
        try:
            sc.view_settings.look = look
            break
        except TypeError:
            continue
    sc.view_settings.exposure = .6


def character_light(name, at, face_yaw, key=24.0, rim=42.0):
    """A soft key from the front-left, a fill, and a cool rim from behind, around
    one character. face_yaw: radians, the way they face (+0 = -Y)."""
    import math
    sc = bpy.context.scene
    fw = Vector((math.sin(face_yaw), -math.cos(face_yaw), 0))
    sd = Vector((fw.y, -fw.x, 0))
    head = Vector(at) + Vector((0, 0, 1.55))
    for tag, off, energy, size, col in (('Key', fw * 2.0 + sd * 1.4 + Vector((0, 0, .9)), key, 1.4, '#fff0dc'),
                                        ('Fill', fw * 2.2 - sd * 1.8 + Vector((0, 0, -.1)), key * .28, 2.2, '#ffe4c8'),
                                        ('Rim', -fw * 1.9 + sd * .9 + Vector((0, 0, .8)), rim, 1.0, '#bcd2ff')):
        l = bpy.data.lights.new(f'{name}_{tag}', 'AREA')
        l.energy, l.size, l.color = energy, size, ak.lin(col)[:3]
        l.volume_factor = 0.0
        l.use_shadow = tag == 'Key'
        o = bpy.data.objects.new(l.name, l)
        o.location = head + off
        o.rotation_euler = (head - o.location).to_track_quat('-Z', 'Y').to_euler()
        sc.collection.objects.link(o)
