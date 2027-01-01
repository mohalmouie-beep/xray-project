"""Contact sheet of candidate head scan slices (raw/samples) -> previews/scan_candidates_head.png"""
import glob, pathlib, numpy as np, pydicom
from PIL import Image, ImageDraw
R = pathlib.Path(__file__).resolve().parent.parent; S = R / "raw/samples"
def dcm(p):
    d = pydicom.dcmread(p, force=True); return d.pixel_array.astype(float) * float(getattr(d, "RescaleSlope", 1)) + float(getattr(d, "RescaleIntercept", 0)), d
def win(a, lo, hi): return Image.fromarray((np.clip((a - lo) / (hi - lo), 0, 1) * 255).astype("uint8")).resize((340, 340))
rows = []
ct = [(p[-3:], *dcm(p)) for p in sorted(glob.glob(str(S / "ct/J.*")))]
t2 = [(p[-3:], *dcm(p)) for p in sorted(glob.glob(str(S / "t2/I.*")))]
for nm, L in (("CT", ct), ("T2", t2)):
    for n, a, d in L:
        print(nm, n, a.shape, a.min(), np.percentile(a, [50, 99]).round(), *(f"{k}={getattr(d, k, None)}" for k in ("PixelSpacing", "SliceThickness", "ImagePositionPatient", "ImageOrientationPatient", "PatientPosition", "Modality")))
rows.append(("Ratiu head CT (bone+soft window), 0.49 x 0.5 mm", [(n, win(a, -200, 1500)) for n, a, _ in ct]))
rows.append(("Ratiu head MRI T2, 0.47 x 1 mm, same head", [(n, win(a, 0, np.percentile(a, 99.5))) for n, a, _ in t2]))
fr = [(p[-8:-4], np.array(Image.open(p)).astype(float)) for p in sorted(glob.glob(str(S / "frozen/*.png")))]
for n, a in fr: print("VHM", n, a.min(), a.max(), np.percentile(a, [50, 99]))
rows.append(("Visible Human Male CT (frozen), 1 mm slices", [(n, win(a, np.percentile(a, 30), np.percentile(a, 99.7))) for n, a in fr]))
W = max(len(r[1]) for r in rows); im = Image.new("RGB", (W * 340, len(rows) * 372), "black"); dr = ImageDraw.Draw(im)
for j, (t, c) in enumerate(rows):
    dr.text((8, j * 372 + 6), t, fill="white", font_size=22)
    for i, (n, x) in enumerate(c): im.paste(x, (i * 340, j * 372 + 32)); dr.text((i * 340 + 6, j * 372 + 38), str(n), fill="yellow", font_size=18)
im.save(R / "previews/scan_candidates_head.png")
