"""Axial slices of the CTs, turned the way a radiographer reads them. TotalSegmentator v2.0.1 (CC BY 4.0), local copy."""
import nibabel as nib, numpy as np
from PIL import Image
D = "D:/Prometheus/Segmenters/Patient 1/Totalsegmentator_dataset_v201/%s/ct.nii.gz"; _c = {}
def vol(s):
    if s not in _c: _c[s] = np.asarray(nib.load(D % s).dataobj)          # axes R, A, S, 1.5 mm
    return _c[s]
def cut(s, i, w=1200, win=(-110, 190)):
    a = vol(s)[:, :, i].astype(np.float32); a = np.clip((a - win[0]) / (win[1] - win[0]), 0, 1).T[::-1, ::-1]; q = w / a.shape[1]
    return Image.fromarray((a * 255).astype('uint8')).resize((w, round(a.shape[0] * q)), Image.LANCZOS)
