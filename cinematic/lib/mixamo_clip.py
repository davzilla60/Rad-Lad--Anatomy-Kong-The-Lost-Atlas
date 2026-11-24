"""Reads a Mixamo clip (FBX, "without skin") into per-bone rotations that a
Tripo rig can play, and layers them over the code-written poses.

Both skeletons use Mixamo bone names and stand in a T pose, but their bone axes
differ, so each frame is stored as a rotation in armature space from the T pose.
"""
import os
import bpy
from mathutils import Matrix, Quaternion, Vector


def short(name):
    return name.split(':')[-1]


def body_frame(pos):
    """A basis fixed to the skeleton, used to line up two armature spaces."""
    up = (pos['Head'] - pos['Hips']).normalized()
    side = (pos['RightArm'] - pos['LeftArm'])
    side = (side - up * side.dot(up)).normalized()
    return Matrix((side, up.cross(side), up)).transposed()


class Clip:
    def __init__(self, path, fps=30):
        self.name = os.path.splitext(os.path.basename(path))[0]
        self.fps = fps
        before = set(bpy.data.objects)
        actions = set(bpy.data.actions)
        bpy.ops.import_scene.fbx(filepath=path, use_anim=True, ignore_leaf_bones=False)
        new = set(bpy.data.objects) - before
        arm = next(o for o in new if o.type == 'ARMATURE')
        a, b = (int(x) for x in arm.animation_data.action.frame_range)
        bones = arm.data.bones
        rest = {x.name: x.matrix_local.to_quaternion() for x in bones}
        self.dirs = {short(x.name): (x.tail_local - x.head_local).normalized() for x in bones}
        self.frame = body_frame({short(x.name): x.head_local.copy() for x in bones})
        self.frames = []
        scene = bpy.context.scene
        for f in range(a, b + 1):
            scene.frame_set(f)
            bpy.context.view_layer.update()
            self.frames.append({short(p.name): p.matrix.to_quaternion() @ rest[p.name].inverted()
                                for p in arm.pose.bones})
        scene.frame_set(0)
        for o in new:
            bpy.data.objects.remove(o, do_unlink=True)
        for act in set(bpy.data.actions) - actions:
            bpy.data.actions.remove(act)
        self.duration = (len(self.frames) - 1) / fps

    def sample(self, t):
        """Armature-space rotations at time t, looping."""
        n = len(self.frames) - 1
        x = (t % self.duration) * self.fps
        i = min(int(x), n - 1)
        k = x - i
        a, b = self.frames[i], self.frames[i + 1]
        return {name: a[name].slerp(b[name], k) for name in a}


def fit(rig, clip):
    """How this clip's armature space sits on this rig: (frame change, per-bone correction)."""
    bones = rig.arm.data.bones
    C = body_frame({short(x.name): x.head_local.copy() for x in bones}) @ clip.frame.inverted()
    Cq = C.to_quaternion()
    align = {}
    for x in bones:
        s = short(x.name)
        d = (x.tail_local - x.head_local).normalized()
        align[x.name] = d.rotation_difference(Cq @ clip.dirs[s]) if s in clip.dirs else Quaternion()
    return Cq, align


def solve(rig, clip, t):
    """{bone: matrix} in the same form Rig's code poses are solved into."""
    if clip.name not in rig.fits:
        rig.fits[clip.name] = fit(rig, clip)
    Cq, align = rig.fits[clip.name]
    Ci = Cq.inverted()
    s = clip.sample(t)
    out = {}
    for b in rig.order:
        d = s.get(short(b.name))
        q = (Cq @ d @ Ci @ align[b.name]) if d is not None else Quaternion()
        out[b.name] = q.to_matrix()
    return out


def pose_layered(rig, values, layers, keep_on_floor=True):
    """Code pose first, then each (clip, time, weight(bone short name)) on top.

    Blending is done joint by joint, relative to the parent, so an arm left on
    its code pose still rides on a spine that the clip is moving.
    """
    I = Matrix.Identity(3)
    code = rig.solve_code(values)
    solved = [(solve(rig, c, t), w) for c, t, w in layers]
    final = {}
    for b in rig.order:
        n = b.name
        p = b.parent.name if b.parent else None
        q = ((code[p].inverted() @ code[n]) if p else code[n]).to_quaternion()
        for sol, w in solved:
            k = w(short(n))
            if k > 0:
                c = ((sol[p].inverted() @ sol[n]) if p else sol[n]).to_quaternion()
                q = q.slerp(c, k)
        final[n] = (final[p] if p else I) @ q.to_matrix()
        pb = rig.arm.pose.bones[n]
        pb.rotation_quaternion = (rig.rest_inv[n] @ q.to_matrix() @ rig.rest[n]).to_quaternion()
    bpy.context.view_layer.update()
    if keep_on_floor:
        mw = rig.arm.matrix_world
        low = min(min((mw @ pb.head).z - rig.toe_rest * rig.base for pb in rig.toes),
                  min((mw @ pb.head).z - rig.foot_rest * rig.base for pb in rig.feet))
        rig.arm.location.z -= low
        bpy.context.view_layer.update()


def ground_speed(rig, clip, samples=90):
    """How fast an in-place clip's planted foot slides back, in m per clip second.

    Playing the clip so its time advances by distance / this speed keeps the
    feet still on the floor whatever pace the character is moved at.
    """
    key = ('speed', clip.name)
    if key in rig.fits:
        return rig.fits[key]
    a = rig.arm
    keep = a.location.copy(), a.rotation_euler.copy(), a.scale.copy()
    a.location, a.rotation_euler, a.scale = (0, 0, 0), (0, 0, 0), (rig.base,) * 3
    dt = clip.duration / samples
    prev, rates = None, []
    for i in range(samples + 1):
        pose_layered(rig, {}, [(clip, i * dt, lambda n: 1.0)], keep_on_floor=False)
        mw = a.matrix_world
        hips = mw @ a.pose.bones['mixamorig:Hips'].head
        feet = [mw @ pb.head for pb in rig.feet]
        low = min(range(2), key=lambda j: feet[j].z)
        rel = [f - hips for f in feet]
        if prev is not None and prev[0] == low:
            d = rel[low] - prev[1][low]
            d.z = 0
            rates.append(d.length / dt)
        prev = (low, rel)
    a.location, a.rotation_euler, a.scale = keep
    rates.sort()
    v = rates[len(rates) // 2] if rates else 1.0
    rig.fits[key] = v
    print('GROUND SPEED', rig.who, clip.name, round(v, 2), 'm/s', flush=True)
    return v
