"""Checks of the simple model in Section 5: decoding limits of the code, deletion, colour noise and the share of changed values."""
from common import *
R = np.random.default_rng(4); o = {}
def de(eps):                                      # density evolution on the erasure channel
    a = b = eps
    for _ in range(5000): u = 1 - (1 - a) ** 3 * (1 - b) ** 2; w = 1 - (1 - a) ** 4 * (1 - b); a, b = eps * u ** 3, eps * w
    return a < 1e-6
lo, hi = .1, .5
for _ in range(20): mid = (lo + hi) / 2; lo, hi = (mid, hi) if de(mid) else (lo, mid)
o['erasure_limit'] = lo; T = np.arange(.9, 1.5, .025); o['theta'] = []
for k in (816, 3256, 26064):                      # Gaussian totals with mean t and variance 1
    row = []
    for t in T: row.append(float(np.mean([(lambda u: (V.decode(2 * t * ((1 - 2. * V.encode(u)) * t + R.standard_normal(2 * k)))[0] == u).all())(R.integers(0, 2, k).astype(np.uint8)) for _ in range(12)])))
    o['theta'].append(dict(k=k, t=T, ok=row))
print({x: (y if x != 'theta' else [(z['k'], z['ok']) for z in y]) for x, y in o.items()}, flush=True); s = V.STEP['quiet']; o['del'] = []; o['noise'] = []
for nm in ('Guitar', 'Biker', 'Halo'):
    X = io.load(nm, False); P, c = X[:, :3], X[:, C]; n = len(X); g = V.choose_grid(P); k = V.size(P, g, 'quiet'); m = message(k // 8 - 32)
    for M in (.7, .85, 1.0, 1.15, 1.3, 1.6):
        y = V.write_quiet(K, P, c, m, g, k, margin=M)
        for p in np.arange(.2, .96, .05): o['del'].append(dict(scene=nm, M=M, p=float(p), ok=float(np.mean([V.read(K, P[u], y[u], g, k, s) == m for u in (R.random(n) > p for _ in range(4))]))))
        for z in np.arange(.1, .9, .05): o['noise'].append(dict(scene=nm, M=M, z=float(z), ok=float(np.mean([V.read(K, P, y + V.LEVEL * z * R.standard_normal(y.shape), g, k, s) == m for _ in range(4)]))))
    print(nm, flush=True)
save('model', o)
for M in (.7, 1.0, 1.3): print(M, [(round(p, 2), np.mean([r['ok'] for r in o['del'] if r['M'] == M and abs(r['p'] - p) < 1e-6])) for p in np.arange(.2, .96, .05)], [(round(z, 2), np.mean([r['ok'] for r in o['noise'] if r['M'] == M and abs(r['z'] - z) < 1e-6])) for z in np.arange(.1, .9, .05)])
