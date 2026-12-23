"""Does a rounded original make the quiet mode easier to detect? The same scenes are used as published and after SPZ rounding. usage: 10_... [SCENES]"""
from common import *; import detect as D
from scipy.spatial import cKDTree
o = res('rounded') if os.path.exists(os.path.join(RES, 'rounded.json')) else {}
for nm in sys.argv[1:] or NAMES:
    X = io.load(nm, False); P, c = X[:, :3], X[:, C]; g = V.choose_grid(P); Q = D.Scene(P); k = V.size(P, g, 'quiet'); r = {}; clean = Q.features(spz_colour(c))
    x = V.level(c); q = np.round(x); i = np.random.default_rng(0).permutation(len(P))[:100000]; w = np.abs(q[cKDTree(P).query(P[i], k=9, workers=-1)[1][:, 1:]] - q[i][:, None]).mean(1)
    r['near_half'] = float((np.abs(x - q) > .4).mean()); r['rough'] = float(np.median(w)); r['smooth'] = float((w < 2).mean()); r['used'] = float(np.mean([len(np.unique(q[:, a])) for a in range(3)]))
    for name, cc in (('as_published', c), ('rounded', spz_colour(c))):
        a = []
        for seed in range(3): m = message(k // 8 - 32, seed); a.append(D.same_scene(clean, Q.features(spz_colour(V.write_quiet(K, P, cc, m, g, k)))))
        r[name] = np.mean(a, 0).tolist(); r[name + '_sd'] = np.std(a, 0).tolist()
    o[nm] = r; print(nm, {a: np.round(b, 3).tolist() for a, b in r.items()}, flush=True); save('rounded', o)
