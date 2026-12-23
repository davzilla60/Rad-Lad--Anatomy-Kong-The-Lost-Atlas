"""Extra outlines on images the game already has, so the 1-10 boss fight can ask several bones on one image.

  python tools/fossil/fight_bones.py [sheet.png]      adds them to assets/xray/films.json (and draws a check sheet)

The carpals come from the closer crop of the same X-ray (ff_hd_lunate), carried over by matching the two crops; the
rest were placed by eye on enlargements (grid.py), in each image's own pixels.
"""
import json, sys
import numpy as np
from PIL import Image, ImageDraw

X = 'assets/xray/'
F = json.load(open(X + 'films.json'))


def match(big, small):
    """scale and offset that carry points on `small` (a closer crop) to `big`."""
    a = np.asarray(Image.open(X + big + '.jpg').convert('L'), float)
    im = Image.open(X + small + '.jpg').convert('L')
    best = (-9,)
    for st, ks in ((3, np.arange(.55, .98, .01)), (1, None)):
        if ks is None:
            ks = np.arange(best[1] - .012, best[1] + .012, .002)
        A = a[::st, ::st]
        for k in ks:
            t = np.asarray(im.resize((round(im.width * k / st), round(im.height * k / st)), Image.LANCZOS), float)
            h, w = t.shape
            H, W = A.shape
            if h > H or w > W:
                continue
            t = t - t.mean()
            fs = (H, W)
            cc = np.fft.irfft2(np.fft.rfft2(A, fs) * np.conj(np.fft.rfft2(t, fs)), fs)[:H - h + 1, :W - w + 1]
            I = np.pad(A, ((1, 0), (1, 0))).cumsum(0).cumsum(1)
            I2 = np.pad(A * A, ((1, 0), (1, 0))).cumsum(0).cumsum(1)
            box = lambda I: I[h:, w:] - I[:-h, w:] - I[h:, :-w] + I[:-h, :-w]
            sd = np.sqrt(np.maximum(box(I2) - box(I) ** 2 / (h * w), 1) * (t * t).sum())
            r = cc / sd
            i = np.unravel_index(r.argmax(), r.shape)
            if r[i] > best[0]:
                best = (r[i], k, i[1] * st, i[0] * st)
    print('match', big, small, 'r %.3f scale %.3f at %d,%d' % best)
    assert best[0] > .9
    return best[1:]


def add(film, bone, pts):
    F[film]['bones'][bone] = [[round(x), round(y)] for x, y in pts]


k, ox, oy = match('ff_scaphoid', 'ff_hd_lunate')
for b in ('lunate', 'capitate', 'hamate', 'pisiform', 'triquetrum'):
    P = F['ff_hd_' + b]['bones']['hd_' + b]
    r = P if not isinstance(P[0][0], list) else max(P, key=len)
    add('ff_scaphoid', b, [(x * k + ox, y * k + oy) for x, y in r])
add('ff_scaphoid', 'trapezium', [(366,196),(376,214),(387,230),(398,228),(420,232),(442,220),(444,202),(452,182),(438,172),(428,152),(418,142),(402,140),(390,146),(376,162),(366,178)])
add('ff_scaphoid', 'trapezoid', [(321,145),(340,139),(362,136),(384,139),(394,143),(380,156),(370,168),(364,182),(362,199),(350,196),(336,189),(322,184),(319,165)])
# right foot, oblique
add('ff_cuboid', 'medial_cuneiform', [(84,294),(100,284),(120,278),(140,277),(157,279),(154,300),(150,325),(145,350),(136,375),(126,388),(105,385),(88,384),(85,365),(85,335)])
add('ff_cuboid', 'navicular', [(88,393),(105,391),(125,392),(145,397),(165,402),(178,403),(180,425),(188,445),(200,460),(196,480),(190,497),(175,502),(160,489),(145,478),(125,470),(105,472),(90,480),(82,489),(70,480),(66,462),(69,440),(74,415),(85,405)])
add('ff_cuboid', 'lateral_cuneiform', [(208,350),(218,336),(230,338),(242,350),(259,357),(250,378),(241,405),(227,435),(217,458),(205,458),(192,440),(182,425),(180,405),(185,390),(198,378),(202,362)])
# pelvis
add('ff_ilium', 'sup_ramus', [(204,342),(210,331),(222,343),(238,355),(252,361),(264,363),(264,389),(250,386),(238,379),(224,370),(207,359),(203,352)])
add('ff_ilium', 'ischium', [(165,353),(185,350),(200,357),(206,375),(214,390),(222,398),(238,398),(237,412),(228,424),(210,423),(192,412),(178,396),(169,378)])
add('ff_ilium', 'lesser_troch', [(109,400),(118,406),(122,418),(120,432),(110,441),(102,446),(98,430),(101,412),(105,402)])
add('ff_ilium', 'fem_neck', [(92,307),(110,298),(130,306),(148,318),(158,335),(160,347),(145,350),(130,354),(118,364),(98,345),(78,321),(86,315)])
# left elbow, AP
add('ff_radius', 'med_epicondyle', [(18,62),(22,42),(38,26),(60,16),(80,20),(92,50),(87,85),(79,121),(70,118),(50,112),(30,98),(20,80)])
add('ff_radius', 'lat_epicondyle', [(290,88),(306,95),(312,120),(316,145),(312,160),(302,163),(287,154),(278,130),(281,105)])
add('ff_radius', 'capitulum', [(190,152),(230,150),(270,157),(298,166),(290,190),(270,210),(255,215),(235,208),(215,196),(200,190),(189,184)])
add('ff_radius', 'radial_head', [(190,217),(198,211),(215,217),(235,227),(258,231),(278,231),(284,243),(283,256),(268,269),(245,270),(215,268),(192,266),(184,254),(187,240)])
# head and neck, midline CT
add('ff_occipital', 'atlas_arch', [(262,428),(265,420),(272,417),(288,420),(286,430),(281,440),(278,450),(273,441),(266,437)])
add('ff_occipital', 'dens', [(293,423),(299,430),(308,434),(307,445),(307,457),(283,457),(283,440),(288,430)])
add('ff_occipital', 'clivus', [(262,348),(268,357),(270,370),(277,380),(287,388),(293,400),(295,409),(290,409),(282,399),(270,397),(258,389),(245,381),(240,378),(245,368),(252,360)])
# lumbar vertebra CT (its body and laminae are there already, on two copies of the same slice)
add('ff_sp_body', 'lamina_', [])
F['ff_sp_body']['bones'].pop('lamina_')
F['ff_sp_body']['bones']['sp_lamina'] = F['ff_sp_lamina']['bones']['sp_lamina']
add('ff_sp_body', 'sp_spinous', [(297,440),(306,434),(316,440),(320,460),(321,490),(324,523),(299,523),(300,490),(299,460)])
json.dump(F, open(X + 'films.json', 'w'), separators=(',', ':'))

if len(sys.argv) > 1:
    sets = [('ff_scaphoid', 1.5, (60, 40, 480, 360)), ('ff_cuboid', 1.6, (40, 240, 420, 575)), ('ff_ilium', 1.7, (0, 230, 330, 452)),
            ('ff_radius', 1.4, (0, 0, 330, 300)), ('ff_occipital', 1.7, (90, 330, 420, 580)), ('ff_sp_body', 1, (0, 0, 580, 524))]
    ims = []
    for f, z, b in sets:
        im = Image.open(X + f + '.jpg').convert('RGB').crop(b)
        im = im.resize((int(im.width * z), int(im.height * z)), Image.LANCZOS)
        d = ImageDraw.Draw(im)
        for i, (n, P) in enumerate(F[f]['bones'].items()):
            c = ['#ff5050', '#50ff70', '#50a0ff', '#ffe040', '#ff60ff', '#40ffff', '#ffa040', '#ffffff'][i % 8]
            for r in (P if isinstance(P[0][0], list) else [P]):
                q = [((x - b[0]) * z, (y - b[1]) * z) for x, y in r]
                d.line(q + q[:1], fill=c, width=2)
            d.text((sum(p[0] for p in q) / len(q) - 20, sum(p[1] for p in q) / len(q)), n, fill=c)
        ims.append(im)
    W = Image.new('RGB', (max(ims[i].width + ims[i + 1].width for i in (0, 2, 4)), sum(max(ims[i].height, ims[i + 1].height) for i in (0, 2, 4))))
    y = 0
    for i in (0, 2, 4):
        W.paste(ims[i], (0, y)); W.paste(ims[i + 1], (ims[i].width, y)); y += max(ims[i].height, ims[i + 1].height)
    W.save(sys.argv[1])
