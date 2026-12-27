"""Slices of the shoulder MRIs, turned the way a radiographer reads them. TotalSegmentator MRI v3.0.0 (CC BY 4.0), local copy."""
import nibabel as nib, numpy as np
from PIL import Image, ImageDraw
D = r"D:/Prometheus/Segmenters/Patient 2/TotalsegmentatorMRI_dataset_v300/Totalsegmentator_dataset_v300/%s/mri.nii.gz"
_c = {}
def vol(s):
    if s not in _c:
        n = nib.load(D % s); d = np.asarray(n.dataobj).astype(np.float32); _c[s] = (d, n.header.get_zooms())   # axes R, A, S
    return _c[s]
def cut(s, k, i, w=700):
    """k 0 sagittal (front of the body on the left), 1 coronal (patient's right on the left), 2 axial (front at the top, patient's right on the left)"""
    d, z = vol(s); a = np.take(d, i, axis=k); lo, hi = np.percentile(d, [1, 99.6]); a = np.clip((a - lo) / (hi - lo), 0, 1) ** .85
    o = [q for q in range(3) if q != k]; a = a.T[::-1, ::-1]                       # +R and +A both go to the left, up is up
    q = w / max(a.shape[1] * z[o[0]], a.shape[0] * z[o[1]])
    return Image.fromarray((a * 255).astype("uint8")).resize((round(a.shape[1] * z[o[0]] * q), round(a.shape[0] * z[o[1]] * q)), Image.LANCZOS)
def sheet(s, k, idx, f, cols=4, w=480):
    r = -(-len(idx) // cols); c = Image.new("L", (cols * w, r * w))
    for n, i in enumerate(idx):
        im = cut(s, k, i, w); ImageDraw.Draw(im).text((4, 4), f"{s} {i}", fill=255); c.paste(im, (n % cols * w, n // cols * w))
    c.save(f)
