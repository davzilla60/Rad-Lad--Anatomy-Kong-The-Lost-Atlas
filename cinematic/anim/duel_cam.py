"""Cameras and lamps for duel3d.py: one list of shots, (ends at, function)."""
import math

import vault3d as K
from mathutils import Vector

C, F, V, seg, lerp, ez, TZ = K.C, K.F, K.C.V, K.C.seg, K.C.lerp, K.ez, K.TZ
T = lambda x, y, z: V(x, y, TZ + z)


def coarse(S, t):
    pass


def _d():
    import sys
    return sys.modules['__main__'] if hasattr(sys.modules['__main__'], 'KP') else __import__('duel3d')


SHOTS = []


def shots(D):
    B, S_, E_, RING, RX, RY = D.B, D.S_, D.E_, D.RING, D.RX, D.RY
    R = lambda z: V(RING.x, RING.y, TZ + z)
    L = []
    a = lambda end, fn: L.append((end, fn))
    # fn(k 0..1 through the shot, k0 her feet, kh her head, a0 the Keeper's feet, ah her mask) -> (camera, target, lens, f-stop, focus or None)
    a(5.9, lambda k, k0, kh, a0, ah: (ah + V(lerp(1.02, .78, k), lerp(-.42, -.30, k), .02), ah + V(.02, 0, -.03), lerp(50, 56, k), 2.8, None))
    a(S_[1] - .2, lambda k, k0, kh, a0, ah: (T(lerp(-.70, -.95, k), -4.5, 1.25), T(-.92, -1.7, 1.33), 39, 5.6, None))
    a(S_[2] - .25, lambda k, k0, kh, a0, ah: (k0 + V(lerp(-.95, -.84, k), lerp(-.44, -.38, k), 1.56), kh + V(0, 0, -.03), lerp(48, 53, k), 2.6, None))
    a(B['leave'] + .15, lambda k, k0, kh, a0, ah: (V(-.22, -1.74, TZ) + V(-.38, lerp(-.74, -.68, k), 1.60), ah + V(.02, 0, -.10), lerp(46, 52, k), 2.8, None))
    a(B['leave'] + 3.3, lambda k, k0, kh, a0, ah: (V(lerp(1.25, 1.05, k), lerp(-7.6, -7.9, k), lerp(1.0, 1.1, k)), T(lerp(-.35, -.05, k), -2.6, lerp(1.0, .75, k)), 29, 8, k0 + V(0, 0, 1.3)))
    a(B['halt'] + .3, lambda k, k0, kh, a0, ah: (V(RX - .75, lerp(-11.9, -10.7, k), lerp(.75, 1.15, k)), V(RX * .8, lerp(-6, -8, k), lerp(1.35, 1.35, k)), lerp(30, 34, k), 6.3, k0 + V(0, 0, 1.2)))
    a(B['turn'] - .1, lambda k, k0, kh, a0, ah: (k0 + V(lerp(-.24, -.17, k), lerp(-1.62, -1.32, k), 1.52), kh + V(-.13, 0, lerp(.02, .15, k)), lerp(40, 41, k), 4.5, kh))
    a(B['palm'] - .15, lambda k, k0, kh, a0, ah: (V(RX - .65, RY + lerp(1.75, 1.45, k), 1.42), V(RX, RY, 1.45), 42, 3.5, kh))
    a(B['eyes'] - .1, lambda k, k0, kh, a0, ah: (V(RX - .95, RY + lerp(1.62, 1.45, k), 1.60), V(RX - .25, RY + .20, 1.38), lerp(37, 40, k), 4.5, V(RX - .2, RY + .35, 1.2)))
    a(B['pack'] - .25, lambda k, k0, kh, a0, ah: (V(RX - lerp(.75, .62, k), RY + lerp(1.75, 1.45, k), 1.55), V(D.px(-13) - .10, -13.0, .75), lerp(26, 29, k), 5.6, V(RX, -12.8, .7)))       # leaves stir on both sides of the road, and there are eyes in them
    a(B['pack'] + 1.45, lambda k, k0, kh, a0, ah: (V(D.px(-12.4) - lerp(.45, .05, k), lerp(-11.35, -11.05, k), lerp(.66, .78, k)), V(D.px(-12.7) - lerp(3.1, 2.25, k), -12.62, lerp(.78, .80, k)), lerp(33, 28, k), 4.0, V(D.px(-12.7) - lerp(3.1, 1.9, k), -12.6, .8)))   # and out it comes
    a(B['pack'] + 3.35, lambda k, k0, kh, a0, ah: (V(D.px(-9.6) - lerp(.35, .15, k), lerp(-9.35, -8.75, k), lerp(.95, 1.05, k)), V(D.px(-12.5) + lerp(.25, .0, k), -12.5, .62), lerp(24, 25, k), 8, V(D.px(-12), -12.0, .7)))      # from both sides
    a(S_[4] - .75, lambda k, k0, kh, a0, ah: (V(RX - 1.75, lerp(-6.35, -6.6, k), lerp(.50, .62, k)), V(RX + .05, -9.6, lerp(.70, .92, k)), 26, 7.1, V(RX, lerp(-10.5, -8.8, k), .7)))
    a(S_[5] - .3, lambda k, k0, kh, a0, ah: (V(RX - lerp(.35, .18, k), lerp(-4.75, -5.05, k), lerp(1.62, 1.40, k)), V(RX, -8.3, lerp(.82, .92, k)), lerp(29, 32, k), 7.1, kh))
    a(S_[6] - .30, lambda k, k0, kh, a0, ah: (V(RX - .42, lerp(-6.55, -6.35, k), 1.12), ah + V(0, 0, -.28), lerp(44, 50, k), 4.0, ah))
    a(B['charge'] + .30, lambda k, k0, kh, a0, ah: (k0 + V(-.62, 1.55, 1.38), kh + V(-.04, 0, -.16), 38, 4.0, kh))
    a(B['leap'] - .15, lambda k, k0, kh, a0, ah: (V(RX - 1.55, lerp(-9.3, -7.9, k), lerp(.55, .85, k)), V(.0, lerp(-6.0, -4.2, k), lerp(.7, 1.5, k)), 25, 8, V(0, -6, 1)))
    a(B['freeze'] + 1.2, lambda k, k0, kh, a0, ah: (T(lerp(3.0, 2.75, k), lerp(-4.35, -4.05, k), lerp(.55, .75, k)), T(0, lerp(-3.75, -3.55, k), lerp(.95, 1.10, k)), 30, 8, T(0, -3.6, 1.0)))
    a(B['thaw'] - .18, lambda k, k0, kh, a0, ah: (T(lerp(-2.7, -2.1, k), lerp(-5.5, -5.9, k), lerp(1.05, 1.2, k)), T(lerp(-.2, -.45, k), -3.4, 1.12), lerp(27, 28, k), 8, ah))
    a(B['land'] + 1.05, lambda k, k0, kh, a0, ah: (T(2.95, lerp(-3.7, -3.9, k), .95), T(lerp(-.1, -.5, k), -1.9, .85), 25, 9, T(-.3, -2.2, .8)))
    a(B['crash'] - .40, lambda k, k0, kh, a0, ah: (T(-1.05, lerp(-5.75, -5.35, k), lerp(.80, .95, k)), T(-1.05, -2.2, lerp(.90, .85, k)), lerp(21, 24, k), 9, T(-1.05, -2.3, .9)))
    a(B['crash'] + .98, lambda k, k0, kh, a0, ah: (T(lerp(-1.15, -.72, k), lerp(-4.75, -4.45, k), lerp(.55, .70, k)), T(-.90, -2.5, lerp(.86, .98, k)), lerp(25, 27, k), 9, T(-.9, -2.55, .95)))      # skull to skull
    a(B['boomend'] + .06, lambda k, k0, kh, a0, ah: (T(lerp(.62, .42, k), lerp(-4.15, -4.0, k), lerp(.22, .30, k)), T(-.85, -2.2, lerp(1.12, 1.05, k)), lerp(21, 22, k), 9, T(-.7, -2.6, 1.0)))              # the pieces hang over her
    a(B['back'] - .42, lambda k, k0, kh, a0, ah: (T(lerp(-.76, -.85, k), lerp(-4.10, -3.92, k), .20), T(-1.0, -3.0, lerp(.30, .15, ez(k, 0, .6))), lerp(30, 36, k), 5.6, T(-1.0, -3.12, .12)))                  # and one skull comes to rest
    a(B['back'] + .15, lambda k, k0, kh, a0, ah: (k0 + V(-.50, 1.20, 1.50), kh + V(-.03, 0, -.05), lerp(46, 49, k), 3.2, kh))
    a(B['touch'] + .1, lambda k, k0, kh, a0, ah: (T(lerp(.45, .1, k), lerp(-5.5, -5.3, k), lerp(.80, .92, k)), T(lerp(-1.75, -1.62, k), -2.0, lerp(1.0, 1.05, k)), 29, 7.1, T(-1.8, -2.05, .8)))
    a(B['heap'] - .1, lambda k, k0, kh, a0, ah: (T(lerp(-1.45, -1.85, k), lerp(-5.35, -4.9, k), lerp(1.12, .95, k)), T(lerp(-1.75, -2.0, k), -2.05, lerp(1.22, 1.10, ez(k, .3, 1))), lerp(34, 36, k), 5.6, T(-1.9, -2.1, .8)))
    a(E_[7] + .12, lambda k, k0, kh, a0, ah: (T(-.55, -4.15, 1.32), ah + V(0, 0, -.24), lerp(44, 48, k), 4.0, ah))
    a(B['rib1'] - .78, lambda k, k0, kh, a0, ah: (k0 + V(lerp(-.48, -.40, k), lerp(1.35, 1.22, k), 1.47), kh + V(-.03, 0, -.08), 44, 3.2, kh))
    a(B['rib1'] + .22, lambda k, k0, kh, a0, ah: (V(RX + 1.45, RY + 1.75, 1.05), V(RX + .10, RY, 1.38), lerp(31, 33, k), 6.3, kh))
    a(B['slow'] - .06, lambda k, k0, kh, a0, ah: (V(RX + lerp(.85, .78, k), RY - 1.75, 1.72), T(.45, -3.2, lerp(.35, .55, k)), lerp(29, 32, k), 8, kh))
    a(B['slowend'] - .05, lambda k, k0, kh, a0, ah: (T(RING.x + lerp(-1.30, .55, k), lerp(-3.75, -4.0, k), lerp(1.32, 1.42, k)), R(lerp(1.32, 1.36, k)), lerp(38, 42, k), 6.3, ah))
    a(B['rib3'] + .18, lambda k, k0, kh, a0, ah: (V(RX + .85, RY + 2.05, 1.0), V(RX + .08, RY, 1.38), 32, 6.3, kh))
    a(B['ribend'] + .15, lambda k, k0, kh, a0, ah: (T(lerp(-1.35, -1.15, k), lerp(-4.75, -4.55, k), lerp(.72, .85, k)), R(.80), 29, 8, ah))
    a(B['run1'] + .12, lambda k, k0, kh, a0, ah: (V(RX - .55, RY + lerp(2.15, 1.85, k), 1.15), V(RX, RY, 1.22), 36, 5.6, kh))
    a(B['jump'] - .12, lambda k, k0, kh, a0, ah: (T(lerp(.95, .80, k), lerp(-2.05, -2.20, k), 1.80), V(.0, lerp(-7.6, -5.2, k), lerp(1.2, 1.9, k)), lerp(42, 27, k), 8, k0 + V(0, 0, 1.2)))
    a(B['rewound'] + .05, lambda k, k0, kh, a0, ah: (T(lerp(3.05, 2.85, k), lerp(-4.5, -6.3, ez(k, .3, 1)), lerp(.75, .55, k)), T(0, 0, 0) * 0 + V(k0.x * .8, lerp(-3.75, min(-3.75, k0.y + 1.2), ez(k, .10, .35)), kh.z - lerp(.30, .45, k)), lerp(30, 24, k), 8, k0 + V(0, 0, 1.1)))
    a(B['run2'] + .12, lambda k, k0, kh, a0, ah: (V(RX - .42, RY + lerp(1.55, 1.30, k), 1.46), V(RX - .02, RY, 1.42), lerp(40, 44, k), 3.5, kh))
    a(B['melee'] + .12, lambda k, k0, kh, a0, ah: (V(-1.62, lerp(-6.1, -5.4, k), lerp(1.15, 1.95, k)), kh + V(0, .15, -.45), lerp(27, 27, k), 8, k0 + V(0, 0, 1.1)))
    mid = lambda k0, a0, q=.5: (k0.x * (1 - q) + a0.x * q)
    a(B['blows'] + 2.62, lambda k, k0, kh, a0, ah: (T(lerp(.95, .0, k), lerp(-5.95, -5.7, k), lerp(1.0, 1.1, k)), T(lerp(.35, -.45, k), -2.5, 1.05), 30, 8, V(k0.x, k0.y, k0.z + 1.2)))
    a(B['catch'] - .55, lambda k, k0, kh, a0, ah: (T(lerp(-.55, -.75, k), lerp(-5.6, -5.3, k), lerp(.80, 1.0, k)), T(lerp(-.92, -1.12, k), -2.5, 1.08), lerp(32, 34, k), 7.1, kh))
    a(B['dust'] + .70, lambda k, k0, kh, a0, ah: (T(lerp(-.95, -1.02, k), lerp(-4.75, -4.5, k), 1.42), T(-1.20, -2.4, 1.40), lerp(41, 45, k), 5.0, T(-1.35, -2.4, 1.5)))
    a(B['hit'] - .08, lambda k, k0, kh, a0, ah: (T(lerp(.75, .85, k), -3.45, 1.50), T(-1.2, -2.42, 1.25), 32, 6.3, ah))
    a(B['spine'] - .15, lambda k, k0, kh, a0, ah: (T(lerp(-.95, .10, k), lerp(-4.35, -4.7, k), lerp(.75, .55, k)), V(lerp(-.2, k0.x, ez(k, .05, .34)), -2.75, kh.z - lerp(.25, .30, k)), 30, 7.1, kh))
    a(B['locked'] - .25, lambda k, k0, kh, a0, ah: (T(lerp(.55, .85, k), lerp(-4.55, -4.35, k), lerp(.22, .45, k)), V(k0.x - .05, k0.y, TZ + lerp(.95, 1.45, k)), lerp(27, 25, k), 8, kh))
    a(B['lash1'] - .55, lambda k, k0, kh, a0, ah: (k0 + V(lerp(-1.30, -1.12, k), lerp(-.95, -.85, k), 1.38), kh + V(-.02, 0, -.02), 40, 3.5, kh))
    a(B['lash2'] - .60, lambda k, k0, kh, a0, ah: (T(lerp(.35, .15, k), lerp(-6.3, -6.0, k), lerp(1.45, 1.35, k)), T(.25, -2.3, 1.10), 25, 9, T(0, -2.4, 1.1)))
    a(B['lash3'] - .62, lambda k, k0, kh, a0, ah: (T(-2.85, lerp(-3.55, -3.7, k), lerp(1.75, 1.65, k)), T(.55, -2.45, 1.18), 26, 9, T(.5, -2.4, 1.2)))
    a(B['lash3'] - .02, lambda k, k0, kh, a0, ah: (k0 + V(-1.45, -1.25, 1.05), kh + V(.02, 0, -.02), 33, 5.0, kh))
    a(B['stop'] + 1.35, lambda k, k0, kh, a0, ah: (T(lerp(-.35, -.55, k), lerp(-4.15, -3.95, k), 1.45), T(lerp(-1.05, -1.20, k), -2.42, 1.42), lerp(36, 39, k), 6.3, ah))
    a(S_[10] + .70, lambda k, k0, kh, a0, ah: (V(a0.x + lerp(.75, .95, k), -4.55, TZ + 1.42), V(a0.x + .30, a0.y - .1, TZ + 1.38), 36, 6.3, ah))
    a(S_[10] + 3.55, lambda k, k0, kh, a0, ah: (V(a0.x + lerp(1.75, 1.50, k), lerp(-2.12, -2.05, k), TZ + 1.50), ah + V(0, -.12, -.16), lerp(33, 36, k), 5.0, ah))       # she comes along the frozen whip, on this side of it
    a(B['reach'] + .15, lambda k, k0, kh, a0, ah: (V(2.15, -2.60, TZ) + V(.53, lerp(-.60, -.55, k), 1.74), ah + V(.04, 0, -.10), lerp(40, 46, k), 3.5, ah))
    a(B['see'] - .35, lambda k, k0, kh, a0, ah: (T(1.45, -4.15, 2.15), T(1.22, -2.15, 1.55), lerp(38, 41, k), 5.6, ah))
    a(B['see'] + 1.05, lambda k, k0, kh, a0, ah: (R(0) + V(lerp(-.55, -.45, k), lerp(-1.75, -1.60, k), 1.45), R(.10) + V(0, -.05, 0), 31, 7.1, R(.1)))
    a(B['start'] + .16, lambda k, k0, kh, a0, ah: (ah + V(lerp(.36, .33, k), lerp(-.54, -.49, k), lerp(-.10, .0, k)), ah + V(0, 0, -.05), 33, 3.2, ah))
    a(E_[11] - .08, lambda k, k0, kh, a0, ah: (k0 + V(lerp(-1.16, -1.04, k), lerp(-.36, -.28, k), 1.38), kh + V(0, 0, -.04), 46, 3.0, kh))
    a(B['shut'] + .75, lambda k, k0, kh, a0, ah: (T(lerp(-.25, -.05, k), lerp(-5.1, -5.35, k), lerp(.45, .75, k)), T(1.15, -2.0, lerp(1.0, 1.12, k)), 26, 9, R(1.0)))
    a(B['crack'] + 1.0, lambda k, k0, kh, a0, ah: (ah + V(lerp(.35, .28, k), lerp(-1.25, -1.10, k), .02), ah + V(0, 0, -.01), lerp(56, 62, k), 4.0, ah))
    a(S_[12] - .25, lambda k, k0, kh, a0, ah: (T(lerp(.75, .85, k), lerp(-5.2, -5.0, k), 1.55), T(1.32, -2.1, 1.20), 32, 8, R(1.3)))
    a(B['birds'] - .5, lambda k, k0, kh, a0, ah: (k0 + V(lerp(-.80, -.72, k), lerp(-.36, -.32, k), 1.46), kh + V(.0, 0, -.04), lerp(37, 40, k), 2.8, kh))
    a(S_[13] - .2, lambda k, k0, kh, a0, ah: (ah + V(lerp(.98, .85, k), lerp(-1.05, -.92, k), .0), ah + V(0, 0, -.06), lerp(46, 50, k), 3.5, ah))
    a(B['lean'] - .15, lambda k, k0, kh, a0, ah: (ah + V(lerp(.72, .62, k), lerp(-.72, -.62, k), .0), ah + V(0, 0, -.02), lerp(54, 60, k), 3.2, ah))
    a(B['drown'] + .55, lambda k, k0, kh, a0, ah: (k0 + V(lerp(-.70, -.64, k), lerp(-.33, -.30, k), 1.46), kh + V(0, 0, -.03), 44, 2.8, kh))
    a(1e9, lambda k, k0, kh, a0, ah: (T(lerp(1.9, 2.3, k), lerp(-5.7, -7.2, k), lerp(1.35, 2.2, k)), T(lerp(.6, -.9, k), -1.7, lerp(1.2, 1.35, k)), 28, 9, R(1.2)))
    return L


def camera(S, t, w):
    D = _d()
    if not SHOTS:
        SHOTS.extend(shots(D))
    k0 = Vector(S.kat['arm'].location)
    r = D.root(w)
    k0 = V(r[0], r[1], S.surf.level(r[0], r[1]) + r[6])
    kh = S.kat['rig'].world('head') + V(0, 0, .05)
    a0 = S.keeper['arm'].location.copy()
    ah = S.keeper['rig'].world('head') + V(0, 0, .10)
    i = next(i for i, s in enumerate(SHOTS) if t < s[0])
    t0 = SHOTS[i - 1][0] if i else 0.0
    t1 = min(SHOTS[i][0], D.LENGTH)
    S.shot = i
    loc, to, lens, f, focus = SHOTS[i][1](seg(t, t0, t1), k0, kh, a0, ah)
    # the ground shakes when something lands on it
    q = 0.0
    B = D.B
    for b, g, d in ((B['land'], .020, 5), (B['crash'], .085, 3.2), (B['boomend'] + .05, .040, 5), (B['hit'], .034, 5), (B['lash1'], .022, 7), (B['lash2'], .018, 7), (B['shut'], .030, 5), *((B['blows'] + x, .011, 9) for x, _ in D.BLOW), *((a_ + D.FLY, .008, 9) for a_ in (B['rib3'],))):
        if t > b:
            q += g * math.exp(-(t - b) * d)
    loc = loc + V(math.sin(t * 71), math.sin(t * 83 + 1), math.sin(t * 97 + 2)) * q * .6
    C.set_cam(S, loc, to, lens)
    S.cam.data.dof.aperture_fstop = f
    S.cam.data.dof.focus_distance = max(.25, (Vector(focus if focus is not None else to) - Vector(loc)).length)


def light(S, t, w, cam, bt):
    B = _d().B
    for ch, rig, key in ((S.kat, S.rig_k, 8.0), (S.keeper, S.rig_a, 11.0)):
        hd = ch['rig'].world('head')
        F.aim_rig(rig, hd, cam.copy(), key * (1 - .25 * bt))
        far = (hd - cam).length > 9
        for o in rig.values():
            o.hide_render = far
        rig['Fill'].data.energy *= 1.5
    to = S.cam.matrix_world.to_3x3() @ V(0, 0, -1)
    to.z = 0
    to.normalize()
    dist = S.cam.data.dof.focus_distance
    m = cam + to * dist
    sd = V(-to.y, to.x, 0)
    S.rim.location = m + to * 3.0 + sd * 2.0 + V(0, 0, 2.6)
    S.rim.rotation_euler = (V(m.x, m.y, m.z - .3) - S.rim.location).to_track_quat('-Z', 'Y').to_euler()
    S.rim.data.energy = 300 * (1 - .45 * bt)
    S.fill2.location = cam - sd * 1.3 + V(0, 0, 1.0)
    S.fill2.rotation_euler = (m - S.fill2.location).to_track_quat('-Z', 'Y').to_euler()
    S.fill2.data.energy = min(120, 5.5 * (m - S.fill2.location).length ** 2) * (1 - .2 * bt)
