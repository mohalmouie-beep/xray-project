"""Raw head slices -> work/*.nii.gz volumes in scanner mm (ITK LPS).
Ratiu CT/T2 from DICOM; VHM CT from PNG + GE header geometry (0.527344 mm, 1 mm slices; 0.78125 mm from the slice where the field of view changes)."""
import glob, gzip, io, pathlib, sys
import numpy as np, pydicom, SimpleITK as sitk
from PIL import Image
R = pathlib.Path(__file__).resolve().parent.parent; W = R / "work"; W.mkdir(exist_ok=True)
def ratiu(name):
    S = []
    for p in glob.glob(str(R / f"raw/{name}/*.gz")):
        d = pydicom.dcmread(io.BytesIO(gzip.open(p).read()), force=True); S.append(d)
    o = np.array([float(x) for x in S[0].ImageOrientationPatient]); n = np.cross(o[:3], o[3:])
    S.sort(key=lambda d: np.dot(n, [float(x) for x in d.ImagePositionPatient]))
    P = np.array([[float(x) for x in d.ImagePositionPatient] for d in S]); dz = np.diff(P @ n)
    print(name, len(S), "dz min/max", dz.min(), dz.max())
    a = np.stack([d.pixel_array.astype(np.float32) * float(getattr(d, "RescaleSlope", 1)) + float(getattr(d, "RescaleIntercept", 0)) for d in S])
    step = float(np.median(dz)); z = (P - P[0]) @ n
    if dz.max() - dz.min() > 0.02:   # CT: last 12 slices (crown) are a second series with a 1-1.5 mm step; interpolate linearly
        print("  uneven at", [(round(float(z[i]), 2), round(float(dz[i]), 2)) for i in np.where(abs(dz - step) > 0.02)[0]])
        zi = np.arange(0, z[-1] + 1e-3, step); k = np.clip(np.searchsorted(z, zi, side="right") - 1, 0, len(z) - 2)
        f = ((zi - z[k]) / (z[k + 1] - z[k])).astype(np.float32)[:, None, None]; a = a[k] * (1 - f) + a[k + 1] * f
    im = sitk.GetImageFromArray(a); px = [float(x) for x in S[0].PixelSpacing]
    im.SetSpacing([px[1], px[0], step]); im.SetOrigin(P[0].tolist())
    im.SetDirection(np.column_stack([o[:3], o[3:], n]).ravel().tolist()); return im
def vhm():
    fs = sorted(glob.glob(str(R / "raw/vhm_ct/*.png")))[::-1]   # inferior -> superior
    sl = []
    for p in fs:
        i = int(pathlib.Path(p).stem)
        if i > 1237: continue   # field of view changes here; the head ends above it
        sl.append((-20 - (i - 1006), np.array(Image.open(p)).astype(np.float32) - 1024))
    print("vhm", len(sl), sl[0][0], sl[-1][0]); im = sitk.GetImageFromArray(np.stack([a for _, a in sl]))
    im.SetSpacing([0.527344, 0.527344, 1.0]); im.SetOrigin([-135, -165, sl[0][0]]); return im
for n, f in (("ratiu_ct", lambda: ratiu("ratiu_ct")), ("ratiu_t2", lambda: ratiu("ratiu_t2")), ("vhm_ct", vhm)):
    im = f(); a = sitk.GetArrayViewFromImage(im); print(n, im.GetSize(), [round(s, 3) for s in im.GetSpacing()], "pct", np.percentile(a[::8, ::4, ::4], [1, 25, 50, 75, 99]))
    sitk.WriteImage(sitk.Cast(im, sitk.sitkInt16), str(W / f"{n}.nii.gz"), True, 1)
