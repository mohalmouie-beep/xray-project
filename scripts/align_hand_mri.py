"""Hand MRI -> the pose of the model's right hand, gel removed. Every bone carries the tissue around it (weights fall off with distance), so joints bend smoothly.
Needs data/fit/hand_mri_bones.json and work/labels_hand.npz -> work/hand_mri_fitted.npz"""
import json, sys, numpy as np, SimpleITK as sitk
from concurrent.futures import ThreadPoolExecutor
from scipy import ndimage as ni
import fit_hand_bones as H
from voxelize import inside
from voxelize_hand import H as h, LO, N, R
A = np.load(R / "work/hand_mri.npz")["a"].astype(np.float32); M = {n: np.array(m) for n, m in json.load(open(R / "data/fit/hand_mri_bones.json"))["model_to_scan"].items()}
def hand_mask():
    """The gel is mid-grey and the hand is wrapped in bright fat. Fat, bone and dark cords near the bones form a wall; gel is whatever a 2.5 mm ball can reach from outside."""
    o = np.array([0, 0, 120]); C = A[:, :500, 120:370]; near = np.ones(C.shape, bool); bone = np.zeros(C.shape, bool)
    for n, m in H.B.items():
        q = m.copy(); q.apply_transform(M[n]); V = q.vertices * -2 - o; r, a = inside(V, q.faces, 1., np.zeros(3), np.array(C.shape, float))
        if r is not None and r.any(): bone[tuple(slice(a[k], a[k] + r.shape[k]) for k in range(3))] |= r
    d = ni.zoom(ni.distance_transform_edt(~bone[::2, ::2, ::2]).astype(np.float32), 2, order=1)[:C.shape[0], :C.shape[1], :C.shape[2]]; gel = np.median(C[(d > 30) & (d < 45) & (C > 60)]); print("gel level %.0f" % gel); g = ni.gaussian_filter(C, .7); row = np.arange(C.shape[1])[None, :, None]
    fat = (g > gel * 1.35) & (d < 26); wall = fat | bone | ((g < gel * .6) & (d < np.where(row < 330, 7, 2.5)) & (row > 112)) | ((row < 96) & (g > 42) & (d < 26)) | ((row >= 96) & (row <= 112) & (g > 42) & (d < 8))
    l, _ = ni.label(wall); n = np.bincount(l.ravel()); n[0] = 0; wall = (n > 400)[l]; R_ = 5; P = np.pad(wall, R_ + 2); P[:, :R_ + 2] = P[:, R_ + 2:R_ + 3]   # arm goes on past the edge
    l, _ = ni.label(ni.distance_transform_edt(~P) > R_); out = l == l[0, -1, 0]; m = ~(ni.distance_transform_edt(~out) <= R_)[R_ + 2:-R_ - 2, R_ + 2:-R_ - 2, R_ + 2:-R_ - 2]
    m = ni.binary_opening(m, iterations=3) | bone; l, _ = ni.label(m); m = l == 1 + np.argmax(np.bincount(l.ravel())[1:]); K = np.zeros(A.shape, np.float32); K[:, :500, 120:370] = ni.gaussian_filter(ni.binary_dilation(m).astype(np.float32), 1.); return K   # one voxel out: the thin dark skin line
def skin_fit(sk, k, bone):
    """small smooth correction so the scan's skin meets the model's skin; bones are in both pictures at the same place, so they hold still"""
    def im(a): a = ni.zoom(ni.gaussian_filter(a.astype(np.float32), .8), .5, order=1); i = sitk.GetImageFromArray(a); i.SetSpacing([2 * h] * 3); return i
    fx, mv = im(.5 * sk + 1.5 * bone), im(.5 * k + 1.5 * bone); B = sitk.BSplineTransformInitializer(fx, [int(round(s * h / 12)) for s in N[::-1]], 3); r = sitk.ImageRegistrationMethod(); r.SetMetricAsMeanSquares(); r.SetMetricSamplingStrategy(r.RANDOM); r.SetMetricSamplingPercentagePerLevel([.3, .12], 7); mk = sitk.GetImageFromArray((ni.zoom((ni.distance_transform_edt(~(sk | (k > .5))[::2, ::2, ::2]) < 5).astype(np.uint8), 1, order=0))); w = sitk.Cast(mk, sitk.sitkUInt8); w.SetSpacing([2 * h] * 3); r.SetMetricFixedMask(w)
    r.SetInterpolator(sitk.sitkLinear); r.SetInitialTransform(B, True); r.SetShrinkFactorsPerLevel([3, 1]); r.SetSmoothingSigmasPerLevel([2, .7]); r.SetOptimizerAsLBFGSB(1e-6, 18, 5, 40); r.Execute(fx, mv); print("skin fit metric %.5f" % r.GetMetricValue())
    D = sitk.GetArrayFromImage(sitk.TransformToDisplacementField(B, sitk.sitkVectorFloat64, fx.GetSize(), fx.GetOrigin(), fx.GetSpacing())); J = sitk.GetArrayFromImage(sitk.DisplacementFieldJacobianDeterminant(sitk.TransformToDisplacementField(B, sitk.sitkVectorFloat64, fx.GetSize(), fx.GetOrigin(), fx.GetSpacing())))
    b = ni.zoom(sk.astype(np.float32), .5, order=1) > .5; q = np.linalg.norm(D, axis=-1)[b]; bb = ni.zoom(bone.astype(np.float32), .5, order=1) > .5; print("correction inside the hand: median %.1f, 95%% %.1f mm; at bones median %.2f mm; local volume %.2f-%.2f" % (np.median(q), np.percentile(q, 95), np.median(np.linalg.norm(D, axis=-1)[bb]), *np.percentile(J[b], [1, 99])))
    z = [np.linspace(0, s - 1, n) for s, n in zip(D.shape[:3], N)]; g = np.meshgrid(*z, indexing="ij"); return np.stack([ni.map_coordinates(D[..., 2 - i], g, order=1) for i in range(3)]) / h   # voxels, array order
def field(L, P):
    k = 3; n = [int(np.ceil(s / k)) + 1 for s in N]; ax = [LO[i] + np.arange(n[i]) * k * h for i in range(3)]; X = np.stack(np.meshgrid(*ax, indexing="ij"), -1); num = np.zeros(X.shape); den = np.zeros(X.shape[:3])
    for name, m in H.B.items():
        b = np.ones(n, bool); q = np.round((m.vertices - LO) / (k * h)).astype(int); q = np.clip(q, 0, np.array(n) - 1); b[tuple(q.T)] = False; w = 1 / (ni.distance_transform_edt(b) * k * h + 1.2) ** 4
        num += w[..., None] * (X @ M[name][:3, :3].T + M[name][:3, 3]); den += w
    F = num / den[..., None]; g = np.meshgrid(*[np.arange(s) / k for s in N], indexing="ij"); return np.stack([ni.map_coordinates(F[..., i], g, order=1) for i in range(3)])
def report(t, sk, fit, bone):
    e = lambda m: m & ~ni.binary_erosion(m); cut = np.zeros_like(sk); cut[:, :-60] = True; d = ni.distance_transform_edt(~e(fit)) * h; s = d[e(sk) & cut]
    print("%s: overlap (Dice) %.3f, skin to skin median %.1f mm, 95%% within %.1f mm, bone outside the scanned hand %.2f%%" % (t, 2 * (sk & fit).sum() / (sk.sum() + fit.sum()), np.median(s), np.percentile(s, 95), 100 * (bone & ~fit).sum() / bone.sum()))
if __name__ == "__main__":
    L = np.load(R / "work/labels_hand.npz")["L"]; sk = L != 65535; b = np.zeros(65536, bool); b[[p["index"] for p in json.load(open(R / "data/parts.json"))["parts"] if p["tissue"] == "bone"]] = True; bone = b[L]
    C = R / "work/hand_stage1.npz"
    if "--reuse" in sys.argv: q = np.load(C); K, F = q["K"], q["F"]
    else:
        with ThreadPoolExecutor(2) as ex: a, c = ex.submit(hand_mask), ex.submit(field, L, None); K, F = a.result(), c.result()
        np.savez(C, K=K, F=F.astype(np.float32))
        if "--stage1" in sys.argv: raise SystemExit
    print("hand in the scan %.0f cm3, model %.0f cm3" % ((K > .5).sum() / 8000, sk.sum() * h ** 3 / 1e3)); k = ni.map_coordinates(K, -2 * F, order=1, cval=0); report("bones only", sk, k > .5, bone)
    D = skin_fit(sk, k, bone); g = np.indices(N).astype(np.float32) + D; F = np.stack([ni.map_coordinates(F[i], g, order=1, mode="nearest") for i in range(3)])
    with ThreadPoolExecutor(2) as ex: v, k = ex.map(lambda a: ni.map_coordinates(a, -2 * F, order=1, cval=0), (A, K))
    report("with skin", sk, k > .5, bone); np.savez_compressed(R / "work/hand_mri_fitted.npz", v=v.astype(np.float32), k=k.astype(np.float32)); np.savez_compressed(R / "work/hand_mask.npz", K=K > .5)
