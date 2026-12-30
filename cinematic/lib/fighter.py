"""A body that fights: hips that drop and drive, feet that stay where they are planted (on the real ground), and hands that close round what they hold.

pose(state) with a dict: loc (x, y), yaw (deg), z (the floor under her), drop (m, hips down), hip (forward, to her right) m, lean / twist / side (deg: forward, to her left, to her right),
head (nod down, turn left, tilt), layers [(clip, time, weight(bone))], feet None (the clip's, set on the ground) or {'L': (x, y, yaw, lift, pitch)}, grips {side: grip}, hands {side: (weight, kind, ...)}
   ('point', wrist, pole, hand_dir)      free hand
   ('hold', grip point, pole, axis, r)   fist round a shaft of radius r that runs along axis (towards her thumb)
"""
import math

import bpy
from mathutils import Matrix, Quaternion, Vector

import hands as H
import mixamo_clip

P = 'mixamorig:'
V = lambda *a: Vector(a)
SIDE = {'L': 'Left', 'R': 'Right'}


def about(pb, R):
    """Turns a posed bone by the armature-space rotation R about its head."""
    h = pb.head.copy()
    pb.matrix = Matrix.Translation(h) @ R.to_4x4() @ Matrix.Translation(-h) @ pb.matrix
    bpy.context.view_layer.update()


def frame(x, y):
    x = x.normalized()
    y = (y - x * y.dot(x)).normalized()
    return Matrix((x, y, x.cross(y))).transposed()


class Fighter:
    def __init__(self, ch, surface):
        self.ch, self.rig, self.arm, self.surf = ch, ch['rig'], ch['rig'].arm, surface
        self.pb = self.arm.pose.bones
        b = self.arm.data.bones
        zs = [v.co.z for v in self.rig.mesh.data.vertices]
        self.sole = min(zs)                                     # the bottom of her boots, in the rig's units
        self.ank = {s: b[P + SIDE[s] + 'Foot'].head_local.z - self.sole for s in 'LR'}
        self.toe = {s: b[P + SIDE[s] + 'ToeBase'].head_local - b[P + SIDE[s] + 'Foot'].head_local for s in 'LR'}
        self.rest = {pb.name: pb.matrix_basis.copy() for pb in self.pb}
        self.frest = {s: b[P + SIDE[s] + 'Foot'].matrix_local.to_3x3() for s in 'LR'}
        print('FIGHTER sole', round(self.sole, 4), 'ankle', round(self.ank['L'] * self.rig.base, 3), flush=True)

    # ---------------------------------------------------------------- the frame gestures are given in
    def at(self, n, tail=False):
        p = self.pb[P + n]
        return self.arm.matrix_world @ (p.tail if tail else p.head)

    def body(self):
        a = math.radians(self.face)
        f = V(math.sin(a), -math.cos(a), 0)
        return dict(C=self.at('Spine2'), Cc=self.at('Spine2'), H=self.at('Hips'), sR=self.at('RightArm'), sL=self.at('LeftArm'), F=f, R=V(-math.cos(a), -math.sin(a), 0), U=V(0, 0, 1))

    # ---------------------------------------------------------------- legs
    def leg(self, s, ankle, foot_rot, knee):
        """Two-bone IK in armature space; foot_rot: the foot bone's rotation, or None to keep it."""
        up, lo, ft = (self.pb[P + SIDE[s] + n] for n in ('UpLeg', 'Leg', 'Foot'))
        keep = ft.matrix.to_3x3() if foot_rot is None else foot_rot
        hp, kn, an = up.head.copy(), lo.head.copy(), ft.head.copy()
        l1, l2 = (kn - hp).length, (an - kn).length
        d = ankle - hp
        r = min(d.length, (l1 + l2) * .997)
        dn = d.normalized()
        pv = (knee - dn * knee.dot(dn)).normalized()
        c = max(-1, min(1, (l1 * l1 + r * r - l2 * l2) / (2 * l1 * r)))
        k = hp + dn * l1 * c + pv * l1 * math.sqrt(max(0, 1 - c * c))
        about(up, (kn - hp).rotation_difference(k - hp).to_matrix())
        a2, k2 = ft.head.copy(), lo.head.copy()
        about(lo, (a2 - k2).rotation_difference(hp + dn * r - k2).to_matrix())
        ft.matrix = Matrix.Translation(ft.head.copy()) @ keep.to_4x4()
        bpy.context.view_layer.update()

    def plant(self, st):
        mi = self.arm.matrix_world.inverted()
        yaw = self.face
        fw = st.get('feet_w', 1.0) if st.get('feet') else 0.0
        for s in 'LR':
            clip = self.from_clip(s, st, mi) if fw < 1 else None
            if fw > 0:
                x, y, fy, lift, pitch = st['feet'][s]
                a = math.radians(fy)
                fd = V(math.sin(a), -math.cos(a), 0)
                q = min(1.0, lift / .05)                        # on its way: over the ground it left and the ground it is going to
                g = self.surf.under(x + fd.x * .05, y + fd.y * .05, fd) * (1 - q) + self.surf.level(x, y, .12, 5) * q
                rot = Matrix.Rotation(math.radians(fy - yaw), 3, 'Z') @ Matrix.Rotation(math.radians(pitch), 3, 'X')
                R = rot @ self.frest[s]
                h = self.ank[s] * self.rig.base
                # turning on the ball of the foot, not through the floor
                ball = self.toe[s].length * self.rig.base
                back = ball * (1 - math.cos(math.radians(pitch))) if pitch > 0 else 0
                up = ball * math.sin(math.radians(max(0, pitch)))
                an = V(x, y, g + lift + h + up) + fd * back
                kd = Matrix.Rotation(math.radians(fy - yaw) * .6, 3, 'Z') @ V((.16 if s == 'L' else -.16) + .25 * st.get('open', 0) * (1 if s == 'L' else -1), -1, .1)
                if clip:
                    an, kd = clip[0].lerp(an, fw), clip[1].lerp(kd, fw)
                    R = self.pb[P + SIDE[s] + 'Foot'].matrix.to_3x3().to_quaternion().slerp(R.to_quaternion(), fw).to_matrix()
            else:
                an, kd = clip
                R = None
            self.leg(s, mi @ an, R, kd)

    def from_clip(self, s, st, mi):
        ft, tb = self.at(SIDE[s] + 'Foot'), self.at(SIDE[s] + 'ToeBase')
        fd = V(tb.x - ft.x, tb.y - ft.y, 0).normalized()
        c = ft.lerp(tb, .55)
        low = min(ft.z - self.ank[s] * self.rig.base, tb.z - (self.ank[s] + self.toe[s].z) * self.rig.base) - st['z']
        k = max(0, min(1, low / .07))
        g = self.surf.under(c.x, c.y, fd) * (1 - k) + (self.surf.level(c.x, c.y, .2, 5) + .02) * k
        an = ft + V(0, 0, g - st['z'] - min(0, low)) if not st.get('air') else ft
        kn = self.at(SIDE[s] + 'Leg')
        hp = self.at(SIDE[s] + 'UpLeg')
        mid = hp.lerp(ft, .5)
        kd = mi.to_3x3() @ (kn - mid)
        return an, kd.normalized() + V(0, -.35, 0)

    # ---------------------------------------------------------------- arms
    def reach(self, s, wrist, pole, w=1.0):
        up, lo, hd = (self.pb[P + SIDE[s] + n] for n in ('Arm', 'ForeArm', 'Hand'))
        mi = self.arm.matrix_world.inverted()
        T, pl = mi @ wrist, mi @ pole
        sh, el, wr = up.head.copy(), lo.head.copy(), hd.head.copy()
        l1, l2 = (el - sh).length, (wr - el).length
        d = T - sh
        r = max(min(d.length, (l1 + l2) * .985), abs(l1 - l2) * 1.3 + .2 * l1)
        dn = d.normalized()
        pv = (pl - sh) - dn * (pl - sh).dot(dn)
        pv.normalize()
        c = max(-1, min(1, (l1 * l1 + r * r - l2 * l2) / (2 * l1 * r)))
        e = sh + dn * l1 * c + pv * l1 * math.sqrt(max(0, 1 - c * c))
        part = lambda a, b: Quaternion().slerp(a.rotation_difference(b), w).to_matrix()
        about(up, part(el - sh, e - sh))
        e2, w2 = lo.head.copy(), hd.head.copy()
        about(lo, part(w2 - e2, sh + dn * r - e2))

    def turn_hand(self, s, d, a, w=1.0):
        """The hand's fingers along d, its thumb side along a (world)."""
        _, _, d0, a0 = self.ch['hands'].palm(SIDE[s])
        mi = self.arm.matrix_world.inverted().to_3x3()
        R = frame(mi @ a, mi @ d) @ frame(mi @ a0, mi @ d0).transposed()
        q = Quaternion().slerp(R.to_quaternion(), w)
        about(self.pb[P + SIDE[s] + 'Hand'], q.to_matrix())

    def hold(self, s, grip, pole, axis, r, w=1.0):
        axis = axis.normalized()
        hl = (self.at(SIDE[s] + 'HandMiddle1') - self.at(SIDE[s] + 'Hand')).length
        sh = self.at(SIDE[s] + 'Arm')
        l1, l2 = (self.at(SIDE[s] + 'ForeArm') - sh).length, (self.at(SIDE[s] + 'Hand') - self.at(SIDE[s] + 'ForeArm')).length
        ahead = self.body()['F']
        wrist = grip

        def fore_to(w_):
            """Which way the forearm will point with the wrist there: worked out, not read off the rig, so that it can never flip between two answers."""
            v = w_ - sh
            q = max(min(v.length, (l1 + l2) * .985), abs(l1 - l2) * 1.3 + .2 * l1)
            dn = v.normalized()
            pv = pole - sh
            pv = (pv - dn * pv.dot(dn)).normalized()
            c = max(-1, min(1, (l1 * l1 + q * q - l2 * l2) / (2 * l1 * q)))
            return (sh + dn * q - (sh + dn * l1 * c + pv * l1 * math.sqrt(max(0, 1 - c * c)))).normalized()
        fore = fore_to(grip)
        for _ in range(3):
            d = fore + ahead * self.ahead
            d = (d - axis * d.dot(axis)).normalized()
            sg = self.ch['hands'].sign[SIDE[s]]
            n = (d.cross(axis) * sg).normalized()
            wrist = grip - d * hl * .80 - n * (r + .020)
            fore = (fore + fore_to(wrist)).normalized()
        self.reach(s, wrist, pole, w)
        self.turn_hand(s, d, axis, w)
        k = max(0, min(1, (r - .008) / .03))
        self.ch['hands'].apply(SIDE[s], H.grip(84 - 26 * k, thumb=44 - 14 * k, cascade=.05), w)
        bpy.context.view_layer.update()

    ahead = .4                                                  # how much a closed hand would rather point forwards

    def held(self, s, r):
        """Where a shaft of radius r runs through the closed hand: (point, axis)."""
        _, n, d, a = self.ch['hands'].palm(SIDE[s])
        hd, mid = self.at(SIDE[s] + 'Hand'), self.at(SIDE[s] + 'HandMiddle1')
        return hd + (mid - hd) * .80 + n * (r + .020), a

    # ---------------------------------------------------------------- all of it
    def pose(self, st, place, clips):
        """place(loc, yaw) and clips() put her there and play st's clips over the resting pose."""
        for pb in self.pb:
            pb.matrix_basis = self.rest[pb.name]
        self.face = st['yaw']
        place(V(st['loc'][0], st['loc'][1], 0), st['yaw'])
        clips()
        a = self.arm
        f, r = st.get('hip', (0, 0))
        b = self.body()
        a.location += b['F'] * f + b['R'] * r + V(0, 0, st['z'] - st.get('drop', 0))
        bpy.context.view_layer.update()
        tw, ln, sd = st.get('twist', 0), st.get('lean', 0), st.get('side', 0)
        if tw or ln or sd:
            about(self.pb[P + 'Hips'], Matrix.Rotation(math.radians(tw * .35), 3, 'Z') @ Matrix.Rotation(math.radians(ln * .30), 3, 'X'))
            for n in ('Spine', 'Spine1', 'Spine2'):
                about(self.pb[P + n], Matrix.Rotation(math.radians(tw * .65 / 3), 3, 'Z') @ Matrix.Rotation(math.radians(ln * .70 / 3), 3, 'X') @ Matrix.Rotation(math.radians(sd / 3), 3, 'Y'))
        if st.get('look') is not None:                          # she keeps her eyes on it, whatever the body does
            nk, hd = self.pb[P + 'Neck'], self.pb[P + 'Head']
            to = a.matrix_world.inverted().to_3x3() @ (Vector(st['look']) - (self.at('Head') + V(0, 0, .08)))
            to = Quaternion().slerp(V(0, -1, 0).rotation_difference(to.normalized()), 1).to_matrix() @ V(0, -1, 0)
            cur = (hd.matrix.to_3x3() @ self.arm.data.bones[P + 'Head'].matrix_local.to_3x3().inverted()) @ V(0, -1, 0)
            q = cur.rotation_difference(to)
            ax, an = q.to_axis_angle()
            an = min(an, math.radians(68)) * st.get('look_w', 1.0)
            for p, k in ((nk, .4), (hd, .6)):
                about(p, Matrix.Rotation(an * k, 3, ax))
        h = st.get('head')
        if h:
            about(self.pb[P + 'Head'], Matrix.Rotation(math.radians(h[1]), 3, 'Z') @ Matrix.Rotation(math.radians(h[0]), 3, 'X') @ Matrix.Rotation(math.radians(h[2]), 3, 'Y'))
        self.plant(st)
        hs = self.ch['hands']
        for s, g in st.get('grips', {}).items():
            hs.apply(SIDE[s], H.GRIPS[g] if isinstance(g, str) else g)
        bpy.context.view_layer.update()

    def arms(self, todo):
        for s, (w, kind, *a) in todo.items():
            if w < 1e-3:
                continue
            if kind == 'hold':
                self.hold(s, *a, w=w)
            else:
                self.reach(s, a[0], a[1], w)
                if len(a) > 2 and a[2] is not None:
                    hd = self.pb[P + SIDE[s] + 'Hand']
                    mi = self.arm.matrix_world.inverted().to_3x3()
                    if len(a) > 3:
                        self.turn_hand(s, a[2], a[3], w)
                    else:
                        about(hd, Quaternion().slerp(hd.matrix.to_3x3().col[1].rotation_difference(mi @ a[2]), w).to_matrix())


class Feet:
    """Footwork for a body whose place and heading are known: each foot stays down until the body has left it behind, then steps to where it will be needed."""

    def __init__(self, where, t0, t1, stance=(.13, .12), dur=.24, reach=.17, turn=38, lift=.07, hz=120):
        """where(t) -> (x, y, yaw); stance: half the width between the feet, and how far the left foot leads"""
        self.t0, self.hz = t0, hz
        home = lambda t, s: self._home(where(t), s, stance)
        ft = {s: [(t0, t0, home(t0, s), home(t0, s))] for s in 'LR'}
        n = int((t1 - t0) * hz) + 1
        last = 'R'
        for i in range(n):
            t = t0 + i / hz
            busy = [s for s in 'LR' if ft[s][-1][1] > t]
            if busy:
                continue
            err = {}
            for s in 'LR':
                a, b = ft[s][-1][3], home(t + dur * .5, s)
                err[s] = math.hypot(a[0] - b[0], a[1] - b[1]) / reach + abs((a[2] - b[2] + 180) % 360 - 180) / turn
            s = max(err, key=lambda q: err[q] + (.15 if q != last else 0))
            v = math.hypot(*(p - q for p, q in zip(where(t + .1)[:2], where(t)[:2]))) / .1
            if err[s] > 1 or (v < .05 and err[s] > .35):
                d = dur if v < 1.5 else dur * .8
                ft[s].append((t, t + d, ft[s][-1][3], home(t + d * (1.0 if v < .2 else 1.35), s)))
                last = s
        self.ft, self.lift = ft, lift

    @staticmethod
    def _home(w, s, stance):
        x, y, yaw = w
        a = math.radians(yaw)
        f, r = (math.sin(a), -math.cos(a)), (-math.cos(a), -math.sin(a))
        q, l = (-stance[0], stance[1]) if s == 'L' else (stance[0], -stance[1])
        return x + r[0] * q + f[0] * l, y + r[1] * q + f[1] * l, yaw + (18 if s == 'L' else -22)

    def at(self, t):
        out = {}
        for s in 'LR':
            a, b, p, q = next((e for e in reversed(self.ft[s]) if e[0] <= t), self.ft[s][0])
            k = 1.0 if b <= a else max(0, min(1, (t - a) / (b - a)))
            e = k * k * (3 - 2 * k)
            dy = (q[2] - p[2] + 180) % 360 - 180
            far = min(1, math.hypot(q[0] - p[0], q[1] - p[1]) / .2)
            out[s] = (p[0] + (q[0] - p[0]) * e, p[1] + (q[1] - p[1]) * e, p[2] + dy * e, self.lift * (.35 + .65 * far) * math.sin(math.pi * k) if 0 < k < 1 else 0.0, 24 * far * math.sin(math.pi * min(1, k * 1.6)) * (1 - k) if 0 < k < 1 else 0.0)
        return out
