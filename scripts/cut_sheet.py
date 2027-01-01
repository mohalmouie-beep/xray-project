"""What the cut surfaces will look like, read from the exported files: MRI, CT, Anatomy in the same three planes -> previews/cuts.png"""
import gzip, json, numpy as np, pathlib
from PIL import Image, ImageDraw
R = pathlib.Path(__file__).resolve().parent.parent; I = json.load(open(R / "public/volumes/volumes.json")); P = json.load(open(R / "public/parts.json"))["parts"]; n = I["size"]; o = np.array(I["first_voxel_centre_mm"]); h = .75
V = {k: np.frombuffer(gzip.decompress((R / "public/volumes" / v["file"]).read_bytes()), "<u2" if v["type"] == "uint16" else np.uint8).reshape(n[::-1]) for k, v in I["volumes"].items()}
lut = np.zeros((65536, 3), np.uint8); lut[65534] = (158, 112, 96)
for p in P: lut[p["index"]] = [int(p["colour"][i:i + 2], 16) for i in (1, 3, 5)]
ix = lambda a, mm: int(round((mm - o[a]) / h))
# viewed from the front / from below (radiology: patient's left on the viewer's right) / from the left side
cuts = [("Coronal through the eyes", lambda v: v[ix(2, 80), ::-1, :]), ("Coronal, middle", lambda v: v[ix(2, 12), ::-1, :]), ("Axial, eye level", lambda v: v[::-1, ix(1, -2), :]), ("Sagittal, near midline", lambda v: v[::-1, ::-1, ix(0, 3)].T)]
rows = [("MRI: Additional Head Images", "mri_t2"), ("CT option A: Visible Human Male", "ct_vhm"), ("CT option B: same head as the MRI", "ct_ratiu"), ("Anatomy (from the 3D model)", "labels")]
K = 1.6; W = [int(f(V["ct_vhm"]).shape[1] * K) for _, f in cuts]; H = int(n[1] * K) + 8; S = Image.new("RGB", (sum(W) + 40, len(rows) * (H + 34) + 30), (12, 15, 20)); d = ImageDraw.Draw(S)
for r, (t, k) in enumerate(rows):
    y = 30 + r * (H + 34); d.text((8, y + 4), t, fill="white", font_size=22); x = 0
    for (c, f), w in zip(cuts, W):
        a = f(V[k]); im = Image.fromarray(lut[a] if k == "labels" else np.clip((a.astype(float) - (70 if k.startswith("ct") else 0)) * (255 / 150 if k.startswith("ct") else 1.15), 0, 255).astype(np.uint8)).convert("RGB").resize((w, int(a.shape[0] * K)), 0 if k == "labels" else 1); S.paste(im, (x, y + 34))
        if r == 0: d.text((x + 8, 4), c, fill=(150, 180, 220), font_size=18)
        if "Sag" not in c: d.text((x + 6, y + 40), "R", fill="yellow", font_size=18); d.text((x + w - 20, y + 40), "L", fill="yellow", font_size=18)
        x += w + 10
S.save(R / "previews/cuts.png"); print(S.size)
