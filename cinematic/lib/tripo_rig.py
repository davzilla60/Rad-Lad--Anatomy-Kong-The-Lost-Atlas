"""Loads a rigged Tripo character and drives its Mixamo skeleton from the pose
dictionaries written for the original procedural rig.

The two skeletons have different rest poses (the old one stands in an A pose,
Mixamo in a T) and different bone axes, so joint angles can't be copied. Each
pose is instead solved on the old rig into a rotation in armature space per
bone, then re-expressed on the Mixamo bones.
"""
import glob
import json
import math
import os
import bpy
from mathutils import Euler, Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
with open(os.path.join(HERE, 'legacy_rest.json'), encoding='utf-8') as f:
    LEGACY = json.load(f)
for b in LEGACY:
    b['rest'] = Matrix(b['rest'])
    b['inv'] = b['rest'].inverted()
    b['dir'] = Vector(b['dir'])
LEGACY_BY_NAME = {b['name']: b for b in LEGACY}

P = 'mixamorig:'
SPINE = {'hips': 'Hips', 'spine': 'Spine', 'chest': 'Spine2', 'neck': 'Neck', 'head': 'Head'}
LIMB = {'upper_arm': 'Arm', 'forearm': 'ForeArm', 'hand': 'Hand', 'thigh': 'UpLeg', 'shin': 'Leg'}
FINGERS = {'index': 'Index', 'middle': 'Middle', 'ring': 'Ring', 'pinky': 'Pinky', 'thumb': 'Thumb'}
HAND = {'L': 'Left', 'R': 'Right'}


def _mixamo_name(old):
    if old in SPINE:
        return P + SPINE[old]
    if '.' not in old:
        return None
    parts = old.split('.')
    side = HAND.get(parts[-1])
    if side is None:
        return None
    if parts[0] in LIMB:
        return P + side + LIMB[parts[0]]
    if parts[0] == 'foot':
        return P + side + 'Foot'
    if parts[0] in FINGERS and len(parts) == 3:
        return f'{P}{side}Hand{FINGERS[parts[0]]}{int(parts[1])}'
    return None


class Rig:
    def __init__(self, who, height):
        fbx = glob.glob(os.path.join(ROOT, 'tripo', who, 'rigged', '*.fbx'))[0]
        before = set(bpy.data.objects)
        bpy.ops.import_scene.fbx(filepath=fbx, use_anim=False, ignore_leaf_bones=False)
        new = set(bpy.data.objects) - before
        self.arm = next(o for o in new if o.type == 'ARMATURE')
        self.mesh = next(o for o in new if o.type == 'MESH')
        self.who = who
        bb = [self.mesh.matrix_world @ Vector(c) for c in self.mesh.bound_box]
        self.base = height / (max(v.z for v in bb) - min(v.z for v in bb))
        bones = self.arm.data.bones
        names = {b.name for b in bones}
        self.map = {o: m for o in LEGACY_BY_NAME if (m := _mixamo_name(o)) in names}
        self.back = {m: o for o, m in self.map.items()}
        self.order = [b for b in bones if b.parent is None]
        i = 0
        while i < len(self.order):
            self.order.extend(self.order[i].children)
            i += 1
        self.rest = {b.name: b.matrix_local.to_3x3() for b in bones}
        self.rest_inv = {n: m.inverted() for n, m in self.rest.items()}
        self.align = {}
        for b in bones:
            o = self.back.get(b.name)
            if o and not o.startswith('thumb'):
                d = (b.tail_local - b.head_local).normalized()
                self.align[b.name] = d.rotation_difference(LEGACY_BY_NAME[o]['dir']).to_matrix()
        for pb in self.arm.pose.bones:
            pb.rotation_mode = 'QUATERNION'
        toes = [P + 'LeftToeBase', P + 'RightToeBase']
        self.toes = [self.arm.pose.bones[n] for n in toes]
        self.toe_rest = min(bones[n].head_local.z for n in toes)
        feet = [P + 'LeftFoot', P + 'RightFoot']
        self.feet = [self.arm.pose.bones[n] for n in feet]
        self.foot_rest = min(bones[n].head_local.z for n in feet)
        self.fits = {}

    def solve_code(self, values):
        """{bone: armature-space matrix} for a code pose, without applying it."""
        I = Matrix.Identity(3)
        old = {}
        for b in LEGACY:
            n = b['name']
            parent = old[b['parent']] if b['parent'] else I
            a = values.get(n)
            local = Euler([math.radians(x) for x in a], 'XYZ').to_matrix() if a else I
            old[n] = parent @ b['rest'] @ local @ b['inv']
        for n in ('foot.L', 'foot.R'):
            old[n] = I
        new = {}
        for b in self.order:
            n = b.name
            parent = new[b.parent.name] if b.parent else I
            o = self.back.get(n)
            new[n] = old[o] @ self.align[n] if o and n in self.align else parent
        return new

    def pose(self, values, keep_on_floor=True):
        """values: {old bone: (x, y, z) degrees}, as hu.pose takes."""
        I = Matrix.Identity(3)
        old = {}
        for b in LEGACY:
            n = b['name']
            parent = old[b['parent']] if b['parent'] else I
            a = values.get(n)
            local = Euler([math.radians(x) for x in a], 'XYZ').to_matrix() if a else I
            old[n] = parent @ b['rest'] @ local @ b['inv']
        for n in ('foot.L', 'foot.R'):                # the old rig left the feet to follow the shins
            old[n] = I
        new = {}
        for b in self.order:
            n = b.name
            parent = new[b.parent.name] if b.parent else I
            o = self.back.get(n)
            new[n] = old[o] @ self.align[n] if o and n in self.align else parent
            R = self.rest_inv[n] @ parent.inverted() @ new[n] @ self.rest[n]
            self.arm.pose.bones[n].rotation_quaternion = R.to_quaternion()
        bpy.context.view_layer.update()
        if keep_on_floor:
            mw = self.arm.matrix_world
            low = min((mw @ pb.head).z for pb in self.toes)
            self.arm.location.z -= low - self.toe_rest * self.base
            bpy.context.view_layer.update()

    def world(self, old_bone, tail=False):
        pb = self.arm.pose.bones[self.map[old_bone]]
        return self.arm.matrix_world @ (pb.tail if tail else pb.head)
