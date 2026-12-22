"""Prepares the images the vault's skeletons carry, and traces the bones that glow.

  python tools/films.py [--sheet out.png]

Sources and licences: assets/xray/SOURCES.md. Reads the originals from the Rad-Lad Anatomy
Viewer's local imaging folder and the tibia/fibula simulator's DICOM (both beside this repo).
Writes assets/xray/*.jpg and assets/xray/films.json ({key: {w, h, bones: {name: [[x, y]..]}}}).
The X-ray and MRI outlines were traced by eye; the CT ones are the dataset's own masks.
"""
import glob
import json
import os
import sys
from pathlib import Path

import cv2
import nibabel as nib
import numpy as np
import pydicom
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "xray"
VIEW = ROOT.parent.parent / "Rad-Lad-Anatomy-Viewer" / "local" / "imaging"
LEG = ROOT.parent / "tibfib-mri-sim" / "src_dicom" / "DICOM" / "RT T1 VIBE SAG DIXON_IN"

PATELLA = [(228, 540), (195, 562), (160, 595), (125, 620), (103, 660), (112, 720), (130, 790), (165, 845), (205, 885),
           (232, 895), (255, 860), (285, 790), (298, 745), (275, 715), (250, 670), (240, 610), (238, 560)]
CALC = [(235, 1240), (240, 1190), (300, 1185), (350, 1180), (375, 1155), (400, 1105), (440, 1070), (480, 1055), (540, 1060),
        (590, 1045), (640, 1070), (700, 1090), (790, 1095), (812, 1160), (840, 1220), (845, 1290), (830, 1350), (790, 1410),
        (740, 1455), (685, 1480), (630, 1465), (590, 1430), (520, 1400), (440, 1375), (350, 1355), (270, 1330), (240, 1290)]
FEMUR = [(100, 0), (97, 60), (98, 140), (95, 200), (93, 240), (100, 268), (125, 292), (165, 310), (205, 313), (250, 305),
         (285, 290), (302, 262), (306, 240), (295, 215), (285, 200), (255, 190), (235, 175), (220, 140), (207, 90), (198, 40), (192, 0)]
TIBIA = [(128, 360), (140, 350), (175, 347), (200, 352), (212, 335), (235, 327), (260, 335), (295, 345), (305, 365), (300, 385),
         (280, 405), (265, 440), (258, 490), (253, 554), (158, 554), (155, 500), (145, 460), (130, 440), (128, 400)]


def save(films, key, im, bones):
    im.convert("RGB").save(OUT / f"{key}.jpg", quality=86)
    films[key] = {"w": im.width, "h": im.height, "bones": {k: [[round(x), round(y)] for x, y in p] for k, p in bones.items()}}


def film(films, key, case, box, width, bones):
    f = next(x for x in glob.glob(str(VIEW / case / "*")) if x.lower().endswith((".jpg", ".png", ".jpeg")))
    im = Image.open(f).convert("L").crop(box)
    k = width / im.width
    im = im.resize((width, round(im.height * k)), Image.LANCZOS)
    save(films, key, im, {n: [((x - box[0]) * k, (y - box[1]) * k) for x, y in p] for n, p in bones.items()})


def ct(films):
    d = VIEW / "shoulder-ct-ts-s0197"
    z, k = 173, 3
    v = np.asarray(nib.load(d / "ct.nii.gz").dataobj)[:, :, z].astype(float)
    lab = np.asarray(nib.load(d / "labels.nii.gz").dataobj)[:, :, z].astype(int)
    v, lab = v[::-1, ::-1].T, lab[::-1, ::-1].T                      # radiological: patient's right on the left, spine down
    y0, y1 = 4, 160
    s = np.clip((v + 200) / 1000, 0, 1)[y0:y1] ** .85 * 255
    im = cv2.resize(s.astype(np.uint8), None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)
    bones = {}
    for name, val in (("sternum", 7), ("scapula", 4)):
        m = cv2.resize((lab[y0:y1] == val).astype(np.float32), None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)
        m = (cv2.GaussianBlur(m, (0, 0), 2) > .4).astype(np.uint8)
        c = max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)
        bones[name] = cv2.approxPolyDP(c, 1.2, True)[:, 0].tolist()
    save(films, "chest_ct", Image.fromarray(im), bones)


def mri(films):
    ds = [pydicom.dcmread(f) for f in glob.glob(str(LEG / "**" / "*"), recursive=True) if os.path.isfile(f)]
    ds.sort(key=lambda d: float(d.ImagePositionPatient[0]))
    c = ds[64].pixel_array[375:515, 150:250].astype(float)
    c = np.clip(c / np.percentile(c, 98.5), 0, 1) * 255
    im = Image.fromarray(c.astype(np.uint8)).resize((600, 840), Image.BICUBIC)
    k = 600 / 396
    save(films, "knee_mri", im, {n: [(x * k, y * k) for x, y in p] for n, p in (("femur", FEMUR), ("tibia", TIBIA))})


def main():
    films = {}
    film(films, "knee_lat", "knee-xr-lateral-r1", (30, 230, 980, 1580), 483, {"patella": PATELLA})
    film(films, "ankle_lat", "ankle-xr-lateral-l1", (0, 350, 932, 1678), 483, {"calcaneus": CALC})
    ct(films)
    mri(films)
    (OUT / "films.json").write_text(json.dumps(films, separators=(",", ":")))
    print({k: (f["w"], f["h"], (OUT / f"{k}.jpg").stat().st_size // 1024) for k, f in films.items()})
    if "--sheet" in sys.argv:
        o, x = Image.new("RGB", (1900, 560)), 0
        for k, f in films.items():
            im = Image.open(OUT / f"{k}.jpg")
            d = ImageDraw.Draw(im)
            for p in f["bones"].values():
                d.line([tuple(q) for q in p + p[:1]], fill=(255, 207, 58), width=3)
            im.thumbnail((640, 550))
            o.paste(im, (x, 0))
            x += im.width + 10
        o.save(sys.argv[sys.argv.index("--sheet") + 1])


if __name__ == "__main__":
    main()
