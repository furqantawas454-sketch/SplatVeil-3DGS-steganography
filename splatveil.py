"""SplatVeil: hide an encrypted message in the base colours of a 3D Gaussian splatting scene and read it back from file and key.

The place of every bit follows from the key and the position of the splat, never from the order of the splats.
Two writers (full mode, quiet mode) share one reader."""
import hashlib, os
import numpy as np
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
LEVEL = 1 / (.15 * 255)                     # one 8-bit colour level of SPZ, in base colour units
STEP = dict(full=.10, quiet=.06)            # step size s of the two modes
VOTES = 160                                 # quiet mode: planned number of values per coded bit
REP = 4                                     # repetitions of every bit in the repeat-accumulate code
OVERHEAD = 32                               # bytes for nonce (12), tag (16) and length (4)
SIZES = [8 * int(round(36 * 2 ** (m / 2))) for m in range(40)]    # allowed payload sizes k in bits
GRIDS = [2.0 ** -e for e in range(9, -3, -1)]                     # allowed cell sizes

# ---------------------------------------------------------------- keys and addresses
def subkey(key, use, label=b''): return hashlib.sha256(b'SplatVeil' + use + key + label).digest()
def address(key, P, g, n, label=b''):
    """P (N,3) -> coded bit number j (N,3) and shift d in [0,1) (N,3); equal for all splats of one cell"""
    off = np.frombuffer(subkey(key, b'offset', label), '<u4', 3) / 2 ** 32
    c = np.floor(np.asarray(P, np.float64) / g + off).astype(np.int64).astype('<i4')
    B = np.zeros((len(c), 3, 4), '<i4'); B[:, :, :3] = c[:, None]; B[:, :, 3] = np.arange(3)
    e = Cipher(algorithms.AES(subkey(key, b'address', label)), modes.ECB()).encryptor()
    R = np.frombuffer(e.update(B.tobytes()), '<u8').reshape(-1, 3, 2)
    return ((R[..., 0] >> np.uint64(1)) % np.uint64(n)).astype(np.int64), R[..., 1] / 2.0 ** 64
# ---------------------------------------------------------------- payload
def seal(key, msg, k, label=b''):
    room = k // 8 - 28; body = len(msg).to_bytes(4, 'big') + msg
    if len(body) > room: raise ValueError('message too long')
    N = os.urandom(12); return np.unpackbits(np.frombuffer(N + AESGCM(subkey(key, b'message', label)).encrypt(N, body.ljust(room, b'\0'), None), np.uint8))
def unseal(key, u, label=b''):
    b = np.packbits(u).tobytes()
    try: q = AESGCM(subkey(key, b'message', label)).decrypt(b[:12], b[12:], None)
    except Exception: return None
    return q[4:4 + int.from_bytes(q[:4], 'big')]
# ---------------------------------------------------------------- repeat-accumulate code, rate 1/2
_G = {}
def graph(k):
    if k not in _G: _G.clear(); _G[k] = np.random.default_rng(k).permutation(np.repeat(np.arange(k), REP)).reshape(k, REP)
    return _G[k]
def encode(u): return np.concatenate([u, np.cumsum(u[graph(len(u))].sum(1) & 1) & 1]).astype(np.uint8)
def decode(L, rounds=80):
    """sum-product decoding of log-likelihood ratios L (positive = 0) -> payload bits, rounds used"""
    k = len(L) // 2; p = np.arange(k); E = np.hstack([graph(k), (k + p)[:, None], (k + p - 1)[:, None]]); live = np.ones(E.shape, bool); live[0, -1] = False
    C = np.zeros(E.shape); e = E.ravel()
    for i in range(rounds):
        T = L + np.bincount(e, (C * live).ravel(), 2 * k); h = T < 0
        if i and not ((h[E] & live).sum(1) & 1).any(): break
        t = np.where(live, np.tanh(np.clip(T[E] - C, -20, 20) / 2), 1.0); t = np.where(np.abs(t) < 1e-9, 1e-9, t)
        C = 2 * np.arctanh(np.clip(t.prod(1, keepdims=True) / t, -.9999999, .9999999))
    return h[:k].astype(np.uint8), i
# ---------------------------------------------------------------- choosing the settings
def choose_grid(P, seed=0):
    """cell size: power of two nearest to the median distance to the nearest neighbour"""
    from scipy.spatial import cKDTree
    i = np.random.default_rng(seed).permutation(len(P))[:20000]; d = np.median(cKDTree(P).query(P[i], k=2, workers=-1)[0][:, 1])
    return min(GRIDS, key=lambda g: abs(np.log2(g / max(d, 1e-12))))
def cells(P, g):
    c = np.floor(np.asarray(P, np.float64) / g).astype(np.int64); c -= c.min(0); m = c.max(0) + 1
    return len(np.unique(c[:, 0] * m[1] * m[2] + c[:, 1] * m[2] + c[:, 2]))
def size(P, g, mode):
    """largest allowed payload k: full mode one coded bit per 1.5 values in distinct cells, quiet mode VOTES values per coded bit"""
    lim = 3 * cells(P, g) / 4 if mode == 'full' else 3 * len(P) / VOTES / 2
    s = [k for k in SIZES if k <= lim]
    if not s: raise ValueError('scene too small')
    return s[-1]
def room(P, g, mode): return size(P, g, mode) // 8 - OVERHEAD
# ---------------------------------------------------------------- the two writers
def level(c): return np.clip(np.asarray(c, np.float64) * .15 * 255 + 127.5, 0, 255)
def value(q): return (q - 127.5) * LEVEL
def write_full(key, P, c, msg, g, k, s=STEP['full'], label=b''):
    """move every value to the nearest point of the lattice of its bit"""
    j, d = address(key, P, g, 2 * k, label); o = (encode(seal(key, msg, k, label))[j] / 2 + d) * s
    return (np.round((c - o) / s) * s + o).astype(np.float32)
def costs(P, c, near=8, side=True, rough=True):
    """price of moving a value one level up or down: low in rough areas and where rounding was close"""
    from scipy.spatial import cKDTree
    x = level(c); q = np.round(x); e = x - q
    r = np.abs(q[cKDTree(P).query(P, k=near + 1, workers=-1)[1][:, 1:]] - q[:, None]).mean(1) if rough else 0 * q
    w = 1 / (.5 + r) ** 2; f = lambda z: w * ((1 - 2 * z * e) + .05 if side else 1.05)
    return q, np.where(q >= 255, 1e9, f(1)), np.where(q <= 0, 1e9, f(-1))
def write_quiet(key, P, c, msg, g, k, s=STEP['quiet'], margin=1.3, label=b'', **kw):
    """change as few values as possible, by one level, until every vote total has the right sign and margin"""
    q, up, dn = costs(P, c, **kw); j, d = address(key, P, g, 2 * k, label); b = 1 - 2.0 * encode(seal(key, msg, k, label))[j]
    f = lambda q: np.cos(2 * np.pi * (value(q) / s - d)); c0 = f(q); gu, gd = b * (f(q + 1) - c0), b * (f(q - 1) - c0)
    u = gu / up > gd / dn; gain = np.where(u, gu, gd).ravel(); rate = np.where(u, gu / up, gd / dn).ravel(); J = j.ravel()
    need = margin * np.sqrt(np.bincount(J, minlength=2 * k)) - np.bincount(J, (b * c0).ravel(), 2 * k)
    o = np.lexsort((-rate, J)); o = o[gain[o] > .15]; jo = J[o]; cs = np.cumsum(gain[o]); st = np.r_[True, jo[1:] != jo[:-1]]
    before = cs - gain[o] - np.repeat((cs - gain[o])[st], np.diff(np.r_[np.flatnonzero(st), len(o)]))
    ch = np.zeros(len(J), bool); ch[o[before < need[jo]]] = True
    return value(q + np.where(ch.reshape(q.shape), np.where(u, 1, -1), 0)).astype(np.float32)
def hide(key, P, c, msg, mode='full', g=None, label=b''):
    """-> new base colours. The payload size is the largest that fits the scene"""
    g = g or choose_grid(P); return (write_full if mode == 'full' else write_quiet)(key, P, c, msg, g, size(P, g, mode), label=label)
# ---------------------------------------------------------------- the reader
def totals(key, P, c, g, k, s, label=b''):
    j, d = address(key, P, g, 2 * k, label); J = j.ravel()
    return np.bincount(J, np.cos(2 * np.pi * (c / s - d)).ravel(), 2 * k), np.bincount(J, minlength=2 * k)
def read(key, P, c, g, k, s, label=b''):
    S, v = totals(key, P, c, g, k, s, label); return unseal(key, decode(2.5 * S / max(1, np.sqrt(v.mean())))[0], label)
def search(key, P, c, label=b''):
    """find mode, cell size and payload size with the key alone: only the right setting gives totals that are too large for chance"""
    i = np.random.default_rng(0).permutation(len(P))[:300000]; Q, C = P[i], c[i]; best = []
    for g in GRIDS:
        n = 2 ** 63; j, d = address(key, Q, g, n, label); u, w = np.unique(j.ravel(), return_inverse=True)
        for mode, s in STEP.items():
            y = np.bincount(w, np.cos(2 * np.pi * (C / s - d)).ravel()); e = (y ** 2).sum()
            for k in SIZES:
                if k > 3 * len(P) / 4 * 1.5: break
                S = np.bincount((u % (2 * k)).astype(np.int64), y, 2 * k); best.append((((S ** 2).sum() - e) / (e * np.sqrt(2 / (2 * k))), mode, g, k))
    return sorted(best, reverse=True)
