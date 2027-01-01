"""Fit a head CT to the 3D model: similarity -> affine -> gentle B-spline, on simplified tissue maps (air / soft / bone).
usage: align_head.py vhm_ct|ratiu_ct      -> work/<name>_to_model.tfm + metrics json
Model space here is BodyParts3D mm, which is LPS like the scans, so nothing is flipped."""
import json, sys, numpy as np, SimpleITK as sitk
from scipy import ndimage as ni
from bp3d import R
name = sys.argv[1]; sitk.ProcessObject.SetGlobalDefaultNumberOfThreads(2)
P = json.load(open(R / "data/parts.json"))["parts"]; d = np.load(R / "work/labels_1.npz"); L = d["L"]; lo = d["lo"]
hard = np.zeros(65536, bool); hard[[p["index"] for p in P if p["tissue"] in ("bone", "tooth")]] = True
bone = hard[L]; body = L != 65535
def image(a, origin, sp=1.0): im = sitk.GetImageFromArray(np.transpose(a, (2, 1, 0)).astype(np.float32)); im.SetOrigin([float(x) for x in origin]); im.SetSpacing([sp] * 3); return im
fixed = sitk.DiscreteGaussian(image(np.where(bone, 1.0, np.where(body, 0.4, 0)), lo), 0.7)
# scan -> same three classes, smooth between them
raw = sitk.ReadImage(str(R / f"work/{name}.nii.gz"), sitk.sitkFloat32); iso = sitk.Resample(raw, [int(round(s * p)) for s, p in zip(raw.GetSize(), raw.GetSpacing())], sitk.Transform(), sitk.sitkLinear, raw.GetOrigin(), [1.0] * 3, raw.GetDirection(), -1100)
a = sitk.GetArrayFromImage(iso); m = ni.binary_opening(a > -250, iterations=2); lab, k = ni.label(m); m = lab == 1 + np.argmax(np.bincount(lab.ravel())[1:])   # drops straps, tubes, table
pad = np.pad(m, 10); pad[:10] = pad[10:11]; c = ni.distance_transform_edt(ni.distance_transform_edt(~pad) <= 8) > 8; out, _ = ni.label(~c); inner = ~(out == out[-1, 0, 0])[10:-10, 10:-10, 10:-10]
a = np.where(inner, np.maximum(a, 40), -1000); t = np.interp(a, [-1000, 0, 120, 450], [0, .4, .4, 1]); moving = sitk.GetImageFromArray(t.astype(np.float32)); moving.CopyInformation(iso); moving = sitk.DiscreteGaussian(moving, 0.7)
# Eyeballs as an extra target where the scan's own eye centres are known (CT of this head barely shows them; centres measured on its MRI).
# (x, y, z) in affine-fitted model mm, radius 11 mm.
EYES = dict(ratiu_ct=[(31.7, -157.4, 1529.5), (-34.0, -156.9, 1530.1)])
if name in EYES:
    TA = sitk.ReadTransform(str(R / f"work/{name}_affine.tfm")); inv = np.array(iso.GetDirection()).reshape(3, 3).T; t = t.copy(); g = np.indices(t.shape)
    for e in EYES[name]:
        c = (inv @ (np.array(TA.TransformPoint(e)) - iso.GetOrigin()))[::-1]; t[((g - c[:, None, None, None]) ** 2).sum(0) < 121] = 1.6
    eye = np.zeros(65536, bool); eye[[p["index"] for p in P if p["group"] == "Eyeball"]] = True
    f = sitk.GetArrayFromImage(image(np.where(eye[L], 1.6, np.where(bone, 1.0, np.where(body, 0.4, 0))), lo)); fixed = sitk.GetImageFromArray(f.astype(np.float32)); fixed.SetOrigin(lo.tolist()); fixed = sitk.DiscreteGaussian(fixed, 0.7)
    moving = sitk.GetImageFromArray(t.astype(np.float32)); moving.CopyInformation(iso); moving = sitk.DiscreteGaussian(moving, 0.7)
# metric region: around the head, above the neck
zz = lo[2] + np.arange(L.shape[2]); reg = ni.distance_transform_edt(~body) < 10; reg[:, :, zz < 1425] = False
mask = sitk.Cast(image(reg, lo), sitk.sitkUInt8)
def box(b): q = np.argwhere(b); return q.min(0), q.max(0)
fb = box(bone[:, :, zz > 1425]); fc = lo + np.array([0, 0, 33]) + (fb[0] + fb[1]) / 2
mb = (t > .8); top = np.where(mb.any((1, 2)))[0].max(); hgt = int(fb[1][2] - fb[0][2]); s = mb[max(0, top - hgt):top + 1]; q = np.argwhere(s); cc = (q.min(0) + q.max(0)) / 2 + [max(0, top - hgt), 0, 0]
mc = np.array(moving.TransformContinuousIndexToPhysicalPoint([float(x) for x in cc[::-1]])); print("centres", fc.round(), mc.round())
def reg_(tx, shrink, smooth, its, frac, lr=None, bs=False):
    r = sitk.ImageRegistrationMethod(); r.SetMetricAsMeanSquares(); r.SetMetricFixedMask(mask); r.SetMetricSamplingStrategy(r.RANDOM); r.SetMetricSamplingPercentage(frac, 7); r.SetInterpolator(sitk.sitkLinear)
    r.SetShrinkFactorsPerLevel(shrink); r.SetSmoothingSigmasPerLevel(smooth)
    if bs: r.SetOptimizerAsLBFGSB(1e-6, its, 5, 400)
    else: r.SetOptimizerAsRegularStepGradientDescent(2.0, 1e-3, its, 0.5, 1e-8); r.SetOptimizerScalesFromPhysicalShift()
    r.SetInitialTransform(tx, True); r.Execute(fixed, moving); print(type(tx).__name__, "metric %.5f" % r.GetMetricValue(), r.GetOptimizerStopConditionDescription()[:90], flush=True); return tx
AF = R / f"work/{name}_affine.tfm"; REUSE = AF.exists() and "--reuse-affine" in sys.argv
best = None
for pitch in () if REUSE else (-.3, 0., .3):   # head tilt start positions
    s0 = sitk.Similarity3DTransform(); s0.SetCenter(fc.tolist()); s0.SetTranslation((mc - fc).tolist()); s0.SetRotation([1, 0, 0], pitch); reg_(s0, [8, 4], [4, 2], 120, .2)
    r = sitk.ImageRegistrationMethod(); r.SetMetricAsMeanSquares(); r.SetMetricFixedMask(mask); r.SetMetricSamplingStrategy(r.REGULAR); r.SetMetricSamplingPercentage(.05); r.SetInterpolator(sitk.sitkLinear); r.SetInitialTransform(s0); v = r.MetricEvaluate(fixed, moving)
    if best is None or v < best[0]: best = (v, sitk.Similarity3DTransform(s0))
if REUSE: A = sitk.AffineTransform(sitk.ReadTransform(str(AF)))
else: sim = best[1]; A = sitk.AffineTransform(3); A.SetCenter(sim.GetCenter()); A.SetMatrix(sim.GetMatrix()); A.SetTranslation(sim.GetTranslation()); reg_(A, [4, 2], [2, 1], 200, .15)
grid = [int(x) for x in np.ceil(np.array(L.shape) / 30)]; B = sitk.BSplineTransformInitializer(fixed, grid, 3)
# The Visible Human Male's midface is much longer than the model's (eyes 22 mm off while the teeth are 4 mm off), which bone
# intensities alone can't solve. Matched points start the warp: (model mm) -> (scan, in affine-fitted model mm), read from pick_grid.py.
LM = dict(vhm_ct=[((29.2, -150.7, 1518), (34, -152, 1541)), ((-30.5, -150.7, 1518), (-37, -152, 1540)),            # eyeball centres
  ((0, -190, 1502), (0, -190, 1528)), ((0, -181, 1453), (0, -177, 1457)), ((-.8, -165, 1422), (-.8, -160, 1403)),   # nasal bone tip, incisor edge, chin
  ((0, -82, 1487), (0, -82, 1494)), ((31.5, -133, 1434), (31.5, -131, 1420)), ((-33, -133, 1434), (-33, -133, 1421)),   # front of foramen magnum, jaw body
  *[(p, p) for p in ((0, -85, 1640), (0, 15, 1555), (72, -75, 1575), (-72, -75, 1575), (0, -172, 1585), (45, -150, 1590), (-45, -150, 1590), (0, -10, 1500), (55, -40, 1500), (-55, -40, 1500))]])   # braincase already fits
chain = [A]
if name in LM:
    f0, m0 = (np.array([q[i] for q in LM[name]], float).ravel().tolist() for i in (0, 1))
    B0 = sitk.BSplineTransform(sitk.LandmarkBasedTransformInitializer(sitk.BSplineTransform(3), f0, m0, referenceImage=fixed, numberOfControlPoints=8))
    print("landmark start, residual mm:", [round(float(np.linalg.norm(np.array(B0.TransformPoint(a)) - b)), 1) for a, b in LM[name]]); chain.append(B0)
r = sitk.ImageRegistrationMethod(); r.SetMetricAsMeanSquares(); r.SetMetricFixedMask(mask); r.SetMetricSamplingStrategy(r.RANDOM); r.SetMetricSamplingPercentage(.04, 7); r.SetInterpolator(sitk.sitkLinear); 
# ITK can't optimise through a fixed B-spline, so the scan is first resampled through the chain so far
pre = sitk.Resample(moving, fixed, sitk.CompositeTransform(chain), sitk.sitkLinear, 0.0)
r.SetInitialTransform(B, True); r.SetShrinkFactorsPerLevel([4, 2]); r.SetSmoothingSigmasPerLevel([3, 1.5]); r.SetOptimizerAsLBFGSB(1e-5, 25, 5, 300); r.Execute(fixed, pre); print("BSpline grid", grid, "metric %.5f" % r.GetMetricValue())
sitk.WriteTransform(A, str(R / f"work/{name}_affine.tfm")); sitk.WriteTransform(sitk.CompositeTransform(chain + [B]), str(R / f"work/{name}_to_model.tfm"))
B = sitk.CompositeTransform(chain[1:] + [B])   # all non-linear parts together
J = sitk.GetArrayFromImage(sitk.DisplacementFieldJacobianDeterminant(sitk.TransformToDisplacementField(B, sitk.sitkVectorFloat64, fixed.GetSize(), fixed.GetOrigin(), fixed.GetSpacing(), fixed.GetDirection()))); b = np.transpose(body & reg, (2, 1, 0))
D = np.linalg.norm(sitk.GetArrayFromImage(sitk.TransformToDisplacementField(B, sitk.sitkVectorFloat64, fixed.GetSize(), fixed.GetOrigin(), fixed.GetSpacing(), fixed.GetDirection())), axis=-1)
sc = np.linalg.svd(np.reshape(A.GetMatrix(), (3, 3)))[1]; out = dict(affine_scales=(1 / sc).round(3).tolist(), warp_mm_median=float(np.median(D[b])), warp_mm_p95=float(np.percentile(D[b], 95)), local_volume_change_p1_p99=np.percentile(J[b], [1, 99]).round(2).tolist()); print(out)
json.dump(out, open(R / f"work/{name}_fit.json", "w"))
