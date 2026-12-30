"""Bones for Katrina's magic: smooth solid shapes (blended balls, rods and hollows) turned into meshes with numpy alone, so it runs in and out of Blender.

  python lib/bonekit.py out.png        a sheet of every piece and the wolf, put together

shape(prims, h) -> (verts, quads). A prim is a tuple:
  ('r', a, b, ra, rb, k)   a rod from a to b, thickness ra to rb       ('e', centre, radii, k)   an egg       k: how softly it melts into the rest
  ('-e', ...), ('-r', ...) the same, scooped out
WOLF: every piece of a bone wolf in its standing pose (x forward, y its left, z up, metres), with the joint it turns about and what it hangs from.
"""
import sys

import numpy as np

A = lambda *v: np.array(v, float)


def _rod(P, a, b, ra, rb):
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    u = np.clip(((P - a) @ d) / max(d @ d, 1e-12), 0, 1)
    return np.linalg.norm(P - a - u[..., None] * d, axis=-1) - (ra + (rb - ra) * u)


def _egg(P, c, r):
    q = (P - np.asarray(c, float)) / np.asarray(r, float)
    n = np.linalg.norm(q, axis=-1)
    g = np.linalg.norm(q / np.asarray(r, float), axis=-1)
    return n * (n - 1) / np.maximum(g, 1e-9)


def _smin(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def field(P, prims):
    d = np.full(P.shape[:-1], 1e3)
    for p in prims:
        k = p[-1]
        e = _rod(P, *p[1:5]) if p[0].endswith('r') else _egg(P, p[1], p[2])
        d = -_smin(-d, e, k) if p[0][0] == '-' else _smin(d, e, k)
    return d


def shape(prims, h=.005):
    """Surface nets: one vertex in each cell the surface runs through."""
    lo, hi = [], []
    for p in prims:
        if p[0] == 'r':
            m = max(p[3], p[4])
            lo.append(np.minimum(p[1], p[2]) - m), hi.append(np.maximum(p[1], p[2]) + m)
        elif p[0] == 'e':
            lo.append(np.subtract(p[1], p[2])), hi.append(np.add(p[1], p[2]))
    lo, hi = np.min(lo, 0) - 4 * h, np.max(hi, 0) + 4 * h
    n = np.ceil((hi - lo) / h).astype(int) + 1
    ax = [lo[i] + h * np.arange(n[i]) for i in range(3)]
    G = np.stack(np.meshgrid(*ax, indexing='ij'), -1)
    D = np.concatenate([field(G[i:i + 24], prims) for i in range(0, n[0], 24)], 0)
    S = D < 0
    corners = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    cut = lambda a, c: a[c[0]:a.shape[0] - 1 + c[0], c[1]:a.shape[1] - 1 + c[1], c[2]:a.shape[2] - 1 + c[2]]
    cnt = sum(cut(S, c).astype(int) for c in corners)
    act = (cnt > 0) & (cnt < 8)
    idx = np.full(act.shape, -1)
    cells = np.argwhere(act)
    idx[act] = np.arange(len(cells))
    acc, m = np.zeros((len(cells), 3)), np.zeros(len(cells))
    for a in corners:
        for x in range(3):
            if a[x] == 0:
                b = list(a)
                b[x] = 1
                da, db = D[tuple((cells + a).T)], D[tuple((cells + b).T)]
                on = (da < 0) != (db < 0)
                t = np.where(on, da / np.where(on, da - db, 1), 0)
                p = np.tile(np.array(a, float), (len(cells), 1))
                p[:, x] = t
                acc += p * on[:, None]
                m += on
    V = lo + h * (cells + acc / m[:, None])
    F = []
    for x in range(3):
        y, z = (x + 1) % 3, (x + 2) % 3
        a = np.take(S, range(S.shape[x] - 1), x)
        b = np.take(S, range(1, S.shape[x]), x)
        for flip, on in ((0, a & ~b), (1, ~a & b)):
            q = np.argwhere(on)
            q = q[(q[:, y] > 0) & (q[:, z] > 0) & (q[:, y] < S.shape[y] - 1) & (q[:, z] < S.shape[z] - 1)]
            uy, uz = np.eye(3, dtype=int)[y], np.eye(3, dtype=int)[z]
            f = np.stack([idx[tuple((q - o).T)] for o in (uy + uz, uz, 0 * uy, uy)], 1)
            F.append(f[:, ::-1] if flip else f)
    return V, np.concatenate(F)


def path(pts, r0, r1, k, mid=None):
    n = len(pts) - 1
    r = lambda t: (r0 + (r1 - r0) * t) if mid is None else np.interp(t, [0, .5, 1], [r0, mid, r1])
    return [('r', pts[i], pts[i + 1], r(i / n), r((i + 1) / n), k if not i else .0015) for i in range(n)]       # (soft joins between its own rods would bulge)


def long_bone(a, b, r, knob=1.9, side=(0, 1, 0), split=.8, bow=0.0, k=None):
    """A shaft with two knuckles at each end, set across `side`."""
    a, b, s = np.asarray(a, float), np.asarray(b, float), np.asarray(side, float)
    k = k or r * 1.3
    d = (b - a) / np.linalg.norm(b - a)
    mid = (a + b) / 2 + np.cross(d, s) * bow
    out = [('r', a, mid, r * 1.12, r * .82, k), ('r', mid, b, r * .82, r * 1.15, .0015)]
    for p, q in ((a, 1), (b, -1)):
        for w in (-1, 1):
            out.append(('e', p + s * w * r * split * knob * .62 + d * q * r * .4, (r * knob * .72,) * 3, k))
    return out


# ------------------------------------------------------------------ the pieces for hand and air
def rib_blade(L=.46):
    t = np.linspace(0, 1, 12)
    p = [A((x - .5) * L, 0, .42 * L * np.sin(np.pi * x) ** .85) for x in t]
    return path(p, .017, .010, .012, mid=.014) + [('e', p[0], (.026, .018, .022), .014), ('e', p[1] + A(0, .012, .010), (.016, .014, .014), .012)]


def femur(L=1.0):
    """The thigh bone she fights with, as long as a staff: ball, neck, trochanter and the two condyles."""
    r = L * .0185
    return [('r', A(0, 0, .06 * L), A(0, .012 * L, .5 * L), r * 1.15, r * .95, .03 * L), ('r', A(0, .012 * L, .5 * L), A(0, 0, .88 * L), r * .95, r * 1.12, .002),
            ('r', A(0, 0, .88 * L), A(.085 * L, 0, .955 * L), r * 1.05, r * .85, .03 * L), ('e', A(.105 * L, 0, .97 * L), (.052 * L,) * 3, .012 * L), ('e', A(-.022 * L, 0, .935 * L), (.040 * L, .036 * L, .048 * L), .03 * L),
            ('e', A(.024 * L, 0, .845 * L), (.02 * L, .02 * L, .02 * L), .02 * L), ('e', A(.040 * L, -.008 * L, .035 * L), (.036 * L, .055 * L, .040 * L), .02 * L), ('e', A(-.040 * L, -.008 * L, .035 * L), (.036 * L, .055 * L, .040 * L), .02 * L),
            ('-e', A(0, -.05 * L, .01 * L), (.016 * L, .05 * L, .035 * L), .012 * L)]


def vertebra(s=1.0):
    """One link of the whip: body, arch, spine, wings, and the hole the light runs through (axis x)."""
    q = lambda *v: A(*v) * s
    return [('e', q(0, 0, -.012), q(.021, .036, .028), .010 * s), ('e', q(.019, 0, -.012), q(.008, .038, .030), .006 * s), ('e', q(-.019, 0, -.012), q(.008, .038, .030), .006 * s),
            ('r', q(0, .022, .008), q(-.004, .020, .034), .010 * s, .009 * s, .010 * s), ('r', q(0, -.022, .008), q(-.004, -.020, .034), .010 * s, .009 * s, .010 * s), ('r', q(-.004, .020, .034), q(-.006, 0, .044), .009 * s, .010 * s, .010 * s),
            ('r', q(-.004, -.020, .034), q(-.006, 0, .044), .009 * s, .010 * s, .010 * s), ('r', q(-.006, 0, .044), q(-.030, 0, .086), .010 * s, .007 * s, .010 * s), ('r', q(-.002, .024, .026), q(-.012, .070, .034), .009 * s, .006 * s, .010 * s),
            ('r', q(-.002, -.024, .026), q(-.012, -.070, .034), .009 * s, .006 * s, .010 * s), ('-r', q(-.06, 0, .020), q(.06, 0, .020), .0095 * s, .0095 * s, .004 * s)]


def scapula(s=1.0):
    """Her shield: a shoulder blade, its ridge outwards (y)."""
    q = lambda *v: A(*v) * s
    out = [('e', q(0, 0, .02), q(.150, .012, .21), .02 * s), ('e', q(.04, 0, .12), q(.13, .011, .13), .02 * s), ('r', q(-.12, .004, .16), q(-.05, .004, -.20), .014 * s, .012 * s, .02 * s), ('r', q(.15, .004, .16), q(-.04, .004, -.21), .012 * s, .012 * s, .02 * s)]
    return out + [('r', q(.12, .02, .10), q(-.10, .055, .15), .012 * s, .016 * s, .02 * s), ('r', q(-.10, .055, .15), q(-.17, .070, .19), .018 * s, .024 * s, .02 * s), ('e', q(-.13, 0, .19), q(.035, .022, .040), .02 * s)]


def glyph(i, s=.034):
    """The signs that turn about her palm, each laid out of little bones (in the y-z plane, s metres to its edge)."""
    q = lambda y, z: A(0, y * s, z * s)
    lb = lambda a, b, r=.0032: long_bone(q(*a), q(*b), r, 1.7, side=(1, 0, 0), k=.003)
    arc = lambda c, r, t0, t1, w=.0032, n=19: path([q(c[0] + r * np.cos(np.radians(t)), c[1] + r * np.sin(np.radians(t))) for t in np.linspace(t0, t1, n)], w, w, .002)
    ball = lambda y, z, r=.0062: [('e', q(y, z), (r, r, r), .002)]
    return [lambda: arc((0, 0), .92, 20, 160) + arc((0, 0), .92, 200, 340) + ball(0, 0, .009),                                                          # an eye
            lambda: lb((-.8, .85), (.8, .85)) + lb((-.8, -.85), (.8, -.85)) + lb((-.62, .75), (.62, -.75)) + lb((.62, .75), (-.62, -.75)),            # the hourglass
            lambda: lb((-.9, -.7), (.9, -.7)) + lb((-.9, -.7), (0, .95)) + lb((.9, -.7), (0, .95)) + ball(0, -.2),                                      # the hill
            lambda: lb((0, -1), (0, 1)) + sum((arc((0, z), .55, 200, 340, .0026) for z in (.95, .45, -.05)), []),                                      # ribs on a spine
            lambda: arc((0, 0), .95, 40, 320) + lb((0, 0), (.95, 0)) + ball(-.1, 0),                                                                    # the open ring
            lambda: lb((0, -1), (0, .1)) + lb((0, .1), (-.7, .95)) + lb((0, .1), (.7, .95)) + ball(0, .85),                                             # the fork
            lambda: arc((-.45, 0), .5, 0, 360, .003, 25) + arc((.45, 0), .5, 0, 360, .003, 25)][i % 7]()                                                # the pair of rings


# ------------------------------------------------------------------ the wolf
def skull():
    o = [('e', (.055, 0, .020), (.088, .060, .056), .02), ('e', (.13, 0, .012), (.065, .058, .046), .03), ('r', (.17, 0, .004), (.325, 0, -.022), .040, .023, .03), ('r', (.17, .018, -.012), (.31, .012, -.034), .026, .014, .02),
         ('r', (.17, -.018, -.012), (.31, -.012, -.034), .026, .014, .02), ('r', (-.055, 0, .046), (.02, 0, .074), .013, .013, .022), ('r', (.02, 0, .074), (.13, 0, .056), .012, .007, .022), ('e', (-.03, 0, .035), (.030, .030, .026), .02)]
    for s in (1, -1):
        o += [('r', (.175, .042 * s, -.018), (.10, .079 * s, -.016), .013, .012, .014), ('r', (.10, .079 * s, -.016), (.018, .060 * s, -.006), .012, .011, .014),
              ('r', (.152, .040 * s, .043), (.098, .060 * s, .040), .013, .010, .016), ('e', (.0, .030 * s, -.030), (.022, .016, .018), .012)]
    for s in (1, -1):
        o += [('-e', (.130, .060 * s, .018), (.034, .036, .027), .007), ('-r', (.150, .055 * s, .034), (.112, .066 * s, .020), .012, .010, .006), ('-e', (.070, .072 * s, .012), (.040, .020, .032), .014)]
    o += [('-e', (.332, 0, -.008), (.026, .013, .013), .008)]
    for s in (1, -1):
        o += [('r', (.292, .020 * s, -.038), (.303, .025 * s, -.104), .0100, .0020, .004)]                                                       # the long teeth
        o += [('r', (.27 - .024 * i, (.021 + .0042 * i) * s, -.036), (.272 - .024 * i, (.022 + .0042 * i) * s, -.060 - .012 * (i == 3)), .0092, .003, .003) for i in range(5)]
        o += [('r', (.322 - .003 * i, (.006 + .009 * i) * s, -.032), (.326 - .003 * i, (.006 + .009 * i) * s, -.054), .0055, .0022, .003) for i in range(2)]
    return o


def jaw():
    o = []
    for s in (1, -1):
        o += path([A(.0, .056 * s, .0), A(.03, .052 * s, -.036), A(.10, .040 * s, -.052), A(.19, .024 * s, -.050), A(.275, .009 * s, -.040)], .013, .011, .012)
        o += [('r', (.03, .052 * s, -.030), (.036, .054 * s, .022), .012, .007, .012), ('r', (.262, .016 * s, -.036), (.272, .023 * s, .024), .0088, .0020, .004)]
        o += [('r', (.235 - .024 * i, (.018 + .0042 * i) * s, -.040), (.236 - .024 * i, (.019 + .0042 * i) * s, -.020), .0075, .003, .003) for i in range(5)]
    return o + [('e', (.278, 0, -.042), (.018, .016, .011), .012)]


def paw(back=False):
    o = []
    for i, y in enumerate((-.042, -.0145, .0145, .042)):
        f = .012 if i in (1, 2) else 0
        o += [('r', (0, y * .55, .150), (.022, y * .9, .045), .0095, .0085, .006), ('e', (.024, y * .95, .040), (.013, .011, .012), .006), ('r', (.026, y, .038), (.062 + f, y * 1.18, .040), .0085, .0075, .005),
              ('r', (.062 + f, y * 1.18, .040), (.088 + f, y * 1.25, .017), .0080, .0075, .005), ('r', (.090 + f, y * 1.25, .018), (.132 + f, y * 1.36, .000), .0085, .0016, .004)]
    return o + [('e', (-.004, 0, .158), (.020, .027, .018), .010)] + ([('r', (-.012, 0, .15), (-.050, 0, .185), .015, .012, .012)] if back else [])


def spine_line(t):
    """Where the backbone runs: 0 tail root, 1 skull."""
    K = np.array([(-.66, .84), (-.50, .895), (-.25, .945), (.02, .945), (.25, .915), (.44, .905), (.57, .96), (.67, 1.05), (.755, 1.135)])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(K, axis=0), axis=1))]
    s /= s[-1]
    from numpy import interp
    f = lambda u: A(interp(u, s, K[:, 0]), 0, interp(u, s, K[:, 1]))
    return sum(f(np.clip(t + d, 0, 1)) for d in (-.04, -.02, 0, .02, .04)) / 5


def wolf():
    """name -> dict(prims, pivot, parent). Pieces are in the standing pose; a pose turns each about its pivot."""
    W = {}
    add = lambda n, prims, piv, par: W.__setitem__(n, dict(prims=prims, pivot=np.asarray(piv, float), parent=par))
    N = 20                                               # back, chest and neck bones, tail end first
    c = [spine_line((i + .5) / N) for i in range(N)]

    def link(i):
        p = c[i]
        d = c[min(i + 1, N - 1)] - c[max(i - 1, 0)]
        d /= np.linalg.norm(d)
        up = A(-d[2], 0, d[0])
        L = np.linalg.norm(c[min(i + 1, N - 1)] - c[max(i - 1, 0)]) / (1 if i in (0, N - 1) else 2)
        chest, neck = 7 <= i <= 14, i > 14
        r = .023 if not neck else .030
        h = np.interp(i, [0, 6, 10, 13, 15, 19], [.045, .058, .100, .135, .125, .060])
        o = [('e', p, (L * .40, r * 1.15, r), .008), ('r', p - d * L * .3, p + d * L * .3, r * 1.02, r * 1.02, .006), ('r', p + up * r * .8, p + up * (r + h) - d * (.045 if chest else .012 if not neck else .055), .0115, .0045, .012)]
        w = .062 if i < 6 else .036 if chest else .046
        for s in (1, -1):
            o.append(('r', p + A(0, .014 * s, 0) + up * .008, p + A(0, w * s, 0) + up * (.006 if i < 6 else .012) + d * (.015 if i < 6 else -.006), .0105, .0065, .010))
        return o, p - d * L / 2
    for i in range(N):
        o, piv = link(i)
        add(f'back{i:02d}', o, piv, f'back{i - 1:02d}' if i else 'hips')
    hip = A(-.56, 0, .845)
    o = []
    for s in (1, -1):
        o += [('r', A(-.47, .072 * s, .925), A(-.565, .078 * s, .835), .026, .018, .02), ('e', A(-.455, .078 * s, .925), (.042, .014, .042), .02), ('e', A(-.565, .085 * s, .815), (.034, .024, .034), .014), ('r', A(-.575, .076 * s, .815), A(-.70, .066 * s, .800), .017, .022, .02),
              ('r', A(-.565, .070 * s, .805), A(-.60, .012 * s, .745), .014, .013, .016), ('r', A(-.60, .012 * s, .745), A(-.69, .055 * s, .785), .011, .012, .014)]
    o += [('e', A(-.55, 0, .885), (.070, .050, .026), .03), ('r', A(-.52, .06, .91), A(-.52, -.06, .91), .020, .020, .02)]
    add('hips', o, hip, None)
    q = A(-.655, 0, .865)
    for i in range(13):
        a = np.interp(i, [0, 3, 8, 12], [-.55, -1.05, -1.10, -.55])
        L = np.interp(i, [0, 12], [.046, .036])
        d = A(-np.cos(a), 0, np.sin(a))
        r = np.interp(i, [0, 12], [.016, .0065])
        add(f'tail{i:02d}', long_bone(q + d * .004, q + d * (L - .004), r * .72, 1.7), q, f'tail{i - 1:02d}' if i else 'hips')
        q = q + d * L
    for j in range(8):                                   # ribs, each on its chest bone; the breast bone on the middle one
        i = 14 - j
        p = c[i]
        drop, wide, sweep = np.interp(j, [0, 3, 7], [.29, .365, .275]), np.interp(j, [0, 3, 7], [.095, .145, .125]), np.interp(j, [0, 7], [.05, -.055])
        for s, nm in ((1, 'L'), (-1, 'R')):
            t = np.linspace(0, 1, 15)
            pts = [A(p[0] + sweep * u - .03 * np.sin(np.pi * u), s * (.020 + wide * np.sin(np.pi * min(1, u * (.80 if j < 6 else .66) + .06)) ** .75), p[2] - .004 - drop * u ** 1.12) for u in t]
            add(f'rib{j}{nm}', path(pts, .0130, .0095, .008, mid=.0105) + [('e', pts[0], (.015, .013, .015), .008)], p, f'back{i:02d}')
    o = path([A(.50, 0, .635), A(.36, 0, .572), A(.20, 0, .545), A(.06, 0, .575)], .017, .012, .012) + [('e', A(x, 0, z), (.018, .020, .013), .008) for x, z in ((.50, .635), (.41, .592), (.32, .562), (.23, .550), (.14, .555))]
    add('breast', o, c[12], 'back12')
    head = c[N - 1] + A(.030, 0, .030)
    tilt = -.20
    R = np.array([[np.cos(tilt), 0, -np.sin(tilt)], [0, 1, 0], [np.sin(tilt), 0, np.cos(tilt)]])

    def put(prims, at):
        out = []
        for p in prims:
            if p[0].endswith('r'):
                out.append((p[0], R @ np.asarray(p[1], float) * 1.30 + at, R @ np.asarray(p[2], float) * 1.30 + at, p[3] * 1.30, p[4] * 1.30, p[5]))
            else:
                out.append((p[0], R @ np.asarray(p[1], float) * 1.30 + at, np.asarray(p[2], float) * 1.30, p[3]))
        return out
    add('skull', put(skull(), head), head, f'back{N - 1:02d}')
    W['skull']['eyes'] = [R @ A(.112, .040 * e, .016) * 1.30 + head for e in (1, -1)]
    jp = head + R @ A(.022, 0, -.022) * 1.30
    add('jaw', put(jaw(), jp), jp, 'skull')
    for s, nm in ((1, 'L'), (-1, 'R')):
        y = s * .118
        sh, el, wr = A(.505, y, .690), A(.360, y * 1.02, .490), A(.405, y * 1.02, .200)
        top = A(.330, y * .72, .955)
        o = [('e', (sh * .42 + top * .58), (.055, .011, .125), .02), ('r', top + A(-.03, 0, -.01), sh, .012, .014, .02), ('r', top + A(.045, 0, .0), sh + A(.004, 0, .01), .010, .015, .02), ('r', top + A(.005, s * .012, .0), sh + A(-.005, s * .026, .035), .009, .014, .014), ('e', sh, (.026, .021, .024), .012)]
        add(f'blade{nm}', o, top, 'back12')
        add(f'arm{nm}', long_bone(sh, el, .0205, 1.9, bow=-.012), sh, f'blade{nm}')
        add(f'fore{nm}', long_bone(el, wr, .0160, 1.75, bow=.012) + [('r', el + A(-.045, 0, .030), wr + A(-.020, s * .012, .02), .0125, .006, .008), ('e', el + A(-.046, 0, .034), (.016, .012, .018), .01)], el, f'arm{nm}')
        add(f'paw{nm}', [_mv(p, A(wr[0] + .004, wr[1], 0) + A(0, 0, .010)) for p in paw()], wr, f'fore{nm}')
        hp, kn, hk = A(-.565, s * .100, .812), A(-.395, s * .128, .560), A(-.640, s * .125, .335)
        add(f'thigh{nm}', long_bone(hp, kn, .0230, 1.8, bow=.014) + [('e', hp + A(0, -s * .008, .004), (.027,) * 3, .01)], hp, 'hips')
        add(f'shin{nm}', long_bone(kn, hk, .0180, 1.8, bow=.012) + [('r', kn + A(-.012, s * .018, -.012), hk + A(.0, s * .014, .02), .006, .006, .005), ('e', kn + A(.030, 0, .012), (.014, .013, .018), .004)], kn, f'thigh{nm}')
        f0 = hk + A(.012, 0, -.02)
        o = [('r', hk + A(-.050, 0, .035), hk + A(.0, 0, -.006), .014, .018, .012)]
        for y2 in (-.022, -.007, .007, .022):
            o.append(('r', hk + A(.004, y2 * .6, -.012), A(-.600, hk[1] + y2, .150), .0105, .0095, .006))
        add(f'hock{nm}', o, hk, f'shin{nm}')
        add(f'foot{nm}', [_mv(p, A(-.605, hk[1], .010)) for p in paw() if not (p[0] == 'r' and p[1][2] > .149) and not (p[0] == 'e' and p[1][2] > .15)], A(-.600, hk[1], .150), f'hock{nm}')
    for nm in 'LR':                                      # the hind foot's own long bones reach down to its toes
        s = 1 if nm == 'L' else -1
        W[f'hock{nm}']['prims'] += [('r', A(-.600, s * .125 + y2, .150), A(-.582, s * .125 + y2 * 1.4, .055), .0095, .0088, .006) for y2 in (-.022, -.007, .007, .022)]
        W[f'foot{nm}']['pivot'] = A(-.582, s * .125, .052)
    return W


def _mv(p, d):
    return (p[0], np.asarray(p[1], float) + d, np.asarray(p[2], float) + d, *p[3:]) if p[0].endswith('r') else (p[0], np.asarray(p[1], float) + d, *p[2:])


# ------------------------------------------------------------------ a look at it, without Blender
def draw(meshes, W, H, yaw, pitch, scale, at, bg=(38, 42, 40)):
    img, zb = np.tile(np.array(bg, float), (H, W, 1)), np.full((H, W), -1e9)
    cy, sy, cp, sp = np.cos(yaw), np.sin(yaw), np.cos(pitch), np.sin(pitch)
    r, u, f = A(-sy, cy, 0), A(-cy * sp, -sy * sp, cp), A(cy * cp, sy * cp, sp)       # f points at the eye
    L = (f * .55 + u * .65 - r * .5)
    L /= np.linalg.norm(L)
    for V, F, col in meshes:
        a, b, c, d = (V[F[:, i]] for i in range(4))
        n = np.cross(c - a, d - b)
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        vn = np.zeros_like(V)
        for i in range(4):
            np.add.at(vn, F[:, i], n)
        vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-12)
        for s, t in [(i / 4, j / 4) for i in range(4) for j in range(4)]:
            w = ((1 - s) * (1 - t), s * (1 - t), s * t, (1 - s) * t)
            p = sum(w[i] * V[F[:, i]] for i in range(4)) - at
            m = sum(w[i] * vn[F[:, i]] for i in range(4))
            x, y, z = (W / 2 + p @ r * scale).astype(int), (H / 2 - p @ u * scale).astype(int), p @ f
            k = (x >= 0) & (x < W) & (y >= 0) & (y < H) & (m @ f > -.05)
            x, y, z, m = x[k], y[k], z[k], m[k]
            o = np.argsort(z)
            x, y, z, m = x[o], y[o], z[o], m[o]
            sh = np.clip(m @ L, 0, 1) * .85 + .22 + .25 * (1 - np.clip(m @ f, 0, 1)) ** 3
            q = z >= zb[y, x]
            zb[y[q], x[q]] = z[q]
            img[y[q], x[q]] = np.clip(np.array(col) * sh[q][:, None], 0, 255)
    return img.astype(np.uint8)


if __name__ == '__main__':
    import time
    from PIL import Image
    t0, bone = time.time(), (226, 208, 172)
    P = wolf()
    W_ = [(*shape(p['prims'], .0042 if n in ('skull', 'jaw') else .006), bone) for n, p in P.items()]
    print(len(P), 'pieces', sum(len(m[0]) for m in W_), 'points', round(time.time() - t0, 1), 's')
    a = draw(W_, 1000, 720, np.radians(-90), .08, 440, A(.10, 0, .64))
    b = draw(W_, 700, 720, np.radians(-28), .10, 480, A(.10, 0, .66))
    hd = [m for (n, p), m in zip(P.items(), W_) if n in ('skull', 'jaw', 'back19', 'back18')]
    c = draw(hd, 700, 720, np.radians(-50), .12, 1200, A(.96, 0, 1.09))
    kit = [draw([(*shape(f(), .0045), bone)], 340, 480, y, .2, s, A(*at)) for f, y, s, at in ((rib_blade, -1.3, 640, (0, 0, .1)), (femur, -1.4, 420, (0, 0, .5)), (vertebra, -.7, 2300, (0, 0, .02)), (scapula, 1.2, 900, (0, 0, 0)))]
    top = np.hstack([a, b, c])
    kit = np.hstack(kit)
    im = np.full((720 + 480, 2400, 3), 38, np.uint8)
    im[:720], im[720:, :kit.shape[1]] = top, kit
    Image.fromarray(im).save(sys.argv[1], quality=90)
    print(round(time.time() - t0, 1), 's')
