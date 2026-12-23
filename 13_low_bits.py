"""Data in the 16 low bits of each stored base colour, as in low-bit hiding of whole scenes: which bits are left after a conversion? usage: 13_... SCENE
Every splat is found again by its nearest position, so a changed order does no harm here and only the rounding counts."""
from common import *
from scipy.spatial import cKDTree
nm = sys.argv[1]; X = io.load(nm, False); c = np.ascontiguousarray(X[:, C]); n = len(X); o = {}
b = np.random.default_rng(0).integers(0, 1 << 16, (n, 3), dtype=np.uint32); Y = X.copy(); Y[:, C] = (c.view(np.uint32) & ~np.uint32(0xFFFF) | b).view(np.float32)
for f in ('ply', 'spz', 'sog', 'compressed.ply'):
    Z = io.convert(Y, f); i = cKDTree(Z[:, :3]).query(X[:, :3], workers=-1)[1]; d = np.ascontiguousarray(Z[i][:, C]).view(np.uint32) ^ b
    o[f] = [float(1 - (d >> t & 1).mean()) for t in range(16)]       # equal bits, from the lowest to the 16th
save('low_' + nm, o); print(nm, {f: (round(min(v), 4), round(max(v), 4)) for f, v in o.items()}, flush=True)
