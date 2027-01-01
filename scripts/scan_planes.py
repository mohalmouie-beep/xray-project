"""Three-plane comparison of the head scan candidates -> previews/scan_candidates_planes.png"""
import numpy as np, SimpleITK as sitk, pathlib
from PIL import Image, ImageDraw
R = pathlib.Path(__file__).resolve().parent.parent
rows = (("vhm_ct", "Visible Human Male CT (0.53 x 1 mm)", -200, 1400, (0, -35, -130)), ("ratiu_ct", "Ratiu head CT (0.49 x 0.5 mm)", None, None, (0, 72, -115)), ("ratiu_t2", "Ratiu head MRI T2 (0.47 x 1 mm)", 0, 1500, (-8, -15, 0)))
S = 620; im = Image.new("RGB", (S * 3, len(rows) * (S + 40)), "black"); dr = ImageDraw.Draw(im)
for j, (n, t, lo, hi, c) in enumerate(rows):
    v = sitk.ReadImage(str(R / f"work/{n}.nii.gz"))
    if n == "ratiu_ct":
        a = sitk.GetArrayViewFromImage(v)[::4, ::4, ::4].ravel(); h, e = np.histogram(a, 200, (-1190, 900)); print("ratiu ct histogram peaks", [(int(e[i]), int(h[i])) for i in range(1, 199) if h[i] > h[i - 1] and h[i] >= h[i + 1] and h[i] > 4000])
        lo, hi = -700, 1000
    if n == "ratiu_t2": c = v.TransformContinuousIndexToPhysicalPoint([256, 230, 120])
    N = 480; st = .5; h = N * st / 2
    for i, (nm, ax) in enumerate((("axial", ((1, 0, 0), (0, 1, 0))), ("coronal", ((1, 0, 0), (0, 0, -1))), ("sagittal", ((0, 1, 0), (0, 0, -1))))):
        u, w = map(np.array, ax); nn = np.cross(u, w); o = np.array(c) - u * h - w * h
        s = sitk.Resample(v, [N, N, 1], sitk.Transform(), sitk.sitkLinear, o.tolist(), [st, st, 1], np.column_stack([u, w, nn]).astype(float).ravel().tolist(), lo)
        g = (np.clip((sitk.GetArrayFromImage(s)[0].astype(float) - lo) / (hi - lo), 0, 1) * 255).astype("uint8")
        im.paste(Image.fromarray(g).resize((S, S)), (i * S, j * (S + 40) + 40)); dr.text((i * S + 8, j * (S + 40) + 6), (t + "  " if i == 0 else "") + nm, fill="white", font_size=24)
im.save(R / "previews/scan_candidates_planes.png")
