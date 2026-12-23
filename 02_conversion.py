"""Exact reading after format conversion: both modes and two simpler ways of hiding. usage: 02_... SCENE"""
from common import *
from numpy.random import default_rng
nm = sys.argv[1]; X = io.load(nm, False); P, c = X[:, :3], X[:, C]; n = len(X); g = V.choose_grid(P); o = {}
CH = dict(PLY=('ply',), SPZ=('spz',), SOG=('sog',), CPLY=('compressed.ply',), chain=('spz', 'sog', 'compressed.ply'), chain2=('compressed.ply', 'sog', 'spz'))
def by_index(n, k):                      # address from the row number instead of the position
    r = default_rng(7); return r.integers(0, 2 * k, (n, 3)), r.random((n, 3))
W = {}
for mode in MODES:
    k = V.size(P, g, mode); s = V.STEP[mode]
    for r in range(3 if n < 3e5 else 1):
        m = message(V.room(P, g, mode), r); u = V.address(K, P, g, 2 * k)
        W[mode, r] = (V.hide(K, P, c, m, mode, g), lambda Q, a, m=m, k=k, s=s: V.read(K, Q, a, g, k, s) == m)
k = V.size(P, g, 'full'); s = V.STEP['full']; m = message(V.room(P, g, 'full')); b = V.encode(V.seal(K, m, k)); j, d = by_index(n, k); q = (b[j] / 2 + d) * s
def rd(Q, a):
    if len(a) != n: return False
    S = np.bincount(j.ravel(), np.cos(2 * np.pi * (a / s - d)).ravel(), 2 * k); v = np.bincount(j.ravel(), minlength=2 * k); return V.unseal(K, V.decode(2.5 * S / np.sqrt(v.mean()))[0]) == m
W['index', 0] = ((np.round((c - q) / s) * s + q).astype(np.float32), rd)
bit = b[j[:, :]].astype(np.uint32); l = (np.ascontiguousarray(c).view(np.uint32) & ~np.uint32(1) | bit).view(np.float32); ber = {}
def rl(Q, a):
    if len(a) != n: return False
    x = np.ascontiguousarray(a).view(np.uint32) & 1; S = np.bincount(j.ravel(), 1. - 2 * x.ravel(), 2 * k); v = np.bincount(j.ravel(), minlength=2 * k); return V.unseal(K, V.decode(2.5 * S / np.sqrt(v.mean()))[0]) == m
W['lsb', 0] = (l, rl)
for (name, r), (y, f) in W.items():
    Y = X.copy(); Y[:, C] = y
    for h, fm in CH.items(): Z = io.convert(Y, *fm); o.setdefault(name, {}).setdefault(h, []).append(bool(f(Z[:, :3], Z[:, C])))
Z0 = io.convert(X, 'spz'); o['spz_model_differs'] = float((np.abs(Z0[:, C] - spz_colour(c)) > 1e-3).mean()) if len(Z0) == n else None
save('conv_' + nm, o); print(nm, o, flush=True)
