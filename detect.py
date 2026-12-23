"""Detector: 256 neighbouring splats form a block; features describe how the colours of a splat differ from its neighbours."""
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier as Boost
from sklearn.metrics import roc_auc_score as auc
from sklearn.model_selection import GroupKFold
from scipy.spatial import cKDTree
BLOCK, MAXB = 256, 1200
class Scene:
    """neighbours and blocks are computed once; positions are the same in the clean and in the changed file"""
    def __init__(s, P):
        q = np.floor((P - np.quantile(P, .001, 0)) / np.ptp(np.quantile(P, [.001, .999], 0), 0).max() * 1023).clip(0, 1023).astype(np.int64); m = np.zeros(len(P), np.int64)
        for b in range(10):
            for a in range(3): m |= ((q[:, a] >> b) & 1) << (3 * b + a)
        o = np.argsort(m, kind='stable'); nb = len(o) // BLOCK; w = min(nb, MAXB); a = (nb - w) // 2 * BLOCK; s.o = o[a:a + w * BLOCK]; s.w = w; s.j = cKDTree(P).query(P[s.o], k=7, workers=-1)[1]
    def features(s, c):
        x = c * .15 * 255 + 127.5; own = x[s.o]; N = x[s.j[:, 1:]]; B = lambda a: a.reshape(s.w, BLOCK, *a.shape[1:]); f = []
        T = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1], [1, 1, 1], [1, -1, 0], [1, 1, -2]]).T; r = B((own - N.mean(1)) @ T); a = np.sort(np.abs(r), 1)
        f += [r.std(1), a[:, 25], a[:, 64], a[:, 128], a[:, 192], (r ** 4).mean(1) / (r.var(1) ** 2 + 1e-9)] + [(np.abs(r) < t).mean(1) for t in (.5, 1, 1.5, 2.5)]
        q = np.round(own); Q = np.round(N[:, :4]); D = np.abs(Q - q[:, None]); f += [B((D == t).mean(1)).mean(1) for t in range(6)]
        y = lambda z: np.stack([z[..., 0] - z[..., 1], z[..., 2] - z[..., 1]], -1); E = np.abs(y(Q) - y(q)[:, None]); f += [B((E == t).mean(1)).mean(1) for t in range(4)]
        z = np.sort(B(q), 1); f.append((np.diff(z, axis=1) > 0).sum(1)); return np.hstack(f).astype(np.float32)
def fit(x, y): return Boost(random_state=0, max_iter=100, learning_rate=.06).fit(x, y)
def groups(p, k=10): return p[:len(p) // k * k].reshape(-1, k).mean(1)
def score(a, b): return float(auc(np.r_[a * 0, b * 0 + 1], np.r_[a, b])), float(auc(np.r_[groups(a) * 0, groups(b) * 0 + 1], np.r_[groups(a), groups(b)]))
def same_scene(fa, fb):
    """the detector is trained on other parts of the same scene, with the clean and the changed version"""
    m = len(fa); g = np.arange(m) // 20; x = np.vstack([fa, fb]); y = np.r_[np.zeros(m), np.ones(m)]; p = np.zeros(2 * m)
    for u, v in GroupKFold(5).split(x, y, np.r_[g, g]): p[v] = fit(x[u], y[u]).predict_proba(x[v])[:, 1]
    return score(p[:m], p[m:])
