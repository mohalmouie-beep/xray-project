"""Overlay model outlines on the fitted scan (3 planes) and measure landmark errors on bone.
usage: check_alignment.py <ct name> [--mri work/file.nii.gz name]  -> previews/align_<name>.png, work/<name>_landmarks.json"""
import json, sys, numpy as np, SimpleITK as sitk
from scipy import ndimage as ni
from PIL import Image, ImageDraw
from bp3d import R
sitk.ProcessObject.SetGlobalDefaultNumberOfThreads(2)
name = sys.argv[1]; d = np.load(R / "work/labels_1.npz"); L = d["L"]; lo = d["lo"]; P = json.load(open(R / "data/parts.json"))["parts"]
def sel(f): m = np.zeros(65536, bool); m[[p["index"] for p in P if f(p)]] = True; return m[L]
skull = sel(lambda p: p["group"] in ("Skull",) and "hyoid" not in p["name"].lower() and "mandible" not in p["name"].lower()); jaw = sel(lambda p: p["name"].lower() == "mandible"); teeth = sel(lambda p: p["tissue"] == "tooth"); eyes = sel(lambda p: p["group"] == "Eyeball"); brain = sel(lambda p: p["system"] == "brain"); skin = L != 65535
ref = sitk.Image([int(x) for x in L.shape], sitk.sitkFloat32); ref.SetOrigin(lo.tolist())
def warp(path, tfm, bg): return np.transpose(sitk.GetArrayFromImage(sitk.Resample(sitk.ReadImage(str(path), sitk.sitkFloat32), ref, sitk.ReadTransform(str(tfm)), sitk.sitkLinear, bg)), (2, 1, 0))
def lm(bone, hd):
    """extreme points of the skull surface in head-relative boxes; bone = bool volume in model space"""
    x, y, z = np.meshgrid(*[lo[i] + np.arange(L.shape[i]) for i in range(3)], indexing="ij", sparse=True); o = {}
    def ext(box, ax, sg):
        m = bone & (x > box[0]) & (x < box[1]) & (y > box[2]) & (y < box[3]) & (z > box[4]) & (z < box[5]); q = np.argwhere(m)
        if len(q) < 5: return None
        v = q[:, ax] * sg; t = q[v >= v.max() - 1]; return lo + t.mean(0)
    o["Top of skull"] = ext((-30, 30, -130, 0, 1590, 1652), 2, 1); o["Back of skull"] = ext((-25, 25, -20, 30, 1510, 1590), 1, 1); o["Forehead (glabella)"] = ext((-12, 12, -200, -140, 1528, 1560), 1, -1)
    o["Nasal bridge tip"] = ext((-9, 9, -205, -150, 1502, 1524), 1, -1)
    o["Left cheek arch"] = ext((45, 85, -150, -90, 1485, 1520), 0, 1); o["Right cheek arch"] = ext((-85, -45, -150, -90, 1485, 1520), 0, -1)
    o["Left skull side"] = ext((50, 90, -110, -40, 1545, 1600), 0, 1); o["Right skull side"] = ext((-90, -50, -110, -40, 1545, 1600), 0, -1)
    o["Left mastoid tip"] = ext((38, 65, -85, -50, 1462, 1500), 2, -1); o["Right mastoid tip"] = ext((-65, -38, -85, -50, 1462, 1500), 2, -1)
    o["Chin"] = ext((-15, 15, -195, -140, 1405, 1450), 1, -1); return o
def biggest(b): l, k = ni.label(b); return l == 1 + np.argmax(np.bincount(l.ravel())[1:]) if k else b
AX = {"Top of skull": 2, "Back of skull": 1, "Forehead (glabella)": 1, "Nasal bridge tip": 1, "Left cheek arch": 0, "Right cheek arch": 0, "Left skull side": 0, "Right skull side": 0, "Left mastoid tip": 2, "Right mastoid tip": 2, "Chin": 1}
if __name__ == "__main__":
    ct = warp(R / f"work/{name}.nii.gz", R / f"work/{name}_to_model.tfm", -1000); b = biggest(ct > 250) if name.startswith("vhm") else ct > 250
    b = ni.binary_opening(ct > 250) & ni.binary_dilation(skin, iterations=3); A, B = lm(skull | jaw, 0), lm(b, 0); rep = {}
    for k in A:
        if A[k] is None or B[k] is None: rep[k] = None; continue
        rep[k] = round(abs(float(A[k][AX[k]] - B[k][AX[k]])), 1)
    # surface distance: outer face of the braincase and face skeleton, both ways
    solid = lambda m: np.stack([ni.binary_fill_holes(m[:, :, i]) for i in range(m.shape[2])], 2); sa, sb = solid(ni.binary_closing(skull, iterations=3)), solid(ni.binary_closing(b, iterations=3)); e = lambda m: m & ~ni.binary_erosion(m); zc = slice(int(1480 - lo[2]), None)
    dd = ni.distance_transform_edt(~e(sb))[:, :, zc][e(sa)[:, :, zc]]; top = slice(int(1545 - lo[2]), None); dt = ni.distance_transform_edt(~e(sb))[:, :, top][e(sa)[:, :, top]]
    bs = ni.binary_closing(ct > -300, iterations=3); ds = ni.distance_transform_edt(~e(solid(bs)))[:, :, zc][e(solid(skin))[:, :, zc]]
    out = dict(landmarks_mm=rep, skull_surface_mm=dict(median=float(np.median(dd)), p95=float(np.percentile(dd, 95))), braincase_surface_mm=dict(median=float(np.median(dt)), p95=float(np.percentile(dt, 95))), skin_surface_mm=dict(median=float(np.median(ds)), p95=float(np.percentile(ds, 95)))); print(name, json.dumps(out, indent=1)); json.dump(out, open(R / f"work/{name}_landmarks.json", "w"))
    vols = [("CT", ct, -300, 1300)]
    if "--mri" in sys.argv: i = sys.argv.index("--mri"); mr = warp(R / sys.argv[i + 1], R / sys.argv[i + 2], 0); vols = [("MRI", mr, 0, float(np.percentile(mr[skin], 99)))]
    K = 3; cuts = [("axial, eye level", lambda v: v[:, :, int(1517 - lo[2])].T), ("axial, teeth", lambda v: v[:, :, int(1455 - lo[2])].T), ("coronal, eyes", lambda v: v[:, int(-150 - lo[1]), ::-1].T), ("coronal, middle", lambda v: v[:, int(-85 - lo[1]), ::-1].T), ("sagittal, midline", lambda v: v[int(-lo[0]), :, ::-1].T), ("sagittal, left eye", lambda v: v[int(30 - lo[0]), :, ::-1].T)]
    for tag, v, a0, a1 in vols:
        tiles = []
        for t, f in cuts:
            g = np.clip((f(v) - a0) / (a1 - a0), 0, 1); im = np.asarray(Image.fromarray((g * 255).astype("uint8")).resize((g.shape[1] * K, g.shape[0] * K), 1)); im = np.stack([im] * 3, -1).copy()
            for m, c in ((skin, (110, 170, 255)), (skull, (255, 190, 60)), (jaw | teeth, (255, 110, 90)), (eyes, (90, 230, 200)), (brain, (225, 120, 220))):
                if tag == "CT" and m is brain: continue
                q = np.asarray(Image.fromarray(ni.gaussian_filter(f(m).astype(np.float32), .6)).resize((im.shape[1], im.shape[0]), 1)) > .5; im[q & ~ni.binary_erosion(q)] = c
            tiles.append((t, im))
        W = max(i.shape[1] for _, i in tiles); H = max(i.shape[0] for _, i in tiles) + 34; S = Image.new("RGB", (W * 3, H * 2 + 34)); dr = ImageDraw.Draw(S)
        dr.text((8, 6), f"{tag} fitted to the 3D model. Outlines: skull orange, jaw and teeth red, eyes green, skin blue" + (", brain pink" if tag == "MRI" else ""), fill="white", font_size=22)
        for i, (t, im) in enumerate(tiles): x, y = i % 3 * W, 34 + i // 3 * H; dr.text((x + 8, y + 6), t, fill="white", font_size=20); S.paste(Image.fromarray(im), (x, y + 34))
        S.save(R / f"previews/align_{name}{'_mri' if tag == 'MRI' else ''}.png")
