"""What the exported hand scan looks like, with the model's bone and skin outlines, and the Anatomy look beside it -> previews/align_hand_mri.png"""
import gzip, json, numpy as np, pathlib
from PIL import Image, ImageDraw
from scipy import ndimage as ni
R = pathlib.Path(__file__).resolve().parent.parent; I = json.load(open(R / "public/volumes/volumes.json"))["hand"]; P = json.load(open(R / "public/parts.json"))["parts"]; n = I["size"]; o = np.array(I["first_voxel_centre_mm"]); h = I["voxel_mm"]
V = {k: np.transpose(np.frombuffer(gzip.decompress((R / "public/volumes" / v["file"]).read_bytes()), "<u2" if v["type"] == "uint16" else np.uint8).reshape(n[::-1]), (2, 1, 0)) for k, v in I["volumes"].items()}; L, M = V["labels_hand"], V["mri_hand"]
lut = np.zeros((65536, 3), np.uint8); lut[65534] = (158, 112, 96); bone = np.zeros(65536, bool)
for p in P: lut[p["index"]] = [int(p["colour"][i:i + 2], 16) for i in (1, 3, 5)]; bone[p["index"]] = p["tissue"] == "bone" and p["region"] == "hand_right"
ix = lambda a, mm: int(round((mm - o[a]) / h)); K = 2
cuts = [("Through the palm", lambda v: v[:, ::-1, ix(2, 9)].T), ("Further forward", lambda v: v[:, ::-1, ix(2, 22)].T), ("Fingers", lambda v: v[:, ::-1, ix(2, 38)].T), ("Along the middle finger", lambda v: v[ix(0, -12), ::-1, :]), ("Across the palm (from below)", lambda v: v[:, ix(1, -42), ::-1].T)]
W = [f(M).shape[1] * K + 8 for _, f in cuts]; HH = n[1] * K + 34; S = Image.new("RGB", (sum(W), HH * 3), (12, 15, 20)); d = ImageDraw.Draw(S); x = 0
for (t, f), w in zip(cuts, W):
    g, l = f(M), f(L); big = lambda a, r=0: np.asarray(Image.fromarray(a).resize((a.shape[1] * K, a.shape[0] * K), r)); im = np.stack([big(np.ascontiguousarray(g), 1)] * 3, -1); ov = im.copy()
    for m, c in ((l != 65535, (110, 170, 255)), (bone[l], (255, 180, 50))): q = big(ni.gaussian_filter(m.astype(np.float32), .5), 1) > .5; ov[q & ~ni.binary_erosion(q)] = c
    for r, a in enumerate((im, ov, big(lut[l]))): S.paste(Image.fromarray(a), (x, r * HH + 32)); d.text((x + 6, r * HH + 6), t if r == 0 else ("model outlines: bone orange, skin blue" if r == 1 else "Anatomy look") if x == 0 else "", fill="white", font_size=19)
    x += w
S.save(R / "previews/align_hand_mri.png"); print(S.size)
