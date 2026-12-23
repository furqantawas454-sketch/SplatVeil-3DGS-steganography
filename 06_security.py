"""Wrong keys, key sensitivity, repeated messages, traces of the steps. usage: 06_... SCENE"""
from common import *
nm = sys.argv[1]; X = io.load(nm, False); P, c = X[:, :3], X[:, C]; n = len(X); g = V.choose_grid(P); o = {}; R = np.random.default_rng(11)
for mode in MODES:
    k = V.size(P, g, mode); s = V.STEP[mode]; m = message(V.room(P, g, mode)); y = V.hide(K, P, c, m, mode, g); r = {}
    S0, v0 = V.totals(K, P, y, g, k, s); hard = lambda S: S < 0; true = hard(S0)
    A = []; opened = 0
    for b in range(256):                                           # keys with one wrong bit
        k1 = bytearray(K); k1[b // 8] ^= 1 << (b % 8); S, v = V.totals(bytes(k1), P, y, g, k, s); w = (v > 0) & (v0 > 0); A.append(float((hard(S) == true)[w].mean()))
        if b % 8 == 0: opened += V.read(bytes(k1), P, y, g, k, s) is not None
    r['agree_mean'], r['agree_min'], r['agree_max'], r['opened'] = np.mean(A), np.min(A), np.max(A), opened
    e = lambda S, v: float((S ** 2).sum() / v.sum()); r['energy_right'] = e(S0, v0); W = [e(*V.totals(R.bytes(32), P, y, g, k, s)) for _ in range(100)]; r['energy_wrong'] = [float(np.min(W)), float(np.mean(W)), float(np.max(W))]; r['energy_clean'] = e(*V.totals(K, P, c, g, k, s))
    y2 = V.hide(K, P, c, m, mode, g); r['same_message_differs'] = float((y2 != y).mean())     # the same message again, fresh nonce
    h = lambda a, s: np.bincount((((a / s) % 1) * 50).astype(int).ravel() % 50, minlength=50) / a.size * 50    # position inside a step, seen without a key
    if mode == 'full':
        z = (V.encode(V.seal(K, m, k))[V.address(K, P, g, 2 * k)[0]] / 2) * s; fixed = np.round((c - z) / s) * s + z        # the same steps without the keyed shift
        r['phase'] = dict(clean=h(c, s), hidden=h(y, s), fixed=h(fixed, s)); r['uniform_max'] = float(np.abs(h(y, s) - 1).max()); r['fixed_max'] = float(np.abs(h(fixed, s) - 1).max())
    r['ones'] = float(V.encode(V.seal(K, b'\0' * len(m), k)).mean())            # share of ones for an all-zero message
    r['tampered_opened'] = 0
    for t in range(20):
        u = V.seal(K, m, k); u[R.integers(k)] ^= 1; r['tampered_opened'] += V.unseal(K, u) is not None
    o[mode] = r
save('sec_' + nm, o); print(nm, {a: {x: z for x, z in b.items() if x != 'phase'} for a, b in o.items()}, flush=True)
