"""Zoomed slices of a scan after the affine fit only, with a mm grid in model space, for reading landmark positions.
usage: pick_grid.py vhm_ct out.png"""
import sys, numpy as np, SimpleITK as sitk
from PIL import Image, ImageDraw
from bp3d import R
n, out = sys.argv[1:3]; v = sitk.ReadImage(str(R / f"work/{n}.nii.gz"), sitk.sitkFloat32); T = sitk.ReadTransform(str(R / f"work/{n}_affine.tfm")); K = 6
def sl(ax, at, r0, r1):   # r0,r1 = ranges of the two in-plane axes
    a = [i for i in range(3) if i != ax]; h = .5; u, w = np.zeros(3), np.zeros(3); u[a[0]] = 1; w[a[1]] = 1; o = np.zeros(3); o[ax] = at; o[a[0]] = r0[0]; o[a[1]] = r1[0]
    nn = np.cross(u, w); s = sitk.Resample(v, [int((r0[1] - r0[0]) / h), int((r1[1] - r1[0]) / h), 1], T, sitk.sitkLinear, o.tolist(), [h, h, 1], np.column_stack([u, w, nn]).ravel().tolist(), -1000)
    g = np.clip((sitk.GetArrayFromImage(s)[0] + 250) / 900, 0, 1) ** .7; im = Image.fromarray((g * 255).astype("uint8")).resize((int((r0[1] - r0[0]) * K), int((r1[1] - r1[0]) * K))).convert("RGB"); fl = a[1] == 2
    if fl: im = im.transpose(Image.FLIP_TOP_BOTTOM)
    d = ImageDraw.Draw(im)
    for x in range(int(np.ceil(r0[0] / 10) * 10), int(r0[1]), 10): X = (x - r0[0]) * K; d.line((X, 0, X, im.height), fill=(70, 90, 130)); d.text((X + 2, 2), str(x), fill="yellow", font_size=15)
    for y in range(int(np.ceil(r1[0] / 10) * 10), int(r1[1]), 10): Y = (r1[1] - y if fl else y - r1[0]) * K; d.line((0, Y, im.width, Y), fill=(70, 90, 130)); d.text((2, Y + 1), str(y), fill="cyan", font_size=15)
    d.text((40, im.height - 26), f"{'xyz'[ax]} = {at}", fill="white", font_size=20); return im
I = [sl(1, -152, (-70, 70), (1410, 1560)), sl(0, 32, (-205, -60), (1410, 1560)), sl(0, 0, (-215, -75), (1410, 1560))]
S = Image.new("RGB", (sum(i.width for i in I) + 20, max(i.height for i in I))); x = 0
for i in I: S.paste(i, (x, 0)); x += i.width + 10
S.save(out); print(S.size)
