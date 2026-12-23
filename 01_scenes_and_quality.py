"""Scenes, message sizes, writing time and picture quality over 8 views. usage: 01_... SCENE"""
import time; from common import *
nm = sys.argv[1]; X = io.load(nm); P, c = X[:, :3], X[:, C]; n = len(X); g = V.choose_grid(P)
o = dict(n=n, d=X.shape[1], source=SOURCE[nm], g=g, cells=V.cells(P, g) / n); view = [cam(nm, X, 45 * v, 400) for v in range(8)]; A = [Rn.render(X, q) for q in view]
Z = X.copy(); Z[:, C] = spz_colour(c); B = [Rn.render(Z, q) for q in view]; q0 = lambda A, B: [float(np.mean([f(a, b) for a, b in zip(A, B)])) for f in (psnr, ssim)]; o['spz_only'] = q0(A, B); ims = dict(clean=A[0])
for mode in MODES:
    m = message(V.room(P, g, mode)); t = time.time(); y = V.hide(K, P, c, m, mode, g); t = time.time() - t; Y = X.copy(); Y[:, C] = y; k = V.size(P, g, mode)
    t2 = time.time(); ok = V.read(K, P, y, g, k, V.STEP[mode]) == m; t2 = time.time() - t2; D = [Rn.render(Y, q) for q in view]
    dl = np.abs(V.level(y) - (V.level(c) if mode == 'full' else np.round(V.level(c)))); ims[mode] = D[0]
    o[mode] = dict(bytes=len(m), bps=8 * len(m) / n, k=k, exact=ok, write=t, read=t2, quality=q0(A, D), vs_spz=q0(B, D), changed=float((dl > .5).mean()), mean_change=float(dl.mean()))
np.savez_compressed(os.path.join(RES, 'views_%s.npz' % nm), **{a: (b * 255).round().astype(np.uint8) for a, b in ims.items()}); save('scene_' + nm, o); print(nm, o, flush=True)
