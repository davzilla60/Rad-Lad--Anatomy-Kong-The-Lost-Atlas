"""Things only "The Fine Print" has, added to the cranium (sets/cranium.py): the bone Katrina sits on, an outcrop of the
skull's inner wall with a fissure in it, the little watching device, the contract, and Dr Dissection's insignia.

  python sets/fine_props.py        repaints the textures in sets/fine_tex/ (plain Python; no Blender)

The contract is story, not law. Its two clauses are word for word as in the script.
"""
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, 'fine_tex')
PW, PH, WIN = 1200, 2660, 1400            # the page in pixels, and how much of its height shows at once
C42 = ("4.2", "PROTECTIVE OBLIGATION", "The Guardian shall take all action reasonably necessary to safeguard the entrusted Atlas pages from "
       "unauthorised recovery.")
C43 = ("4.3", "FULFILMENT AND RELEASE", "Where the Guardian has exhausted all reasonable protective measures and the entrusted pages are "
       "nevertheless recovered by another party, the Guardian\u2019s obligation shall be deemed fulfilled and shall terminate immediately.")
SPAN = {'42': (1395, 1716), '43': (1746, 2262)}       # where the two sit on the page (paint() checks it)


# ------------------------------------------------------------------ painting (plain Python)
def insignia(d, cx, cy, r, col, w):
    """His mark: the rings of his staff, a D, and a scalpel down through it."""
    e = lambda rx, ry, k=1.0: d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), outline=col, width=max(1, int(w * k)))
    e(r, r, 1.3)
    e(r * .90, r * .90, .5)
    e(r * .90, r * .30, .5)
    for i in range(24):
        a = i / 24 * 2 * math.pi
        d.line((cx + math.cos(a) * r * .90, cy + math.sin(a) * r * .90, cx + math.cos(a) * r * (.97), cy + math.sin(a) * r * .97), fill=col, width=max(1, int(w * .5)))
    b, x0 = w * 1.9, cx - r * .27                                                       # the D
    d.line((x0, cy - r * .50, x0, cy + r * .50), fill=col, width=int(b))
    d.arc((x0 - r * .55, cy - r * .5 - b / 2, x0 + r * .62, cy + r * .5 + b / 2), -90, 90, fill=col, width=int(b))
    d.line((x0 - r * .12, cy - r * .5, x0 + r * .06, cy - r * .5), fill=col, width=int(b))
    d.line((x0 - r * .12, cy + r * .5, x0 + r * .06, cy + r * .5), fill=col, width=int(b))
    x = cx + r * .02                                                                    # the scalpel, set clear of the D
    d.polygon([(x - r * .12, cy - r * .80), (x + r * .12, cy - r * .80), (x + r * .13, cy + r * .52), (x - r * .05, cy + r * .90), (x - r * .13, cy + r * .84)], fill=0 if isinstance(col, int) else (0, 0, 0))
    d.polygon([(x - r * .045, cy - r * .72), (x + r * .045, cy - r * .72), (x + r * .045, cy + r * .20), (x - r * .045, cy + r * .20)], fill=col)
    d.polygon([(x - r * .06, cy + r * .26), (x + r * .06, cy + r * .26), (x + r * .055, cy + r * .50), (x - r * .05, cy + r * .80)], fill=col)


def paint():
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    os.makedirs(TEX, exist_ok=True)
    F = lambda n, s: ImageFont.truetype('C:/Windows/Fonts/' + n, s)
    head, sub, body, small, sign, cap = F('georgiab.ttf', 72), F('georgiai.ttf', 34), F('georgia.ttf', 47), F('georgia.ttf', 29), F('segoescb.ttf', 60), F('georgiab.ttf', 41)
    base = Image.new('RGB', (PW, PH), 0)
    hl = {k: Image.new('RGB', (PW, PH), 0) for k in SPAN}
    d = ImageDraw.Draw(base)
    cream, dim, violet, gold = (244, 232, 205), (176, 170, 160), (186, 120, 255), (255, 178, 44)

    def wrap(text, font, width):
        out, line = [], ''
        for w in text.split():
            if d.textlength((line + ' ' + w).strip(), font=font) > width:
                out.append(line)
                line = w
            else:
                line = (line + ' ' + w).strip()
        return out + [line]

    def para(dd, text, x, y, font, col, width, lead):
        for ln in wrap(text, font, width):
            dd.text((x, y), ln, font=font, fill=col)
            y += lead
        return y
    insignia(d, PW / 2, 170, 118, violet, 8)
    d.text((PW / 2, 350), 'GUARDIAN CONTRACT', font=head, fill=cream, anchor='mm')
    d.text((PW / 2, 412), 'for the safe keeping of certain Atlas pages', font=sub, fill=dim, anchor='mm')
    d.line((170, 452, PW - 170, 452), fill=violet, width=3)
    y = para(d, 'Between Dr Dissection (\u201cthe Doctor\u201d) and Katrina Stone (\u201cthe Guardian\u201d), who by signing below agrees to every word of what '
                'follows, including the small ones.', 100, 474, small, dim, PW - 200, 40)
    for x, nm, wd in ((130, 'Dr Dissection', 'the Doctor'), (670, 'Katrina Stone', 'the Guardian')):       # signed at the top, so both names show at once
        d.text((x + 10, 604), nm, font=sign, fill=(206, 160, 255) if x < 500 else (255, 214, 140))
        d.line((x, 704, x + 400, 704), fill=dim, width=2)
        d.text((x, 712), wd, font=small, fill=dim)
    y = 800
    for t, s in (('1.  THE PAGES', 'Such pages of the Atlas of Anatomy as the Doctor may from time to time entrust to the Guardian.'),
                 ('2.  THE PLACE', 'Fossil Falls and all of its bones, whether standing, fallen or asleep.'),
                 ('3.  THE TERM', 'Until released. See clause 4, which the Guardian confirms has been read. Carefully.')):
        d.text((100, y), t, font=F('georgiab.ttf', 32), fill=cream)
        y = para(d, s, 100, y + 44, small, dim, PW - 200, 38) + 18
    d.line((170, y + 6, PW - 170, y + 6), fill=violet, width=3)
    d.text((PW / 2, y + 60), '4.  DUTIES OF THE GUARDIAN', font=cap, fill=cream, anchor='mm')
    y = para(d, '4.1  The Guardian shall reside at the place, look formidable, and turn visitors away.', 100, y + 108, small, dim, PW - 200, 38)
    for k, (no, ttl, text) in (('42', C42), ('43', C43)):
        y0, y1 = SPAN[k]
        assert y < y0 + 20, (k, y)
        for dd, c0, c1 in ((d, cream, cream), (ImageDraw.Draw(hl[k]), gold, gold)):
            dd.text((100, y0 + 26), f'{no}  {ttl}', font=cap, fill=c0)
            y = para(dd, text, 100, y0 + 92, body, c1, PW - 200, 64)
        assert y < y1 - 4, (k, y, y1)
        g = ImageDraw.Draw(hl[k])
        g.rounded_rectangle((58, y0, PW - 58, y1 - 8), 18, outline=(255, 170, 40), width=5)
        glow = hl[k].filter(ImageFilter.GaussianBlur(16))
        fill = Image.new('RGB', (PW, PH), 0)
        ImageDraw.Draw(fill).rounded_rectangle((58, y0, PW - 58, y1 - 8), 18, fill=(40, 22, 2))
        from PIL import ImageChops
        hl[k] = ImageChops.add(ImageChops.add(hl[k], glow), fill)
    y = para(d, '4.4  The Doctor accepts no responsibility for dust, falling masonry, or the opinions of the previous occupant.', 100, y + 40, small, dim, PW - 200, 38)
    insignia(d, PW / 2, PH - 90, 46, violet, 4)
    base = ImageChops.add(base, base.filter(ImageFilter.GaussianBlur(7)).point(lambda v: v // 2))
    base.save(os.path.join(TEX, 'page.png'))
    for k in hl:
        hl[k].save(os.path.join(TEX, f'hl{k}.png'))
    m = Image.new('L', (512, 512), 0)
    insignia(ImageDraw.Draw(m), 256, 256, 215, 255, 17)
    m.filter(ImageFilter.GaussianBlur(1)).save(os.path.join(TEX, 'mark.png'))
    print('page ends', y)


if __name__ == '__main__':
    paint()
    raise SystemExit

# ------------------------------------------------------------------ Blender from here on
import bpy                                          # noqa: E402
import numpy as np                                  # noqa: E402
from mathutils import Matrix, Vector                # noqa: E402

import akcore as ak                                 # noqa: E402
import cranium as CR                                # noqa: E402
import overlook as OV                               # noqa: E402

V = CR.V
SENSOR = V(-7.750, -1.75, .783)                       # in the fissure; the wall's face is about x -7.7
WALL_Y, WALL_HW, WALL_H = -1.2, 4.6, 4.3
FISSURE = [(-3.9, 3.0, .05), (-3.2, 2.05, .035), (-2.75, 1.45, .03), (-2.25, 1.06, .022), (-1.93, .85, .028), (-1.75, .775, .034), (-1.55, .70, .026), (-1.15, .43, .020), (-.7, .05, .03), (-.5, -.4, .03)]


def wall_x(y, z):
    """The outcrop's face: rolling bone, falling back at its top and ends, split by the fissure."""
    y, z = np.asarray(y, float), np.asarray(z, float)
    s, h = np.abs((y - WALL_Y) / WALL_HW), np.maximum(z, 0) / (WALL_H * (1 + .10 * np.sin(y * 1.9 + 1) + .06 * np.sin(y * 4.7)))
    r = (s ** 3.2 + h ** 3.2) ** (1 / 3.2)
    x = -7.72 - 4.5 * np.clip(r - .62, 0, None) ** 2.0 - .10 * np.sin(y * 1.3 + z * .9) - .05 * np.sin(y * 3.1 - z * 2.3 + 1) - .018 * np.sin(y * 9 + z * 6)
    k = np.exp(-(((y - SENSOR.y) / .45) ** 2 + ((z - SENSOR.z) / .4) ** 2))             # flat where the device is
    x = x * (1 - k) + (-7.72 - .012 * np.sin(y * 21) * np.cos(z * 17)) * k
    x = x - .5 * np.exp(-((z + .1) / .25) ** 2) * 0 + .28 * np.clip(.25 - z, 0, .6)       # it spreads a little at the floor
    d, wd = np.full(y.shape, 9.0), np.full(y.shape, .03)
    for (y0, z0, w0), (y1, z1, w1) in zip(FISSURE, FISSURE[1:]):
        by, bz = y1 - y0, z1 - z0
        t = np.clip(((y - y0) * by + (z - z0) * bz) / (by * by + bz * bz), 0, 1)
        q = np.hypot(y - y0 - t * by, z - z0 - t * bz)
        wd, d = np.where(q < d, w0 + t * (w1 - w0), wd), np.minimum(q, d)
    d = d + .005 * np.sin(y * 47 + z * 31) + .003 * np.sin(y * 101 - z * 77)
    chip = .012 * np.sin(y * 74 + 3 * np.sin(z * 31)) * np.sin(z * 83 + 2 * np.sin(y * 29)) * np.exp(-((d - wd * 1.3) / .03) ** 2)
    return x - .22 * (1 - CR._sm(d, wd * .45, wd * 1.30)) + chip


def wall(coll, O, M):
    ys = np.concatenate([np.linspace(-7.6, -4.11, 80), np.linspace(-4.1, -.4, 560), np.linspace(-.38, 5.2, 130)])
    zs = np.concatenate([np.linspace(-1.6, .08, 24), np.linspace(.09, 3.1, 460), np.linspace(3.13, 6.2, 60)])
    Y, Z = np.meshgrid(ys, zs)
    m = CR.mat_painted('WallBone', 'vault', .8, .22, tint='#e2d2b6')
    N, L = m.node_tree.nodes, m.node_tree.links                                          # pores and grain, for the shots right up against it
    p = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    tc, a, b, mx, bp = (N.new('ShaderNode' + k) for k in ('TexCoord', 'TexNoise', 'TexVoronoi', 'Mix', 'Bump'))
    a.inputs['Scale'].default_value, a.inputs['Detail'].default_value, b.inputs['Scale'].default_value = 26, 12, 240
    L.new(tc.outputs['Object'], a.inputs['Vector'])
    L.new(tc.outputs['Object'], b.inputs['Vector'])
    rmp = N.new('ShaderNodeValToRGB')
    rmp.color_ramp.elements[0].position, rmp.color_ramp.elements[1].position = .36, .62
    rmp.color_ramp.elements[0].color, rmp.color_ramp.elements[1].color = (.46, .42, .36, 1), (1, 1, 1, 1)
    L.new(a.outputs[0], rmp.inputs[0])
    mx.data_type, mx.blend_type = 'RGBA', 'MULTIPLY'
    mx.inputs[0].default_value = .8
    L.new(p.inputs['Base Color'].links[0].from_socket, mx.inputs[6])
    L.new(rmp.outputs[0], mx.inputs[7])
    L.new(mx.outputs[2], p.inputs['Base Color'])
    ad = N.new('ShaderNodeMath')
    ad.operation = 'MULTIPLY_ADD'
    ad.inputs[1].default_value = .05
    L.new(b.outputs[0], ad.inputs[0])
    L.new(a.outputs[0], ad.inputs[2])
    L.new(ad.outputs[0], bp.inputs['Height'])
    bp.inputs['Strength'].default_value, bp.inputs['Distance'].default_value = .45, .010
    L.new(p.inputs['Normal'].links[0].from_socket, bp.inputs['Normal'])
    L.new(bp.outputs[0], p.inputs['Normal'])
    return CR.grid_obj('Outcrop', coll, O, wall_x(Y, Z), Y, Z, .30 + Y / 26, .42 + Z / 26, m)


def ledge(coll, O, at, along):
    """A long bone of the giant's hand, half sunk in the floor: a low seat."""
    a = V(*along).normalized()
    p = [ak.tube([at - a * 1.75 + V(0, 0, .24), at - a * 1.2 + V(0, 0, .235), at - a * .5 + V(0, 0, .225), at + a * .5 + V(0, 0, .225), at + a * 1.1 + V(0, 0, .235), at + a * 1.6 + V(0, 0, .27)],
                 [.37, .315, .275, .275, .315, .38], ring=36, per=10)]
    side = V(-a.y, a.x, 0)
    for s, e, r in ((-1.72, -.17, .30), (-1.72, .17, .29), (1.62, -.18, .33), (1.62, .18, .31)):
        p.append(ak.uv_sphere(at + a * s + side * e + V(0, 0, .26), (r, r, r * .92), segs=28, rings=18))
    ob = OV.part_obj('Ledge', coll, ak.merge_parts(*p), CR.mat_bone('LedgeBone', '#77664a', '#b9a57c', 2.6, .5))
    ob.location = O
    return ob


# ------------------------------------------------------------------ the device
def mat_metal(name, col, rough, metal=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value = ak.lin(col)
    p.inputs['Metallic'].default_value, p.inputs['Roughness'].default_value = metal, rough
    return m


def mat_back():
    """Its back plate, with the insignia cut into it."""
    m = mat_metal('DeviceBack', '#8d93a1', .34)
    N, L = m.node_tree.nodes, m.node_tree.links
    p = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    t, mx, b = N.new('ShaderNodeTexImage'), N.new('ShaderNodeMix'), N.new('ShaderNodeBump')
    t.image = bpy.data.images.load(os.path.join(TEX, 'mark.png'), check_existing=True)
    t.image.colorspace_settings.name = 'Non-Color'
    mx.data_type = 'RGBA'
    mx.inputs[6].default_value, mx.inputs[7].default_value = ak.lin('#8d93a1'), ak.lin('#2a1838')
    L.new(t.outputs[0], mx.inputs[0])
    L.new(mx.outputs[2], p.inputs['Base Color'])
    b.invert = True
    b.inputs['Strength'].default_value, b.inputs['Distance'].default_value = .6, .002
    L.new(t.outputs[0], b.inputs['Height'])
    L.new(b.outputs[0], p.inputs['Normal'])
    return m


def cyl(z0, z1, r0, r1, n=40, cap=True):
    v = [V(math.cos(i / n * 6.28318) * r, math.sin(i / n * 6.28318) * r, z) for r, z in ((r0, z0), (r1, z1)) for i in range(n)]
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    if cap:
        f += [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    return dict(verts=v, faces=f)


def device(coll):
    """Looks along +X. About five centimetres across. Returns the root, its light's strength, and the bracket left in the wall."""
    root = bpy.data.objects.new('Device', None)
    coll.objects.link(root)
    dark, steel, brass = mat_metal('DeviceDark', '#2b2e38', .42), mat_metal('DeviceSteel', '#9aa0ae', .28), mat_metal('DeviceBrass', '#a9803e', .32)
    led = CR.mat_emit('DeviceLight', '#9a1cff', 0.0)
    es = next(n for n in led.node_tree.nodes if n.type == 'EMISSION').inputs['Strength']
    glass = mat_metal('DeviceGlass', '#1a0a2c', .05, 0.0)
    pg = next(n for n in glass.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    pg.inputs['Coat Weight'].default_value = 1.0
    turn = Matrix.Rotation(math.radians(90), 4, 'Y')                                    # built looking up +Z, turned to +X

    def add(name, part, mat, smooth=False):
        o = OV.part_obj(name, coll, part, mat, smooth=smooth)
        o.parent, o.matrix_parent_inverse, o.matrix_basis = root, Matrix.Identity(4), turn
        return o
    add('DevBody', ak.rounded_box(V(0, 0, -.006), (.050, .044, .022), r=.006), dark)
    add('DevFace', ak.rounded_box(V(0, 0, .0062), (.044, .038, .004), r=.0018), steel)
    add('DevRing', cyl(.008, .0150, .0145, .0130), brass)
    add('DevRing2', cyl(.0149, .0156, .0108, .0100), dark)
    add('DevLens', ak.uv_sphere(V(0, 0, .0120), (.0096, .0096, .0070), segs=32, rings=16), glass, True)
    add('DevLed', ak.uv_sphere(V(-.0168, .0125, .0085), (.0024, .0024, .0018), segs=16, rings=8), led, True)
    for sx, sy in ((1, 1), (1, -1), (-1, -1)):
        add('DevScrew', cyl(.008, .0092, .0022, .0020, 14), brass).matrix_basis = turn @ Matrix.Translation((sx * .0175, sy * .0145, 0))
    # the back: a plate with the insignia
    me = bpy.data.meshes.new('DevBack')
    w, h, x = .0205, .0205, -.0176
    me.from_pydata([(x, w, -h), (x, -w, -h), (x, -w, h), (x, w, h)], [], [(0, 3, 2, 1)])
    uv = me.uv_layers.new(name='UVMap')
    for i, c in enumerate(((0, 0), (0, 1), (1, 1), (1, 0))):
        uv.data[i].uv = c
    me.materials.append(mat_back())
    bk = bpy.data.objects.new('DevBack', me)
    bk.parent = root
    coll.objects.link(bk)
    # the bracket stays behind, mostly hidden in the crack
    br = bpy.data.objects.new('DeviceBracket', None)
    coll.objects.link(br)
    br.rotation_euler = (math.radians(-21), 0, 0)
    for nm, part, mt in (('BrPlate', ak.rounded_box(V(-.034, 0, 0), (.004, .085, .024), r=.0015), dark), ('BrTab', ak.rounded_box(V(-.020, .030, 0), (.03, .004, .014), r=.0015), dark),
                         ('BrTab2', ak.rounded_box(V(-.020, -.030, 0), (.03, .004, .014), r=.0015), dark)):
        o = OV.part_obj(nm, coll, part, mt, smooth=False)
        o.parent = br
    return root, es, br


# ------------------------------------------------------------------ the contract
def contract(coll, w=1.30):
    """A sheet of light in the air. root faces -Y. Returns root and its knobs: level, top (first pixel shown), k42, k43."""
    h = w * WIN / PW
    root = bpy.data.objects.new('Contract', None)
    coll.objects.link(root)
    m = bpy.data.materials.new('Contract')
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.clear()

    def val(v):
        n = N.new('ShaderNodeValue')
        n.outputs[0].default_value = v
        return n.outputs[0]

    def mth(op, a, b, clamp=False):
        n = N.new('ShaderNodeMath')
        n.operation, n.use_clamp = op, clamp
        for i, s in enumerate((a, b)):
            if isinstance(s, (int, float)):
                n.inputs[i].default_value = s
            else:
                L.new(s, n.inputs[i])
        return n.outputs[0]

    def vec(op, a, b):
        n = N.new('ShaderNodeVectorMath')
        n.operation = op
        L.new(a, n.inputs[0])
        if op == 'SCALE':
            L.new(b, n.inputs['Scale']) if not isinstance(b, float) else setattr(n.inputs['Scale'], 'default_value', b)
        else:
            L.new(b, n.inputs[1])
        return n.outputs[0]
    lv, top, k42, k43, solid = val(0.0), val(0.0), val(0.0), val(0.0), val(0.0)
    sep, comb = N.new('ShaderNodeSeparateXYZ'), N.new('ShaderNodeCombineXYZ')
    L.new(N.new('ShaderNodeTexCoord').outputs['UV'], sep.inputs[0])
    v = mth('SUBTRACT', 1.0, sep.outputs[1])                                            # 0 at the top edge
    L.new(sep.outputs[0], comb.inputs[0])
    L.new(mth('SUBTRACT', 1.0, mth('DIVIDE', mth('ADD', top, mth('MULTIPLY', v, float(WIN))), float(PH))), comb.inputs[1])
    img = {}
    for k in ('page', 'hl42', 'hl43'):
        t = N.new('ShaderNodeTexImage')
        t.image, t.extension = bpy.data.images.load(os.path.join(TEX, k + '.png'), check_existing=True), 'CLIP'
        L.new(comb.outputs[0], t.inputs[0])
        img[k] = t.outputs[0]
    dim = mth('SUBTRACT', 1.0, mth('MULTIPLY', mth('MAXIMUM', k42, k43), .62))
    page = vec('SCALE', img['page'], dim)
    lit = vec('ADD', vec('SCALE', img['hl42'], k42), vec('SCALE', img['hl43'], k43))
    un = N.new('ShaderNodeRGBToBW')
    L.new(lit, un.inputs[0])
    ink = vec('ADD', vec('SCALE', page, mth('SUBTRACT', 1.0, mth('MULTIPLY', un.outputs[0], 5.0, True))), vec('SCALE', lit, 1.15))
    edge = N.new('ShaderNodeMath')                                                      # lines fade out at the top and bottom of the sheet
    fade = mth('MULTIPLY', mth('DIVIDE', v, .05, True), mth('DIVIDE', mth('SUBTRACT', 1.0, v), .05, True))
    N.remove(edge)
    col = vec('SCALE', ink, fade)
    lum = N.new('ShaderNodeRGBToBW')
    L.new(col, lum.inputs[0])
    bg = N.new('ShaderNodeRGB')
    bg.outputs[0].default_value = ak.lin('#141034')
    col = vec('ADD', vec('SCALE', bg.outputs[0], .55), vec('SCALE', col, 1.25))
    em, tr, mx, out = (N.new('ShaderNode' + k) for k in ('Emission', 'BsdfTransparent', 'MixShader', 'OutputMaterial'))
    L.new(col, em.inputs['Color'])
    L.new(mth('MULTIPLY', lv, 1.0), em.inputs['Strength'])
    L.new(mth('MULTIPLY', lv, mth('ADD', mth('ADD', .87, mth('MULTIPLY', solid, .13)), mth('MULTIPLY', lum.outputs[0], .5), True)), mx.inputs[0])
    L.new(tr.outputs[0], mx.inputs[1])
    L.new(em.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs['Surface'])
    m.surface_render_method = 'BLENDED'

    def quad(name, x, z, qw, qh, y, mat):
        me = bpy.data.meshes.new(name)
        me.from_pydata([(x - qw / 2, y, z - qh / 2), (x + qw / 2, y, z - qh / 2), (x + qw / 2, y, z + qh / 2), (x - qw / 2, y, z + qh / 2)], [], [(0, 1, 2, 3)])
        u = me.uv_layers.new(name='UVMap')
        for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
            u.data[i].uv = c
        me.materials.append(mat)
        o = bpy.data.objects.new(name, me)
        o.parent, o.visible_shadow = root, False
        coll.objects.link(o)
        return o
    obs = [quad('ContractSheet', 0, 0, w, h, 0, m)]
    line, ls = CR.mat_screen('ContractEdge', tint='#ffcf7a', strength=2.6, alpha=1.0)
    for x, z, a, b in ((0, h / 2 + .012, w + .05, .010), (0, -h / 2 - .012, w + .05, .010), (-w / 2 - .02, 0, .010, h + .03), (w / 2 + .02, 0, .010, h + .03),
                       (0, h / 2 + .034, w * .72, .005), (0, -h / 2 - .034, w * .72, .005)):
        obs.append(quad('ContractEdge', x, z, a, b, -.002, line))
    for sx in (-1, 1):                                                                   # little diamonds at its corners
        for sz in (-1, 1):
            q = quad('ContractStud', 0, 0, .035, .035, 0, line)
            q.location, q.rotation_euler = (sx * (w / 2 + .02), -.004, sz * (h / 2 + .012)), (0, math.radians(45), 0)
            obs.append(q)
    li = bpy.data.lights.new('ContractLight', 'AREA')
    li.shape, li.size, li.size_y, li.color, li.volume_factor, li.use_shadow = 'RECTANGLE', w, h, ak.lin('#ffd9a0')[:3], 0.0, False
    lo = bpy.data.objects.new('ContractLight', li)
    lo.parent, lo.rotation_euler = root, (math.radians(90), 0, 0)
    coll.objects.link(lo)
    return dict(root=root, w=w, h=h, level=lv, top=top, k42=k42, k43=k43, solid=solid, edge=ls, light=li, obs=obs)


def set_contract(D, k, top, k42, k43, t):
    """k 0..1: it opens from a line to a sheet."""
    D['root'].scale = (min(1, .04 + k * 1.9), 1, max(.004, min(1, (k - .42) * 1.9)))
    for o in D['obs']:
        o.hide_render = k <= .005
    D['level'].default_value = min(1, k * 1.4) * (1 if D['solid'].default_value > .5 else 1 + .02 * math.sin(t * 7.3))
    D['edge'].default_value = min(1, k * 2.2)
    D['top'].default_value, D['k42'].default_value, D['k43'].default_value = top, k42, k43
    D['light'].energy = 7 * k


def on_page(D, px, py, top):
    """World place of a pixel of the page."""
    x, z = (px / PW - .5) * D['w'], (.5 - (py - top) / WIN) * D['h']
    return D['root'].matrix_world @ V(x, -.01, z)


def dusty(ch):
    """Dust from the fight, on her clothes and boots but not her face."""
    mt = ch['rig'].mesh.data.materials[0]
    N, L = mt.node_tree.nodes, mt.node_tree.links
    p = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    src = p.inputs['Base Color'].links[0].from_socket
    tc, nz, nz2, sep, mr, mu, mx, ram = (N.new('ShaderNode' + k) for k in ('TexCoord', 'TexNoise', 'TexNoise', 'SeparateXYZ', 'MapRange', 'Math', 'Mix', 'ValToRGB'))
    nz.inputs['Scale'].default_value, nz.inputs['Detail'].default_value = 7.0, 9.0
    L.new(tc.outputs['Generated'], nz.inputs['Vector'])
    L.new(tc.outputs['Generated'], sep.inputs[0])
    N.remove(nz2)
    ram.color_ramp.elements[0].position, ram.color_ramp.elements[1].position = .44, .72
    L.new(nz.outputs[0], ram.inputs[0])
    ax = 2                                                                              # up, in the model's own box
    L.new(sep.outputs[ax], mr.inputs[0])
    for i, v in ((1, .74), (2, .84), (3, 1.0), (4, 0.0)):
        mr.inputs[i].default_value = v
    mu.operation = 'MULTIPLY'
    L.new(ram.outputs[0], mu.inputs[0])
    L.new(mr.outputs[0], mu.inputs[1])
    m2 = N.new('ShaderNodeMath')
    m2.operation = 'MULTIPLY'
    m2.inputs[1].default_value = .62
    L.new(mu.outputs[0], m2.inputs[0])
    mx.data_type = 'RGBA'
    L.new(m2.outputs[0], mx.inputs[0])
    L.new(src, mx.inputs[6])
    mx.inputs[7].default_value = ak.lin('#b7a47e')
    L.new(mx.outputs[2], p.inputs['Base Color'])


def loose_hair(ch, coll):
    """A few strands that have come free."""
    from mathutils.bvhtree import BVHTree
    rig = ch['rig']
    arm, mesh = rig.arm, rig.mesh
    M = arm.matrix_world.inverted() @ mesh.matrix_world
    me = mesh.data
    src = me.shape_keys.key_blocks['Basis'].data if me.shape_keys else me.vertices
    bvh = BVHTree.FromPolygons([M @ v.co for v in src], [tuple(p.vertices) for p in me.polygons])
    import faces
    e = faces.MARKS['heroine']['eyes']
    a, b = Vector(e[0]['c']), Vector(e[1]['c'])
    es, mid = (a - b).length, (a + b) / 2
    c = mid + Vector((0, es * 1.5, es * .55))                                           # the middle of her head
    r = np.random.default_rng(12)
    parts = []
    for i in range(15):
        if i < 7:                                                                       # by her temples and brow
            sx = 1 if i % 2 else -1
            d = Vector((sx * r.uniform(.45, .85), -r.uniform(.5, .8), r.uniform(.55, .85)))
            fall, L_ = Vector((sx * .25, -.25, -1)), es * r.uniform(1.1, 1.9)
        else:
            an = r.uniform(.15, math.pi - .15)
            d = Vector((math.cos(an), math.sin(an) * .8, r.uniform(-.1, .95)))
            fall, L_ = Vector((d.x * .35, d.y * .4, -1.0)), es * r.uniform(.6, 1.2)
        d.normalize()
        hit = bvh.ray_cast(c + d * es * 6, -d, es * 7)
        if hit[0] is None:
            continue
        p0, n = hit[0] - d * es * .05, d
        out = (n + Vector(r.uniform(-.3, .3, 3))).normalized()
        q = [p0 + out * L_ * .30 * math.sin(u * 2.2) + fall.normalized() * L_ * u * u * .85 + Vector((math.sin(u * 5 + i) * es * .04, 0, 0)) for u in (0, .25, .5, .75, 1)]
        w = es * .017
        parts.append(ak.tube(q, [w, w * .95, w * .8, w * .55, w * .15], ring=5, per=5))
    m = mat_metal('LooseHair', '#1c1a22', .5, 0.0)
    ob = OV.part_obj('LooseHair', coll, ak.merge_parts(*parts), m)
    bone = arm.data.bones['mixamorig:Head']
    ob.parent, ob.parent_type, ob.parent_bone = arm, 'BONE', bone.name
    ob.matrix_parent_inverse = Matrix.Identity(4)
    ob.matrix_basis = (bone.matrix_local @ Matrix.Translation((0, bone.length, 0))).inverted()
    return ob


def build(coll, O, cr, seat, along):
    P = dict(wall=wall(coll, O, cr['M']), ledge=ledge(coll, O, seat, along))
    P['dev'], P['led'], P['bracket'] = device(coll)
    P['bracket'].location = O + SENSOR
    P['paper'] = contract(coll)
    l = bpy.data.lights.new('DeviceGlow', 'POINT')
    l.color, l.energy, l.shadow_soft_size, l.volume_factor, l.use_shadow = ak.lin('#a24bff')[:3], 0.0, .01, 0.0, False
    P['glow'] = bpy.data.objects.new('DeviceGlow', l)
    coll.objects.link(P['glow'])
    m = CR.mat_emit('SecondLight', '#a24bff', 0.0)
    P['second_e'] = next(n for n in m.node_tree.nodes if n.type == 'EMISSION').inputs['Strength']
    P['second'] = OV.part_obj('SecondLight', coll, ak.uv_sphere(V(0, 0, 0), (.075, .075, .075), segs=12, rings=8), m)
    return P
