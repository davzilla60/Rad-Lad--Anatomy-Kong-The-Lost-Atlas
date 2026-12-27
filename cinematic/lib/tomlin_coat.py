"""Major Tomlin's coat and vials. Coat: call settle(arm) after every pose. Each side's panels ride the thigh that pushes them, never the other way."""
import math
import bpy
from mathutils import Matrix, Vector
P = 'mixamorig:'


def settle(arm, sway=(0, 0), flare=0):
    """sway = extra degrees (back, sideways) for wind or a turn; flare opens the whole skirt"""
    bpy.context.view_layer.update(); hips = arm.pose.bones[P + 'Hips']; H = (hips.matrix @ hips.bone.matrix_local.inverted()).to_3x3()
    for s, side, m in (('L', 'Left', 1), ('R', 'Right', -1)):
        def swing(n):
            b = arm.pose.bones[P + side + n]; d = H.inverted() @ (b.tail - b.head); r = b.bone.tail_local - b.bone.head_local
            return math.degrees(math.atan2(-d.y, -d.z) - math.atan2(-r.y, -r.z)), math.degrees(math.atan2(d.x * m, -d.z) - math.atan2(r.x * m, -r.z))
        (t, out), (k, _) = swing('UpLeg'), swing('Leg'); fwd, back = max(t, 0), min(t, 0); out = max(out, 0)
        for c, ax, ay, kx in (('F', fwd * .95 + back * .15, out * .8, 0), ('S', t * .35, out * .9 + abs(t) * .12, 0), ('B', back * .9 + fwd * .12, out * .5, min(k - min(t, 0), 0) * .35)):
            for i, (x, y) in enumerate(((ax + sway[0] + (flare if c == 'F' else -flare if c == 'B' else 0), ay + sway[1] * m + flare * .7), (kx + sway[0] * .6 - (fwd * .3 if c == 'F' else 0), sway[1] * m * .5))):
                pb = arm.pose.bones[f'coat{c}{i + 1}.{s}']; L = pb.bone.matrix_local.to_3x3()
                R = Matrix.Rotation(math.radians(-x), 3, 'X') @ Matrix.Rotation(math.radians(-y * m), 3, 'Y')
                pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (L.inverted() @ R @ L).to_quaternion()
    bpy.context.view_layer.update()


def vials(mesh, strength=1.1):
    """the red stimulant glows: emission wherever the paint is the vials' hot red, on the vials only. Returns the strength socket to animate."""
    mat = mesh.data.materials[0]; nt = mat.node_tree; N, L = nt.nodes, nt.links; bs = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); src = bs.inputs['Base Color'].links[0].from_socket
    bs.inputs['Specular IOR Level'].default_value = .18                                      # matte leather, like the rest of the cast
    at = mesh.data.attributes.get('Vial') or mesh.data.attributes.new('Vial', 'FLOAT', 'POINT'); seen = {}; me = mesh.data
    # loose pieces: join seam vertices by position, then keep the pieces that never reach his head
    ids = [seen.setdefault(tuple(round(c, 5) for c in v.co), len(seen)) for v in me.vertices]; par = list(range(len(seen)))
    def find(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for e in me.edges: par[find(ids[e.vertices[0]])] = find(ids[e.vertices[1]])
    top = find(ids[max(range(len(me.vertices)), key=lambda i: me.vertices[i].co.z)])
    for i, k in enumerate(ids): at.data[i].value = 0.0 if find(k) == top else 1.0
    a = N.new('ShaderNodeAttribute'); a.attribute_name = 'Vial'; sp = N.new('ShaderNodeSeparateColor'); L.new(src, sp.inputs[0])
    gt = N.new('ShaderNodeMapRange'); gt.inputs[1].default_value, gt.inputs[2].default_value = .35, .7; L.new(sp.outputs[0], gt.inputs[0])
    m = N.new('ShaderNodeMath'); m.operation = 'MULTIPLY'; L.new(a.outputs['Fac'], m.inputs[0]); L.new(gt.outputs[0], m.inputs[1])
    g = N.new('ShaderNodeMath'); g.name = 'VialGlow'; g.operation = 'MULTIPLY'; L.new(m.outputs[0], g.inputs[0]); g.inputs[1].default_value = strength
    bs.inputs['Emission Color'].default_value = (1, .02, .03, 1); L.new(g.outputs[0], bs.inputs['Emission Strength']); return g.inputs[1]
