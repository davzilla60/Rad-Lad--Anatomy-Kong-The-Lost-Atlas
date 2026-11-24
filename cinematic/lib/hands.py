"""Finger grips for the Tripo rigs (Mixamo hand bones).

Each finger joint bends about an axis worked out from the rest skeleton, so the
same grip numbers suit every character:
  curl   degrees per finger towards the palm (index, middle, ring, pinky)
  thumb  degrees the thumb folds across the palm
  spread degrees the fingers fan apart
A grip is a dict of those; grips mix numerically, then go onto the bones.
"""
import math
from mathutils import Quaternion, Vector

P = 'mixamorig:'
FINGERS = ('Index', 'Middle', 'Ring', 'Pinky')
JOINT = (0.85, 1.0, 0.7)          # how a curl spreads over the three joints
THUMB_JOINT = (0.45, 0.8, 0.8)
FAN = {'Index': 1.0, 'Middle': 0.0, 'Ring': -0.7, 'Pinky': -1.3}


def grip(curl=0.0, thumb=0.0, spread=0.0, cascade=0.12, **per):
    """curl for the middle finger; the others follow a natural cascade unless given."""
    c = {'Index': curl * (1 - cascade), 'Middle': curl, 'Ring': curl * (1 + cascade), 'Pinky': curl * (1 + 2 * cascade)}
    c.update({k.capitalize(): v for k, v in per.items()})
    return dict(c, Thumb=thumb, Spread=spread)


GRIPS = {
    'relaxed': grip(20, thumb=14, spread=3),
    'open': grip(6, thumb=6, spread=11, cascade=.3),
    'flat': grip(2, thumb=4, spread=4, cascade=0),
    'fist': grip(88, thumb=48, spread=0, cascade=.04),
    'point': grip(88, thumb=46, index=0, cascade=.04),
    'pinch': grip(34, thumb=34, index=26, spread=2, cascade=.3),
    'book': grip(4, thumb=-6, spread=9, cascade=.5),        # flat under the book: anything curled goes through it
}


def mix(a, b, k):
    return {n: a[n] + (b[n] - a[n]) * k for n in a}


class Hands:
    def __init__(self, rig):
        self.rig = rig
        bones = rig.arm.data.bones
        self.axes = {}
        self.sign = {}
        for side in ('Left', 'Right'):
            b = lambda n: bones[P + side + n]
            hand = b('Hand')
            d = (b('HandMiddle1').head_local - hand.head_local).normalized()
            a = (b('HandIndex1').head_local - b('HandPinky1').head_local).normalized()
            n = d.cross(a).normalized()
            # the thumb's root sits on the palm side of the knuckles
            s = 1.0 if (b('HandThumb1').head_local - hand.head_local).dot(n) > 0 else -1.0
            n *= s
            self.sign[side] = s
            across = (b('HandPinky1').head_local - b('HandThumb1').head_local).normalized()
            for f in FINGERS + ('Thumb',):
                for j in (1, 2, 3):
                    bone = b(f'Hand{f}{j}')
                    fd = (bone.tail_local - bone.head_local).normalized()
                    to = (n + across * .8).normalized() if f == 'Thumb' else n
                    curl = fd.cross(to).normalized()
                    inv = bone.matrix_local.to_3x3().inverted()
                    fan = n if fd.cross(n).dot(a) > 0 else -n      # +angle moves the finger towards the thumb side
                    self.axes[bone.name] = (inv @ curl, inv @ fan)

    def palm(self, side):
        """(palm centre, palm normal, finger direction, thumb-side direction) in world space, as posed."""
        mw = self.rig.arm.matrix_world
        pb = self.rig.arm.pose.bones
        h = lambda n: mw @ pb[P + side + n].head
        hand, mid = h('Hand'), h('HandMiddle1')
        d = (mid - hand).normalized()
        a = (h('HandIndex1') - h('HandPinky1')).normalized()
        n = (d.cross(a) * self.sign[side]).normalized()
        a = n.cross(d).normalized() * self.sign[side]
        return hand.lerp(mid, .6), n, d, a

    def apply(self, side, g, weight=1.0):
        if weight <= 0:
            return
        pbs = self.rig.arm.pose.bones
        for f in FINGERS + ('Thumb',):
            for j in (1, 2, 3):
                name = P + side + f'Hand{f}{j}'
                curl_ax, fan_ax = self.axes[name]
                k = (THUMB_JOINT if f == 'Thumb' else JOINT)[j - 1]
                q = Quaternion(curl_ax, math.radians(g[f] * k))
                if j == 1 and f != 'Thumb':
                    q = Quaternion(fan_ax, math.radians(g['Spread'] * FAN[f])) @ q
                pb = pbs[name]
                pb.rotation_quaternion = pb.rotation_quaternion.slerp(q, weight) if weight < 1 else q

    def tip(self, side, finger):
        mw = self.rig.arm.matrix_world
        return mw @ self.rig.arm.pose.bones[P + side + f'Hand{finger}3'].tail
