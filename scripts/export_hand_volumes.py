"""Fitted hand MRI and hand tissue map -> public/volumes + the 'hand' entry of volumes.json. Run after 'export_volumes.py ... index'."""
import gzip, json, numpy as np
from voxelize_hand import H, LO, N, R
D = R / "public/volumes"; z = np.load(R / "work/hand_mri_fitted.npz"); L = np.load(R / "work/labels_hand.npz")["L"]; P = json.load(open(R / "data/parts.json"))["parts"]
def save(n, a): (D / f"{n}.bin.gz").write_bytes(gzip.compress(np.ascontiguousarray(np.transpose(a, (2, 1, 0))).tobytes(), 9, mtime=0))
k = np.clip(z["k"] * 2 - .5, 0, 1); save("mri_hand", (np.clip(z["v"] / 620, 0, 1) ** .8 * 255 * k).round().astype(np.uint8)); save("labels_hand", L.astype("<u2"))   # gel removed, nothing painted in
name = {p["name"]: p["index"] for p in P if p["region"] == "hand_left"}; to_left = {}; miss = []
for p in P:
    if p["region"] == "hand_right": q = p["name"].replace("Right ", "Left ").replace("right ", "left ").replace("Right", "Left"); (to_left.__setitem__(p["index"], name[q]) if q in name else miss.append(p["name"]))
print("no left partner:", miss); V = json.load(open(D / "volumes.json"))
V["hand"] = dict(size=N.tolist(), voxel_mm=H, first_voxel_centre_mm=LO.round(3).tolist(), space="same as the hand_right model. For hand_left use the same data with x mirrored: the scan is a right hand, and the source mirrored its left-hand model too",
    volumes=dict(mri_hand=dict(file="mri_hand.bin.gz", type="uint8", label="Reference scan: MRI", source="USC Hand MRI dataset, subject 1, pose 7 (right hand, living adult)", licence="CC BY 4.0", credit="Bohan Wang, George Matcuk, Jernej Barbic: Hand MRI dataset, University of Southern California, 2020", changes="bent into the model's pose, moulding gel removed, mirrored for the left hand"),
                 labels_hand=dict(file="labels_hand.bin.gz", type="uint16", label="Anatomy", outside=65535, soft_tissue=65534, values="index into parts.json (right hand)", left_index=to_left)))
json.dump(V, open(D / "volumes.json", "w"), indent=1)
