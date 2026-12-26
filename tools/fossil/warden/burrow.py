"""The Wild Warden's burrow, the arena of the secret boss.   blender -b --python burrow.py -- out.png [samples] [scale%]
The picture is the game's 384 x 224 screen at 3 px a unit. at(x, y, d) gives the point that lands on game pixel (x, y) at depth d (d = 0 is where
the fighters stand, + is further in). The skull is the Z-Anatomy / BodyParts3D one (tools/fossil/foramen/view.py), cut to its front half."""
import sys, os, math, random
import bpy, numpy as np
from mathutils import Vector, noise
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'foramen'))
import view
view.R = os.environ.get('MODELS', view.R)
A = sys.argv[sys.argv.index('--') + 1:]; OUT, SMP, PC = A[0], int(A[1]) if len(A) > 1 else 32, int(A[2]) if len(A) > 2 else 100
D = 46.0; rnd = random.Random(4)
def at(x, y, d=0.): k = (D + d) / D; return Vector(((x - 192) / 10 * k, d, (112 - y) / 10 * k))
HOLES = [(30, 158, 17), (96, 112, 17), (172, 84, 0), (212, 84, 0), (288, 112, 17), (354, 158, 17)]       # the middle pair are the skull's eyes
WALL = 13.
k = view.load('cranial-nerves', r'^(Occipital bone|Sphenoid bone|Temporal bone|Parietal bone|Frontal bone|Maxilla|Palatine bone|Vomer|Zygomatic bone|Ethmoid bone|Nasal bone|Lacrimal bone|Mandible|.*[Tt]ooth|.*incisor|.*canine|.*molar)')
for o in list(bpy.data.objects):
    if o.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o)
sc = bpy.context.scene; sm = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
lin = lambda h: tuple(((int(h[i:i + 2], 16) / 255) ** 2.2) for i in (1, 3, 5))


def mat(name, cols, scale=1., bump=.6, rough=.95, emit=0, fine=6.):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; L = nt.links; p = nt.nodes['Principled BSDF']; p.inputs['Roughness'].default_value = rough
    if emit: p.inputs['Emission Color'].default_value = (*lin(cols[0]), 1); p.inputs['Emission Strength'].default_value = emit; p.inputs['Base Color'].default_value = (*lin(cols[0]), 1); return m
    co = nt.nodes.new('ShaderNodeTexCoord'); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 9; n.inputs['Roughness'].default_value = .68
    r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .32; r.color_ramp.elements[1].position = .7; r.color_ramp.elements[0].color = (*lin(cols[0]), 1); r.color_ramp.elements[1].color = (*lin(cols[-1]), 1)
    if len(cols) == 3: e = r.color_ramp.elements.new(.5); e.color = (*lin(cols[1]), 1)
    n2 = nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = scale * fine; n2.inputs['Detail'].default_value = 6; b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump; b.inputs['Distance'].default_value = .25
    ob = 'Object'; L.new(co.outputs[ob], n.inputs[0]); L.new(co.outputs[ob], n2.inputs[0]); L.new(n.outputs[0], r.inputs[0]); L.new(r.outputs[0], p.inputs['Base Color']); L.new(n2.outputs[0], b.inputs['Height']); L.new(b.outputs[0], p.inputs['Normal'])
    return m


M = dict(earth=mat('earth', ['#3a2c22', '#6e5440', '#947a5c'], .35, .9), floor=mat('floor', ['#4a3322', '#8a6a44', '#a88858'], .4, .6), root=mat('root', ['#3a2415', '#8a6238'], .9, .8, fine=9), stone=mat('stone', ['#5a5a58', '#8e8a80', '#b4ac9a'], .5, .7),
         bone=mat('bone', ['#8a7c62', '#c8b890', '#e4d8b4'], .35, .5), moss=mat('moss', ['#2c4a1c', '#5f8a30', '#86b04a'], 1.4, 1.), leaf=mat('leaf', ['#2f5a22', '#6c9a38'], .8, .3, .7), dark=mat('dark', ['#050304', '#0c0808'], 1., .1),
         cyan=mat('cyan', ['#35e8f0'], emit=5), amber=mat('amber', ['#ffa62e'], emit=7), cap=mat('cap', ['#4a2c18', '#7a5230'], 2., 1.), nut=mat('nut', ['#a86a28', '#d89a48'], 1.2, .2, .45), cloth=mat('cloth', ['#143a2c', '#1f5a40'], 1.5, .4), gold=mat('gold', ['#a87a28', '#e0b850'], 2., .3, .5))


def mesh(name, V, F, m, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], F); me.materials.append(M[m]); me.polygons.foreach_set('use_smooth', [smooth] * len(me.polygons)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
def grid(name, P, m):
    h, w = P.shape[:2]; I = np.arange(h * w).reshape(h, w); return mesh(name, P.reshape(-1, 3).tolist(), np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4).tolist(), m)
def nz(X, Y, s, seed=0, o=4): return np.array([noise.fractal(Vector((x * s, y * s, seed)), 1., 2., o) for x, y in zip(X.ravel(), Y.ravel())]).reshape(X.shape)
def tube(pts, r0, r1, m, ring=10, wob=.0):
    pts = [Vector(p) for p in pts]; V, F = [], []; n = len(pts)
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized(); u = t.cross(Vector((.2, 1, .1))).normalized(); w = t.cross(u); r = r0 + (r1 - r0) * i / (n - 1)
        for j in range(ring): a = j / ring * 6.2832; q = r * (1 + wob * noise.noise(p * .9 + Vector((j, 0, 0)))); V.append(p + u * math.cos(a) * q + w * math.sin(a) * q)
    F = [(i * ring + j, i * ring + (j + 1) % ring, (i + 1) * ring + (j + 1) % ring, (i + 1) * ring + j) for i in range(n - 1) for j in range(ring)]; return mesh('tube', V, F, m)
def curve(a, b, sag=0., n=26, amp=.5, seed=0):
    a, b = Vector(a), Vector(b); return [a.lerp(b, i / n) + Vector((0, 0, -sag * math.sin(i / n * math.pi))) + Vector((noise.noise(Vector((i * .23, seed, 0))), noise.noise(Vector((i * .23, seed, 5))) * .6, noise.noise(Vector((i * .23, seed, 9))))) * amp * math.sin(min(1, i / n * 4) * 1.57) for i in range(n + 1)]
def ball(c, r, m, sq=(1, 1, 1), rough=.12, sub=3, rot=0):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=1, location=c); o = bpy.context.object; o.scale = (r * sq[0], r * sq[1], r * sq[2]); o.rotation_euler = (0, rot, rnd.random() * 6 if sq == (1, 1, 1) else 0); s = rnd.random() * 99
    for v in o.data.vertices: v.co *= 1 + rough * noise.noise(v.co * 1.7 + Vector((s, 0, 0))) * 2
    o.data.materials.append(M[m]); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); return o
def lamp(c, col, e, r=.3): l = bpy.data.lights.new('l', 'POINT'); l.energy = e; l.color = lin(col); l.shadow_soft_size = r; o = bpy.data.objects.new('l', l); o.location = c; sc.collection.objects.link(o)


# --- the earth: a bowl that comes forward at the sides and overhead, with real tunnels running back into it
gx, gy = np.meshgrid(np.linspace(-40, 424, 620), np.linspace(-40, 190, 330)); e = np.hypot((gx - 192) / 235, (gy - 150) / 175); d = WALL - 12.5 * sm(e, .55, 1.12) + nz(gx, gy, .022, 1) * 2.2 + nz(gx, gy, .09, 7, 3) * .7
tun = np.zeros_like(gx); X2, Y2 = gx.copy(), gy.copy()
for x, y, r in HOLES:
    if not r: continue
    q = np.hypot(gx - x, (gy - y) * (1.0 + .0)) * (1 + .10 * np.sin(np.arctan2(gy - y, gx - x) * 3 + x)); t = 1 - sm(q, r * .80, r * 1.05); d = d - 1.5 * np.exp(-((q - r * 1.28) / (r * .24)) ** 2); d = d + 9. * t; tun = np.maximum(tun, t)
kk = (D + d) / D; grid('wall', np.stack([(X2 - 192) / 10 * kk, d, (112 - Y2) / 10 * kk], -1), 'earth')
for x, y, r in HOLES:                                                    # dark at the end of each, a root rim, moss on the lip
    if not r: continue
    dd = float(d[np.argmin(abs(gy[:, 0] - y)), np.argmin(abs(gx[0] - x))]) - .4; c = at(x, y, dd); s = (D + dd) / D; mesh('end', [c + Vector((math.cos(a) * r * .1 * s * 1.1, 0, math.sin(a) * r * .1 * s * 1.1)) for a in np.linspace(0, 6.283, 40, False)], [list(range(40))], 'dark', False)
    fr = dd - 9.6
    for j in range(3): tube([at(x + math.cos(a) * r * (1.13 + .10 * j + .05 * math.sin(3 * a + j)), y + math.sin(a) * r * (1.10 + .10 * j + .05 * math.cos(2 * a + j)), fr + .3 + .35 * j) for a in np.linspace(j, j + 6.283, 60)], .26 - .05 * j, .16, 'root', 8, .3)
    for i in range(16): a = math.pi * (.12 + .76 * i / 15); ball(at(x + math.cos(a) * r * 1.16, y + math.sin(a) * r * 1.16, fr - .2), .32 + .2 * rnd.random(), 'moss', (1.3, .8, .7), .3, 2)
# --- the floor, trodden earth with a ring of old paving where he stands
fx, fy = np.meshgrid(np.linspace(-24, 24, 420), np.linspace(-19, 16, 280)); fz = -8 + nz(fx, fy, .35, 3) * .16 * sm(np.abs(fy), .5, 3) + .9 * sm(fy, 9, 14) + 1.2 * sm(np.abs(fx), 17, 23) * sm(fy, -6, 0); grid('floor', np.stack([fx, fy, fz], -1), 'floor')
for ring, (R, n) in enumerate(((3.1, 9), (5.6, 15), (8.4, 22))):
    for i in range(n):
        a0, a1 = (i + .06) / n * 6.2832, (i + .94) / n * 6.2832; r0, r1 = R - 1.15, R + 1.15; V = [(math.cos(a) * r * 1.25, 3.4 + math.sin(a) * r * .62, z) for z in (-8.25, -7.93 + rnd.random() * .05) for r, a in ((r0, a0), (r1, a0), (r1, (a0 + a1) / 2), (r1, a1), (r0, a1))]
        o = mesh('slab', V, [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)] + [(j, (j + 1) % 5, (j + 1) % 5 + 5, j + 5) for j in range(5)], 'stone', False); b = o.modifiers.new('b', 'BEVEL'); b.width = .09; b.segments = 2
for R in (4.35, 7.0, 9.7): tube([(math.cos(a) * R * 1.25, 3.4 + math.sin(a) * R * .62, -7.95) for a in np.linspace(0, 6.2832, 120)], .055, .055, 'cyan', 6)
for i in range(12): a = (i + .5) / 12 * 6.2832; tube([(math.cos(a) * r * 1.25, 3.4 + math.sin(a) * r * .62, -7.94) for r in np.linspace(4.35, 9.7, 12)], .045, .045, 'cyan', 5)
# --- two root shelves to stand on: tops at y 144, x 64-112 and 272-320
for x0, x1, s in ((64, 112, 1), (272, 320, -1)):
    a, b = at(x0, 144), at(x1, 144); top = a.z
    for j in range(6): z = top - .30 - .10 * (j % 2); yy = -.7 + j * .5; tube([(a.x - .25 + (b.x - a.x + .5) * t, yy, z + .06 * math.sin(t * 9 + j)) for t in np.linspace(0, 1, 18)], .30, .27, 'root', 10, .25)
    for i in range(34): ball((a.x + rnd.random() * (b.x - a.x), -.8 + rnd.random() * 2.4, top - .10), .17 + .10 * rnd.random(), 'moss', (1.6, 1.2, .45), .3, 2)
    for t in (.15, .5, .85): p = a.lerp(b, t); tube(curve((p.x, .6, top - .4), (p.x + s * -1.2 * (.5 - t) * 3, 8.5, top - 3.4 - rnd.random()), .5, 20, .5, t * 9 + s), .30, .55, 'root', 9, .3)
    for i in range(7): xx = a.x + (b.x - a.x) * (i + .5) / 7; tube(curve((xx, -.8, top - .4), (xx + rnd.uniform(-.2, .2), -.8, top - 1. - rnd.random() * 1.1), 0, 8, .2, i), .05, .015, 'root', 5)
# --- the great stone skull in the wall
for o in k:
    n = len(o.data.polygons); o.data.materials.clear(); o.data.materials.append(M['bone']); o.data.polygons.foreach_set('use_smooth', [True] * n)
lo, hi = view.bounds(k); print('SKULL', [round(v, 3) for v in lo], [round(v, 3) for v in hi]); EY = Vector((0, -.07, 1.590)); S = 40 / 10 / .064 * (D + 7) / D          # his eyes 40 units apart
rig = bpy.data.objects.new('rig', None); sc.collection.objects.link(rig); rig.location = EY; bpy.context.view_layer.update()
for o in k: w = o.matrix_world.copy(); o.parent = rig; o.matrix_parent_inverse = rig.matrix_world.inverted(); o.matrix_world = w
rig.scale = (S, S * .8, S); rig.rotation_euler = (math.radians(4), 0, 0); rig.location = at(192, 85, 8.2)
for x in (172, 212): ball(at(x, 87, 13.5), 1.55, 'dark', (1, .4, 1), 0, 3)
for i in range(60): a = rnd.random() * math.pi; ball(at(192 + math.cos(a) * (50 + rnd.random() * 5), 62 - math.sin(a) * (34 + rnd.random() * 4), 9 + rnd.random()), .4 + .4 * rnd.random(), 'moss', (1.4, 1, .6), .3, 2)
# --- roots: thick ones overhead and down the walls, thin ones hanging
for i, (p, q, r) in enumerate([((-10, 40, 1), (150, -4, 6), .95), ((394, 46, 1), (236, -2, 6), .95), ((-6, 96, 2), (70, 60, 9), .6), ((390, 100, 2), (318, 62, 9), .6), ((120, -6, 5), (140, 60, 11), .5), ((262, -6, 5), (250, 64, 11), .5), ((40, -8, 0), (214, 10, 3), .8), ((350, -8, 0), (180, 6, 3), .8), ((-8, 190, -2), (20, 60, 3), .85), ((392, 190, -2), (366, 60, 3), .85), ((58, 170, 9), (128, 176, 11), .45), ((326, 170, 9), (258, 176, 11), .45)]): tube(curve(at(*p), at(*q), 1.2, 40, 2.0, i * 3), r, r * .35, 'root', 12, .35)
for i in range(46):
    x = rnd.uniform(4, 380); x = x if abs(x - 192) > 30 else x + 70; y0 = -4; ln = rnd.uniform(8, 34); dd = rnd.uniform(2, 9); tube(curve(at(x, y0, dd), at(x + rnd.uniform(-5, 5), y0 + ln, dd), 0, 14, .5, i), .09, .015, 'root', 5)
    if i % 3 == 0:
        for j in range(5): ball(at(x + rnd.uniform(-3, 3), y0 + ln * (.4 + .13 * j), dd - .2), .28, 'leaf', (1.5, .3, .7), .1, 2, rnd.uniform(-1, 1))
# --- stones, mushrooms, his hoard, two banners, acorn lanterns
for i in range(40): x = rnd.uniform(-20, 20); y = rnd.uniform(8.5, 13); ball((x * (1 + y / D), y, -7.6 + .06 * y), rnd.uniform(.3, 1.0), 'stone', (1.2, 1, .8), .25)
for x, y in ((-18.6, -1.), (18.6, -1.), (-20.4, 2.), (20.2, 2.2), (-17.2, 5), (17., 5.4)): ball((x, y, -7.7), rnd.uniform(.8, 1.4), 'stone', (1.2, 1, .8), .25); ball((x, y, -7.0), .6, 'moss', (1.4, 1.2, .4), .3, 2)
def acorn(c, r, tilt=0., lit=False):
    a = ball(c, r, 'amber' if lit else 'nut', (.82, .82, 1.), 0, 3, tilt); u = Vector((math.sin(tilt), 0, math.cos(tilt))); b = ball(Vector(c) + u * r * .5, r, 'cap', (.95, .95, .52), .1, 3, tilt); tube([Vector(c) + u * r * .9, Vector(c) + u * r * 1.35], r * .1, r * .13, 'cap', 6)
for s in (-1, 1):
    for i in range(40): L = rnd.randrange(5); w = (5 - L) * .62; acorn((s * (13.4 + rnd.uniform(-w, w)), 9.4 + rnd.uniform(-w, w) * .5, -7.3 + L * .55), .42, rnd.uniform(-1.8, 1.8))
for x, y, dd in ((61, 78, 5), (323, 78, 5), (136, 40, 7), (248, 40, 7)): tube([at(x, y - 34, dd), at(x, y - 6, dd)], .05, .05, 'root', 5); acorn(at(x, y, dd), .62, 0, True); lamp(at(x, y + 3, dd - 1.6), '#ffc070', 700 if y > 50 else 420)
for x, y, dd in ((8, 178, 3), (13, 181, 2), (377, 178, 3), (371, 182, 2), (120, 172, 11), (126, 173, 10.5), (262, 172, 11), (147, 118, 11), (238, 119, 11)):
    c = at(x, y, dd); tube([c + Vector((0, 0, -.8)), c], .09, .12, 'bone', 7); ball(c, .38, 'cyan', (1, 1, .55), .05, 3); lamp(c + Vector((0, -.8, .2)), '#40e8ff', 26)
for x in (134, 250):                                                     # the glyph of the branching nerve on green cloth
    P = np.zeros((14, 9, 3)); 
    for i in range(14):
        for j in range(9): u, v = j / 8 - .5, i / 13; q = at(x + u * 20, 104 + v * 36 + (3 if abs(u) < .3 else 0) * v - abs(u) * 6 * v, 9.6 + .35 * math.sin(u * 7 + v * 3)); P[i, j] = q
    grid('banner', P, 'cloth'); B = [P[0, j] for j in range(9)] + [P[i, 8] for i in range(14)] + [P[13, j] for j in range(8, -1, -1)] + [P[i, 0] for i in range(13, -1, -1)]; tube([Vector(b) + Vector((0, -.1, 0)) for b in B], .10, .10, 'gold', 6)
    g = lambda a, b: at(x + a, 104 + b, 9.0)
    for q in ([(0, 29), (0, 16), (0, 7)], [(0, 20), (-5, 14), (-6, 8)], [(0, 20), (5, 14), (6, 8)], [(0, 12), (-3, 8)], [(0, 12), (3, 7)]): tube([g(*p) for p in q], .10, .08, 'cyan', 6); ball(g(*q[-1]), .16, 'cyan', (1, 1, 1), 0, 2)
# --- light: cool moonlight from an opening above, warm lanterns, a soft fill so the stage reads
def area(p, to, size, e, col): l = bpy.data.lights.new('a', 'AREA'); l.energy = e; l.size = size; l.color = lin(col); o = bpy.data.objects.new('a', l); o.location = p; o.rotation_euler = (Vector(to) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
area((0, -10, 17), (0, 8, 0), 9, 5200, '#8fd0ff'); area((-22, -26, 8), (0, 8, -2), 16, 5200, '#ffe0ba'); area((22, -26, 6), (0, 8, -2), 16, 4200, '#c4dcff'); area((0, 1, 16.5), (0, 5, -8), 3.5, 1500, '#c8f0ff')
w = bpy.data.worlds.new('w') if not sc.world else sc.world; sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.03, .045, .07, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .8
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); co.location = (0, -D, 0); co.rotation_euler = (math.pi / 2, 0, 0); cam.sensor_width = 36; cam.lens = 36 * D / 38.4; sc.camera = co
sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = SMP; sc.eevee.use_raytracing = SMP > 20; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1152, 672, PC; sc.render.film_transparent = False
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = float(os.environ.get('EXPO', 0)); sc.render.filepath = os.path.abspath(OUT); bpy.ops.render.render(write_still=True); print('DONE')
