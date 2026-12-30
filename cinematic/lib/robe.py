"""A long robe over walking legs: the feet follow the leg bones, and the cloth is pushed forward by whichever leg leads and drawn back by the one behind.
Used by the Vault Keeper (keeper_rig.py hangs the robe from her hips; this shapes it each frame, before the skinning, in a shape key)."""
import bpy
import numpy as np
from mathutils import Quaternion, Vector

import mixamo_clip

P = 'mixamorig:'
sm = lambda x, a, b: (lambda k: k * k * (3 - 2 * k))(np.clip((x - a) / (b - a), 0, 1))
LEGS = ('UpLeg', 'Leg', 'Foot', 'ToeBase')
is_leg = lambda n: any(n.endswith(x) for x in LEGS)


class Robe:
    TOP = .52                                        # the sash, in the rig's own units (she is 1 tall)

    def __init__(self, rig, clip, steps, metres):
        """steps: how many she takes to cover `metres` (each leg passes the other at both ends, so she sets off from a stand and arrives at one)"""
        self.rig, self.clip, self.weight = rig, clip, .7
        me = rig.mesh.data
        rig.mesh.shape_key_add(name='Basis')
        self.key = rig.mesh.shape_key_add(name='robe')
        self.key.value = 1.0
        n = len(me.vertices)
        co = np.empty(n * 3, np.float32)
        me.vertices.foreach_get('co', co)
        self.co = co.reshape(n, 3)
        feet = {g.index for g in rig.mesh.vertex_groups if is_leg(g.name)}
        cloth = np.array([not any(g.group in feet for g in v.groups) for v in me.vertices])
        X, Y, Z = self.co.T
        self.ix = np.flatnonzero(cloth & (Z < self.TOP) & (np.abs(X) < .2))
        x, y, z = self.co[self.ix].T
        self.z = z
        self.s = sm(x, -.075, .075)                  # which leg it hangs over (her left is +x)
        self.f = 1 - sm(y, -.055, .055)              # front of the robe or back
        self.fall = sm(self.TOP - z, 0, .16)
        b = rig.arm.data.bones
        self.rest = {s: [b[P + s + n].head_local.copy() for n in ('UpLeg', 'Leg', 'Foot')] for s in ('Left', 'Right')}
        self.toe0 = min(b[P + s + n].head_local.z for s in ('Left', 'Right') for n in ('Foot', 'ToeBase'))
        self.low0 = {P + s + n: b[P + s + n].head_local.z for s in ('Left', 'Right') for n in ('Foot', 'ToeBase')}
        self.steps, self.metres = steps, metres
        for _ in range(4):                           # the length of the stride that makes it come out even
            self.table()
            self.weight *= metres / self.D[-1]
        self.table()
        self.D *= metres / self.D[-1]
        for pb in rig.arm.pose.bones:
            pb.rotation_quaternion = (1, 0, 0, 0)

    def legs(self, phase, w):
        """The clip's legs and hips, over the rest pose, w 0..1; sets the rig down on its lower foot."""
        rig = self.rig
        k = w * self.weight
        if k <= 1e-3:
            return
        sol = mixamo_clip.solve(rig, self.clip, phase)
        for b in rig.order:
            short = b.name[len(P):]
            if not (is_leg(short) or short == 'Hips'):
                continue
            q = ((sol[b.parent.name].inverted() @ sol[b.name]) if b.parent else sol[b.name]).to_quaternion()
            q = Quaternion().slerp(q, k * (.6 if short == 'Hips' else 1))
            rig.arm.pose.bones[b.name].rotation_quaternion = (rig.rest_inv[b.name] @ q.to_matrix() @ rig.rest[b.name]).to_quaternion()
        bpy.context.view_layer.update()

    def drop(self):
        """How far the lower foot is off its rest height, in the rig's units."""
        pbs = self.rig.arm.pose.bones
        return min(pbs[n].head.z - z for n, z in self.low0.items())

    def feet(self, phase):
        self.legs(phase, 1.0)
        pbs = self.rig.arm.pose.bones
        return [(min(pbs[P + s + n].head.z - self.low0[P + s + n] for n in ('Foot', 'ToeBase')), pbs[P + s + 'Foot'].head.y, pbs[P + s + 'ToeBase'].head.y) for s in ('Left', 'Right')]

    def table(self, m=40):
        """How far she has come at each moment of the clip, read off the foot that is on the floor: so it stays where it was put."""
        T = self.clip.duration
        cyc = [self.feet(T * i / m) for i in range(m)]
        i0 = min(range(m), key=lambda i: abs(cyc[i][0][1] - cyc[i][1][1]))          # one leg passing the other
        n = int(round(m * self.steps / 2))
        self.ph, D = [T * i0 / m], [0.0]
        for i in range(i0, i0 + n):
            a, b = cyc[i % m], cyc[(i + 1) % m]
            q = 0 if a[0][0] + b[0][0] < a[1][0] + b[1][0] else 1
            D.append(D[-1] + max(0.0, (b[q][1] - a[q][1] + b[q][2] - a[q][2]) / 2) * self.rig.base)
            self.ph.append(T * (i + 1) / m)
        self.D = np.array(D)

    def phase(self, d):
        return float(np.interp(d, self.D, self.ph))

    def shape(self, drop=0.0, sway=0.0):
        pbs = self.rig.arm.pose.bones
        d, h = {}, {}
        for s in ('Left', 'Right'):
            now = [pbs[P + s + n].head for n in ('UpLeg', 'Leg', 'Foot')]
            r = self.rest[s]
            zs = [now[2].z, now[1].z, now[0].z]
            d[s] = np.interp(self.z, zs, [now[2].y, now[1].y, now[0].y]) - np.interp(self.z, [r[2].z, r[1].z, r[0].z], [r[2].y, r[1].y, r[0].y])
            h[s] = max(0.0, now[2].y - r[2].y) * np.clip((self.TOP - self.z) / (self.TOP - .06), 0, 1) ** 1.25      # behind, the cloth hangs in one line from sash to heel
        L, R = d['Left'], d['Right']
        own = lambda a, b: self.s * a + (1 - self.s) * b
        front = .85 * own(np.minimum(L, 0), np.minimum(R, 0)) + .15 * np.minimum(np.minimum(L, R), 0)      # y runs backwards
        back = .85 * own(h['Left'], h['Right']) + .15 * np.maximum(h['Left'], h['Right'])
        out = self.co.copy()
        out[self.ix, 1] += self.fall * (self.f * front + (1 - self.f) * back)
        out[self.ix, 0] += self.fall * (self.TOP - self.z) * sway
        out[self.ix, 2] += drop * sm(.30 - self.z, 0, .28)                                                 # the hem stays off the ground when she sinks into a step
        self.key.data.foreach_set('co', out.astype(np.float32).ravel())
        self.rig.mesh.data.update_tag()
