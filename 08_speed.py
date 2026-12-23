"""Time to write, read and search (median of three runs)."""
import time; from common import *
o = {}
for nm in sys.argv[1:] or NAMES:
    X = io.load(nm, False); P, c = X[:, :3], X[:, C]; g = V.choose_grid(P); r = {}
    def med(f): 
        T = []
        for _ in range(3): t = time.perf_counter(); z = f(); T.append(time.perf_counter() - t)
        return float(np.median(T)), z
    for mode in MODES:
        k = V.size(P, g, mode); m = message(V.room(P, g, mode)); a, y = med(lambda: V.hide(K, P, c, m, mode, g)); b, z = med(lambda: V.read(K, P, y, g, k, V.STEP[mode])); assert z == m
        t = time.perf_counter(); f = V.search(K, P, y); d = time.perf_counter() - t; r[mode] = dict(write=a, read=b, search=d, found=f[0][1:] == (mode, g, k), z=float(f[0][0]), z2=float(f[1][0]))
    r['clean_z'] = float(V.search(K, P, c)[0][0]); r['n'] = len(X); o[nm] = r; print(nm, r, flush=True)
save('speed', o)
