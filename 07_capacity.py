"""How much fits: payload against success for the full mode, and the share of changed values in quiet mode against theory. usage: 07_... SCENE"""
from common import *
nm = sys.argv[1]; X = io.load(nm, False); P, c = X[:, :3], X[:, C]; n = len(X); g = V.choose_grid(P); cl = V.cells(P, g); o = dict(load=[], quiet=[], grid=[])
def ok(Y, *f, g=g, k=0, s=.1, m=b''): Z = io.convert(Y, *f) if f else Y; return bool(V.read(K, Z[:, :3], Z[:, C], g, k, s) == m)
for q in (.3, .4, .5, .6, .7, .8, .9, 1.0):                          # payload bits per value in distinct cells = q / 2
    k = int(3 * cl * q / 2) // 8 * 8; m = message(k // 8 - 32); Y = X.copy(); Y[:, C] = V.write_full(K, P, c, m, g, k); r = np.random.default_rng(1).random(n)
    o['load'].append(dict(q=q, bps=8 * len(m) / n, bytes=len(m), direct=ok(Y, k=k, m=m), spz=ok(Y, 'spz', k=k, m=m), sog=ok(Y, 'sog', k=k, m=m), cply=ok(Y, 'compressed.ply', k=k, m=m), del30=ok(Y[r > .3], k=k, m=m), del50=ok(Y[r > .5], k=k, m=m)))
for v in (20, 40, 80, 160, 320, 640):
    k = int(3 * n / v / 2) // 8 * 8
    if k < 264: continue
    m = message(k // 8 - 32)
    for M in (.7, 1.0, 1.3): y = V.write_quiet(K, P, c, m, g, k, margin=M); o['quiet'].append(dict(v=v, margin=M, bytes=len(m), changed=float((np.abs(V.level(y) - np.round(V.level(c))) > .5).mean()), del50=bool(V.read(K, P[r > .5], y[r > .5], g, k, .06) == m), del70=bool(V.read(K, P[r > .7], y[r > .7], g, k, .06) == m)))
for e in (-2, -1, 0, 1, 2, 3):
    h = g * 2.0 ** e; k = V.size(P, h, 'full'); m = message(k // 8 - 32); Y = X.copy(); Y[:, C] = V.write_full(K, P, c, m, h, k); o['grid'].append(dict(e=e, bytes=len(m), chain=ok(Y, 'spz', 'sog', 'compressed.ply', g=h, k=k, m=m)))
save('cap_' + nm, o); print(nm, o, flush=True)
