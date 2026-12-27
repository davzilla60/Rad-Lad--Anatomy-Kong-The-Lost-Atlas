"""Major Tomlin's pose and face check, before he goes into a scene.
  blender -b --python anim/tomlin_test.py -- <out folder> [pose,pose]"""
import math, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', 'lib')); sys.path.insert(0, H)
import bpy
from mathutils import Matrix, Vector
import tripo_rig, faces, tomlin_coat
A = sys.argv[sys.argv.index('--') + 1:]; OUT = A[0]; ONLY = A[1].split(',') if len(A) > 1 else None; HEIGHT = 1.92; P = 'mixamorig:'
bpy.ops.wm.read_factory_settings(use_empty=True)
rig = tripo_rig.Rig('major_tomlin', HEIGHT); arm, mesh = rig.arm, rig.mesh
arm.scale = [rig.base * s for s in arm.scale]; bpy.context.view_layer.update()
print('TOMLIN bones', len(arm.data.bones), 'verts', len(mesh.data.vertices), 'weighted', sum(1 for v in mesh.data.vertices if v.groups), 'mats', [m.name for m in mesh.data.materials])
low = min((mesh.matrix_world @ Vector(c)).z for c in mesh.bound_box); arm.location.z -= low
fc = faces.Face(rig, 'major_tomlin', 'tomlin') if 'major_tomlin' in faces.MARKS else None
if fc:
    import talk_mouth
    if 'major_tomlin' in talk_mouth.STYLE: fc = talk_mouth.upgrade(fc, rig, 'major_tomlin')
up = lambda: bpy.context.view_layer.update()
def aim(n, d):
    pb = arm.pose.bones[P + n]; up(); h = pb.head.copy(); q = (pb.tail - pb.head).normalized().rotation_difference(Vector(d).normalized())
    pb.matrix = Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h) @ pb.matrix; up()
def roll(n, a):
    pb = arm.pose.bones[P + n]; up(); h = pb.head.copy(); ax = (pb.tail - pb.head).normalized(); pb.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(a), 4, ax) @ Matrix.Translation(-h) @ pb.matrix; up()
def turn(n, x=0, y=0, z=0):
    pb = arm.pose.bones[P + n]; up(); h = pb.head.copy(); R = Matrix.Rotation(math.radians(z), 4, 'Z') @ Matrix.Rotation(math.radians(y), 4, 'Y') @ Matrix.Rotation(math.radians(x), 4, 'X'); pb.matrix = Matrix.Translation(h) @ R @ Matrix.Translation(-h) @ pb.matrix; up()
def curl(s, a, thumb=0):
    for f in ('Index', 'Middle', 'Ring', 'Pinky'):
        for i in (1, 2, 3): turn_local(f'{s}Hand{f}{i}', a)
def turn_local(n, a):
    """close a finger towards the palm (palms face down in the T-pose)"""
    pb = arm.pose.bones.get(P + n)
    if pb: L = pb.bone.matrix_local.to_3x3(); pb.rotation_quaternion = (L.inverted() @ Matrix.Rotation(math.radians(a), 3, L.col[1].cross(Vector((0, 0, -1)))) @ L).to_quaternion()
def rest():
    for pb in arm.pose.bones: pb.matrix_basis = Matrix.Identity(4)
    up()
def down():
    for s, k in (('Left', 1), ('Right', -1)): aim(s + 'Arm', (k * .34, .04, -1)); aim(s + 'ForeArm', (k * .16, -.22, -1)); aim(s + 'Hand', (k * .05, -.2, -1)); curl(s, 28)
def p_tpose(): rest()
def p_stand(): rest(); down(); turn('Head', z=6)
def ik(s, wrist, pole, hand):
    """two-bone reach: wrist to a point, elbow towards the pole"""
    up(); a, f = arm.pose.bones[P + s + 'Arm'], arm.pose.bones[P + s + 'ForeArm']; o = arm.matrix_world.inverted(); w, p, h = o @ Vector(wrist), o @ Vector(pole), Vector(hand)
    A = a.head.copy(); l1, l2 = a.length, f.length; d = w - A; D = min(d.length, (l1 + l2) * .995); d.normalize(); c = (l1 * l1 + D * D - l2 * l2) / (2 * l1 * D); n = (p - A) - (p - A).dot(d) * d; e = A + d * l1 * c + n.normalized() * l1 * math.sqrt(max(0, 1 - c * c))
    aim(s + 'Arm', e - A); aim(s + 'ForeArm', A + d * D - e); aim(s + 'Hand', h)
def p_folded():
    rest(); turn('Spine2', x=-3); [turn(s + 'Shoulder', z=k * -10) for s, k in (('Left', 1), ('Right', -1))]
    ik('Right', (.09, -.33, 1.235), (-.62, .0, 1.05), (.8, .12, .42)); ik('Left', (.02, -.375, 1.29), (.62, .0, 1.10), (-.80, .58, -.08)); curl('Right', 26); curl('Left', 38); turn('Head', x=-4, z=8)
def p_think():
    rest(); down(); ik('Left', (-.10, -.32, 1.20), (.6, .0, 1.0), (-.95, .1, .05)); ik('Right', (-.02, -.31, 1.50), (-.40, -.45, .9), (.12, .18, .8)); curl('Right', 40); curl('Left', 30); turn('Head', x=5, z=-8)
def p_point():
    rest(); down(); turn('Spine2', x=6, z=14); aim('RightArm', (-.35, -.92, .12)); aim('RightForeArm', (-.12, -1, .06)); aim('RightHand', (-.05, -1, .02)); curl('Right', 70); [turn_local(f'RightHandIndex{i}', 0) for i in (1, 2, 3)]
def p_step():
    rest(); down(); aim('LeftUpLeg', (.08, -.46, -1)); aim('LeftLeg', (.04, -.05, -1)); aim('RightUpLeg', (-.08, .30, -1)); aim('RightLeg', (-.04, .62, -1)); turn('RightFoot', x=30)
    aim('LeftArm', (.3, .4, -1)); aim('RightArm', (-.3, -.42, -1)); aim('RightForeArm', (-.1, -.9, -.8))
S = bpy.context.scene; S.render.engine = 'BLENDER_EEVEE'; S.view_settings.view_transform = 'Standard'; S.eevee.taa_render_samples = 32
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.12, .11, .16, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.4
bpy.ops.mesh.primitive_plane_add(size=30); fm = bpy.data.materials.new('f'); fm.use_nodes = True; fm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.10, .08, .11, 1); bpy.context.object.data.materials.append(fm)
def area(loc, e, c, s):
    o = bpy.data.objects.new('a', bpy.data.lights.new('a', 'AREA')); o.data.energy, o.data.color, o.data.size = e, c, s; o.location = loc; o.rotation_euler = (Vector((0, 0, 1.1)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o)
area((-2.4, -3.2, 3.2), 260, (1, .93, .85), 2); area((3, -2.2, 1.6), 90, (.75, .8, 1), 2.4); area((1.6, 3, 2.8), 320, (1, .45, .4), 1.4); area((-2.2, 2.6, 2.4), 160, (.7, .75, 1), 1.4)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera = cam; cam.data.lens = 60
def shot(name, az, at=(0, 0, .98), dist=5.4, el=4, res=(700, 900)):
    if ONLY and name not in ONLY and name.split('_')[0] not in ONLY: return
    tomlin_coat.settle(arm); a, e = math.radians(az), math.radians(el); at = Vector(at); cam.location = at + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * dist
    cam.rotation_euler = (at - cam.location).to_track_quat('-Z', 'Y').to_euler(); S.render.resolution_x, S.render.resolution_y = res; S.render.filepath = os.path.join(OUT, name + '.png'); bpy.ops.render.render(write_still=True); print('SHOT', name, flush=True)
tomlin_coat.vials(mesh)
f = (lambda **k: fc.set(**k)) if fc else (lambda **k: None)
f(mood=(0, 0, .2))
p_tpose(); shot('tpose_f', 0, dist=6, res=(900, 900)); shot('tpose_b', 180, dist=6, res=(900, 900))
p_stand(); shot('stand', 25); p_folded(); shot('folded', 25); shot('folded_s', 80); p_think(); shot('think', 20); p_folded(); shot('hero', 24, at=(0, 0, 1.28), dist=3.1, el=-4, res=(1100, 1200)); p_point(); f(open_=.7, wide=.8, jaw=.6, mood=(0, .9, 0)); shot('point', 35); p_step(); f(mood=(0, .3, 0)); shot('step', 60); shot('step_b', 150)
p_stand(); hd = arm.matrix_world @ arm.pose.bones[P + 'Head'].head; hz = (0, hd.y, hd.z + .13)
for n, k in (('calm', dict(mood=(0, 0, .2))), ('chin', dict()), ('blink', dict(blink=1, mood=(0, 0, .2))), ('laugh', dict(open_=.7, wide=.9, jaw=.6, mood=(.4, 0, .9))), ('shout', dict(open_=1, wide=.7, jaw=.9, mood=(0, 1, 0))), ('ah', dict(open_=.6, wide=.6, jaw=.5)), ('oh', dict(open_=.5, wide=.2, jaw=.45, mood=(1, 0, 0)))):
    f(**k); shot('face_' + n, 12, at=hz if n != 'chin' else (0, hz[1], hz[2] - .08), dist=1.35 if n != 'chin' else .55, res=(500, 560))
# the shared Mixamo clips on him
if not ONLY or 'clip' in ONLY:
    import mixamo_clip
    f(mood=(0, 0, .2))
    for n, ts in (('Walking', (0, .25, .5, .75)), ('Running', (.1, .6)), ('Laughing', (.4,)), ('Talking', (.3,))):
        c = mixamo_clip.Clip(os.path.join(H, '..', 'mixamo', n + '.fbx'))
        for k, t in enumerate(ts): rest(); mixamo_clip.pose_layered(rig, {}, [(c, t * c.duration, lambda b: 1.0)]); up(); shot(f'clip_{n}{k}', 60 if k % 2 == 0 else 145, at=(arm.location.x, arm.location.y, .98))
