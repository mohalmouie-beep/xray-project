"""Aligned scans and the tissue map -> public/volumes/*.bin.gz + volumes.json, in the viewer's model space (x = body's left, y = up, z = front).
Voxel order: x fastest, then y, then z (WebGL 3D texture order). usage: export_volumes.py <ct_vhm|ct_ratiu|mri_t2|labels> ... then 'index'"""
import gzip, json, sys, numpy as np, SimpleITK as sitk
from scipy import ndimage as ni
from bp3d import R
H = .75; J = json.load(open(R / "data/parts.json")); O = np.array(J["origin_bp3d_mm"]["head"]); LO = np.array([-92., -214., 1392.]); HI = np.array([92., 34., 1652.]); N = np.round((HI - LO) / H).astype(int); D = R / "public/volumes"; D.mkdir(parents=True, exist_ok=True)
SRC = dict(ct_vhm=("vhm_ct", "vhm_ct_to_model", "CT", "Visible Human Male"), ct_ratiu=("ratiu_ct", "ratiu_ct_to_model", "CT", "Additional Head Images (P. Ratiu)"), mri_t2=("ratiu_t2", "ratiu_t2_to_model", "MRI T2", "Additional Head Images (P. Ratiu)"))
HU = ([-1000, -200, 200, 2000], [0, 40, 150, 255])
def view(a): return np.transpose(a, (0, 2, 1))[:, :, ::-1]      # bp[x,y,z] -> view[x, y=z_bp, z=-y_bp]; a rotation, not a mirror
def save(n, a): (D / f"{n}.bin.gz").write_bytes(gzip.compress(np.ascontiguousarray(np.transpose(view(a), (2, 1, 0))).tobytes(), 9, mtime=0))
def warp(src, tfm):
    ref = sitk.Image([int(x) for x in N], sitk.sitkFloat32); ref.SetOrigin(LO.tolist()); ref.SetSpacing([H] * 3); im = sitk.ReadImage(str(R / f"work/{src}.nii.gz"), sitk.sitkFloat32)
    return np.transpose(sitk.GetArrayFromImage(sitk.Resample(im, ref, sitk.ReadTransform(str(R / f"work/{tfm}.tfm")), sitk.sitkLinear, float(-1000 if "ct" in src else 0))), (2, 1, 0))
for n in sys.argv[1:]:
    if n == "labels":
        L = np.load(R / f"work/labels_{H:g}.npz")["L"]; assert tuple(L.shape) == tuple(N); save(n, L.astype("<u2"))
    elif n in SRC:
        a = warp(*SRC[n][:2])
        if n.startswith("ct"):   # remove table, straps and markers outside the head: keep the largest body
            m = ni.binary_opening(a > -250, iterations=2); l, _ = ni.label(m); m = l == 1 + np.argmax(np.bincount(l.ravel())[1:]); m = ni.binary_dilation(m, iterations=3)
            for z in range(m.shape[2]): m[:, :, z] = ni.binary_fill_holes(m[:, :, z])
            a = np.where(m, a, -1000); b = np.interp(a, *HU)
        else: b = np.clip(a / np.percentile(a[a > 40], 99.3), 0, 1) ** .8 * 255
        save(n, b.round().astype(np.uint8))
    elif n == "index":
        f = lambda s: round(float(s), 3); vmin = [f(LO[0] - O[0]), f(LO[2] - O[2]), f(-(LO[1] + (N[1] - 1) * H) + O[1])]
        json.dump(dict(size=[int(N[0]), int(N[2]), int(N[1])], voxel_mm=H, first_voxel_centre_mm=vmin, space="same as the head models: x = body's left, y = up, z = front",
            volumes={k: dict(file=f"{k}.bin.gz", type="uint8", label="Reference scan: " + v[2], source=v[3], credit="Courtesy of the U.S. National Library of Medicine", **(dict(hu_knots=HU) if k.startswith("ct") else {})) for k, v in SRC.items()} | dict(labels=dict(file="labels.bin.gz", type="uint16", label="Anatomy", outside=65535, soft_tissue=65534, values="index into parts.json"))), open(D / "volumes.json", "w"), indent=1)
    print(n, "done")
