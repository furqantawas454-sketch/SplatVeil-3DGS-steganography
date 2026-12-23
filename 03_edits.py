"""Edits of the file: order, deletion, cropping, noise, other changes. usage: 03_... SCENE"""
from common import *
nm = sys.argv[1]; X = io.load(nm, False); P, c = X[:, :3], X[:, C]; n = len(X); g = V.choose_grid(P); o = {}; R = np.random.default_rng(3); oth = io.load('Guitar' if nm != 'Guitar' else 'Biker', False)
for mode in MODES:
    k = V.size(P, g, mode); s = V.STEP[mode]; m = message(V.room(P, g, mode)); y = spz_colour(V.hide(K, P, c, m, mode, g))   # stored as SPZ
    f = lambda Q, a: bool(V.read(K, Q, a, g, k, s) == m); r = {}; u = R.permutation(n); r['shuffle'] = f(P[u], y[u])
    for p in (.1, .2, .3, .4, .5, .6, .7, .8): q = R.random(n) > p; r['delete_%d' % (100 * p)] = f(P[q], y[q])
    for p in (.2, .5): q = P[:, 0] > np.quantile(P[:, 0], p); r['crop_%d' % (100 * p)] = f(P[q], y[q])
    q = X[:, 10] >= np.quantile(X[:, 10], .3); r['prune_30'] = f(P[q], y[q])
    for a in (.5, 1, 1.5, 2, 2.5, 3): r['noise_%g' % a] = f(P, y + V.LEVEL * a * R.standard_normal(y.shape).astype(np.float32))
    for e in (64, 16, 8, 4): r['shift_%d' % e] = f(P + g / e * R.standard_normal(P.shape), y)
    r['float16'] = f(P.astype(np.float16).astype(np.float32), y.astype(np.float16).astype(np.float32))
    r['merge'] = f(np.vstack([P, oth[:, :3]]), np.vstack([y, oth[:, C]])); a = .1; M = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    r['rotate'] = f(P @ M.T, y); r['rotate_undone'] = f((P @ M.T).astype(np.float32) @ M, y); r['resize'] = f(P * 1.1, y); r['brighten_1'] = f(P, y * 1.01); r['brighten_5'] = f(P, y * 1.05)
    from scipy.spatial import cKDTree                # merging: a share of the splats is replaced by the mean of itself and its nearest neighbour
    for p in (.1, .25, .5):
        u = np.flatnonzero(R.random(n) < p); w = cKDTree(P).query(P[u], k=2, workers=-1)[1][:, 1]; A, B = P.copy(), y.copy(); A[u] = (P[u] + P[w]) / 2; B[u] = (y[u] + y[w]) / 2; q = np.ones(n, bool); q[np.setdiff1d(w, u)] = False
        r['merge_splats_%d' % (100 * p)] = f(A[q], B[q])
    o[mode] = r
save('edit_' + nm, o); print(nm, o, flush=True)
