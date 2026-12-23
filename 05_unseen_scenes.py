"""The detector is trained on ten scenes and tested on the scene that was left out."""
from common import *; import detect as D
Fs = {n: np.load(os.path.join(RES, 'feat_%s.npz' % n)) for n in NAMES}; o = {}; w = 400
for mode in ('full', 'sparse', 'quiet'):
    for t in NAMES:
        x, y = [], []
        for n in NAMES:
            if n == t: continue
            i = np.linspace(0, len(Fs[n]['clean']) - 1, min(w, len(Fs[n]['clean']))).astype(int); x += [Fs[n]['clean'][i], Fs[n][mode][i]]; y += [np.zeros(len(i)), np.ones(len(i))]
        f = D.fit(np.vstack(x), np.hstack(y)); a, b = f.predict_proba(Fs[t]['clean'])[:, 1], f.predict_proba(Fs[t][mode])[:, 1]; s = D.score(a, b)
        o.setdefault(mode, {})[t] = dict(auc=s[0], auc10=s[1], mean_clean=float(a.mean()), mean_hidden=float(b.mean())); print(mode, t, o[mode][t], flush=True)
save('unseen', o)
