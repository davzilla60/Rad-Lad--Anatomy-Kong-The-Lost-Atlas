# Fossil Falls image prep (1-1 to 1-3)

Working scripts behind `assets/xray/ff_*.jpg` and their outlines, kept for reference; they were run in a scratch folder and are not part of the build.

- `crop.py`: crops of the Commons X-rays. `vol.py`, `vol2.py`, `hip.py`, `tv.py`: CT slices (TotalSegmentator). `ls.py`, `mr.py`: MRI slices (SPIDER case 100, UM leg).
- `trace.py`: hand-placed anchors, snapped to the bone edge. `trace.json`: its result, in crop pixels.
- Export: each crop was shrunk to at most 580 px and saved as JPEG (quality 80), small spurs were removed, and the scapula, occipital and dens outlines were then corrected by hand. `assets/xray/films.json` holds the final outlines: edit that, not these.

Sources and licences: `assets/xray/SOURCES.md`.

For 1-4 to 1-6: `cut3.py` and `cut4.py` cut the slices and trace the outlines, `fin3.py` writes the images and adds them to `films.json`. They were run from a working folder, so check the paths at the top first. `cut5.py`, `cut6.py` and `fin4.py` made the ten later replacements, when every question was changed to a bone.

For 1-7: `dent.py` crops the OPGs, cuts the cone beam CT slices and holds the hand-placed outlines (run with `w` to write the images and `films.json`). It expects the originals in `imaging/` and the scan and its labels as `ct.npy` and `lb.npy`.

For 1-8: `pelvis3d.py` turns the CT masks (TotalSegmentator case s0971, saved as `v_s0971.npz`) into shaded 3D views, `pelvis.py` crops the X-rays, cuts the slices and holds the outlines, and `pelvis_back.py` makes the grey relief pictures (`assets/sprites/pvb_*.png`) that the game colours in for the background.

For 1-9: `femur3d.py` turns the femur mask of HFValid subject Pat001 (`vol.npy`, `seg.npy`) into a smooth shaded surface, `femur_views.py` renders the front and back views and the slices, and `femur.py` crops the X-rays, holds the outlines and makes the bridge pictures `assets/sprites/fmb_*.png` (run `femur.py w` to write).

For 1-10: `foramen/` holds the scripts. `ct.py` and `cuts.py` cut the scan slices. `view.py`, `turn.py` and `wall.py` run in Blender on the Z-Anatomy models (`q.py` sets the nine views; `enc.py`, `enc2.py` and `ica.py` find where each nerve or artery goes through the bone). `pack.py` and `pack2.py` hold the scan outlines and write `assets/foramen/`, `assets/xray/ff_fo_*.jpg`, `films.json` and the walls `assets/sprites/fow_*.png`. They were run from a working folder, so check the paths first.
