"""Head MRI (T2) -> its own CT (same head, rigid, mutual information). work/ratiu_t2_to_ct.tfm, then chain with the CT->model fit."""
import sys, numpy as np, SimpleITK as sitk
from bp3d import R
sitk.ProcessObject.SetGlobalDefaultNumberOfThreads(3)
ct = sitk.ReadImage(str(R / "work/ratiu_ct.nii.gz"), sitk.sitkFloat32); mr = sitk.ReadImage(str(R / "work/ratiu_t2.nii.gz"), sitk.sitkFloat32)
f = sitk.Resample(sitk.Clamp(ct, sitk.sitkFloat32, -300, 1200), [int(s * p / 1.5) for s, p in zip(ct.GetSize(), ct.GetSpacing())], sitk.Transform(), sitk.sitkLinear, ct.GetOrigin(), [1.5] * 3, ct.GetDirection(), -300)
m = sitk.Clamp(mr, sitk.sitkFloat32, 0, 1500); best = None
def com(im, t): a = sitk.GetArrayFromImage(im) > t; q = np.argwhere(a[::2, ::2, ::2]) * 2; return np.array(im.TransformContinuousIndexToPhysicalPoint([float(x) for x in q.mean(0)[::-1]]))
cf, cm = com(f, -200), com(m, 60)
for dz in () if "--chain-only" in sys.argv else (-15, 15):   # two starts: must agree
    T = sitk.Euler3DTransform(); T.SetCenter(cf.tolist()); T.SetTranslation((cm - cf + [0, 0, dz]).tolist()); r = sitk.ImageRegistrationMethod(); r.SetMetricAsMattesMutualInformation(40); r.SetMetricSamplingStrategy(r.RANDOM); r.SetMetricSamplingPercentage(.15, 5); r.SetInterpolator(sitk.sitkLinear)
    r.SetShrinkFactorsPerLevel([4, 2]); r.SetSmoothingSigmasPerLevel([3, 1]); r.SetOptimizerAsRegularStepGradientDescent(2, 1e-3, 120, .5, 1e-7); r.SetOptimizerScalesFromPhysicalShift(); r.SetInitialTransform(T, True); r.Execute(f, m); v = r.GetMetricValue(); print(dz, round(v, 4), np.round(T.GetParameters(), 3))
    if best is None or v < best[0]: best = (v, T)
T2 = str(R / "work/ratiu_t2_to_ct.tfm")
if best: sitk.WriteTransform(best[1], T2)
else: best = (0, sitk.ReadTransform(T2))
c = sitk.ReadTransform(str(R / "work/ratiu_ct_to_model.tfm"))
ch = sitk.CompositeTransform([best[1], c]); ch.FlattenTransform()   # applied last to first: warp, affine, CT->MRI
sitk.WriteTransform(ch, str(R / "work/ratiu_t2_to_model.tfm"))
