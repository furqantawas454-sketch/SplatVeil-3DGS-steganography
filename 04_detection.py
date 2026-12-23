"""Features of clean and changed scenes (stored as SPZ) and same-scene detection scores. usage: 04_... SCENE"""
from common import *; import detect as D
nm = sys.argv[1]; X = io.load(nm, False); P, c = X[:, :3], X[:, C]; n = len(X); g = V.choose_grid(P); Q = D.Scene(P); clean = Q.features(spz_colour(c)); F = {'clean': clean}; o = {}
def add(name, y, m, k, s, **e):
    y = spz_colour(y); F[name] = Q.features(y); a = D.same_scene(clean, F[name]); ok = V.read(K, P, y, g, k, s) == m
    o[name] = dict(bytes=len(m), bps=8 * len(m) / n, exact=bool(ok), auc=a[0], auc10=a[1], changed=float((np.abs(V.level(y) - np.round(V.level(c))) > .5).mean()), **e); print(nm, name, o[name], flush=True)
def fits(lim): return [k for k in V.SIZES if k <= lim][-1]
k = V.size(P, g, 'full'); m = message(k // 8 - 32); add('full', V.write_full(K, P, c, m, g, k), m, k, V.STEP['full'])
kq = V.size(P, g, 'quiet'); m = message(kq // 8 - 32); add('quiet', V.write_quiet(K, P, c, m, g, kq), m, kq, V.STEP['quiet'])
# plain QIM at the same message size: a share of the values is moved to the lattice, the rest is left alone
s = V.STEP['quiet']; share = .3; y = c.copy(); u = np.random.default_rng(5).random(n) < share; y[u] = V.write_full(K, P, c, m, g, kq, s)[u]; add('sparse', y, m, kq, s)
for v in (20, 40, 80, 320):
    k = fits(3 * n / v / 2); m2 = message(k // 8 - 32); add('votes_%d' % v, V.write_quiet(K, P, c, m2, g, k), m2, k, s)
for name, kw in (('no_side', dict(side=False)), ('no_rough', dict(rough=False)), ('neither', dict(side=False, rough=False)), ('margin_1', dict(margin=1.0))): add(name, V.write_quiet(K, P, c, m, g, kq, **kw), m, kq, s)
np.savez_compressed(os.path.join(RES, 'feat_%s.npz' % nm), **{a: F[a] for a in ('clean', 'full', 'quiet', 'sparse')}); save('det_' + nm, o)
