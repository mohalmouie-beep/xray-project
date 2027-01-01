"""USC hand MRI (PNG slices in the zip, 0.5 mm isotropic) -> work/hand_mri.npz, array [slice, row, column]."""
import io, re, zipfile, numpy as np
from PIL import Image
import pathlib; R = pathlib.Path(__file__).resolve().parent.parent
z = zipfile.ZipFile(R / "raw/usc_hand/subject01.pose07.zip"); n = sorted((i for i in z.namelist() if i.endswith(".png")), key=lambda s: int(re.search(r"slice(\d+)", s)[1])); ids = [int(re.search(r"slice(\d+)", s)[1]) for s in n]
assert ids == list(range(ids[0], ids[0] + len(ids))), "missing slices"
a = np.stack([np.asarray(Image.open(io.BytesIO(z.read(i)))) for i in n]); print(a.shape, a.dtype, a.min(), a.max(), "slices", ids[0], "-", ids[-1]); np.savez_compressed(R / "work/hand_mri.npz", a=(a // 16).astype(np.uint16))
