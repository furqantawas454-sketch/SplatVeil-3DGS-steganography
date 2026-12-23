"""All data figures (vector PDF + 600 dpi PNG). usage: 11_figures.py [names]"""
from common import *; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, glob, matplotlib.font_manager as fm
for p in glob.glob('/usr/share/**/texgyrepagella-*.otf', recursive=True): fm.fontManager.addfont(p)
plt.rcParams.update({'font.family': 'serif', 'font.serif': ['TeX Gyre Pagella', 'Palatino', 'DejaVu Serif'], 'mathtext.fontset': 'stix', 'font.size': 8, 'axes.labelsize': 8, 'axes.titlesize': 8.5, 'legend.fontsize': 7, 'xtick.labelsize': 7, 'ytick.labelsize': 7, 'axes.linewidth': .6, 'axes.spines.top': False, 'axes.spines.right': False, 'pdf.fonttype': 42, 'legend.frameon': False})
B, O, G, P, Y, GR = '#0072B2', '#D55E00', '#009E73', '#CC79A7', '#E69F00', '#666666'
def out(f, n): f.savefig(os.path.join(FIG, n + '.pdf'), bbox_inches='tight', pad_inches=.02, dpi=300); f.savefig(os.path.join(FIG, n + '.png'), bbox_inches='tight', pad_inches=.02, dpi=600); plt.close(f)
def pic(a, im, t=None): a.imshow(im, interpolation='lanczos'); a.set_xticks([]); a.set_yticks([]); [s.set(visible=True, linewidth=.4, color='#999999') for s in a.spines.values()]; t and a.set_title(t)
def formats():
    """what a conversion does to a scene: order of the splats, error of the base colour, last bit of the float"""
    X = io.load('Guitar', False); n = len(X); f, ax = plt.subplots(1, 4, figsize=(7.1, 1.85)); f.subplots_adjust(wspace=.5); cm = cam('Guitar', X)
    pic(ax[0], Rn.render(X, cm), '(a) A splat scene'); from scipy.spatial import cKDTree
    e = np.linspace(-.021, .021, 85)
    for h, l, c in (('spz', 'SPZ', B), ('sog', 'SOG', O), ('compressed.ply', 'comp. PLY', G)):
        Z = io.convert(X, h); j = np.arange(n) if h == 'spz' else cKDTree(X[:, :3]).query(Z[:, :3], workers=-1)[1]; i = np.random.default_rng(0).permutation(len(Z))[:1500]
        if h == 'sog': ax[1].scatter(i / n, j[i] / n, s=.8, color=c, linewidths=0, rasterized=True)
        d = (Z[:, C] - X[j][:, C]).ravel(); ax[2].hist(d, e, histtype='step', color=c, label=l, lw=1, density=True)
        b = lambda a: np.ascontiguousarray(a).view(np.uint32) & 1
        ax[3].bar(l, 100 * float((b(Z[:, C]) != b(X[j][:, C])).mean()), color=c, width=.6); print(h, np.quantile(np.abs(d), [.5, .99, .999]))
    ax[1].set(xlabel='row in the SOG file', ylabel='row in the old file', title='(b) Order', xticks=[0, .5, 1], yticks=[0, .5, 1]); ax[2].set(xlabel='change of base colour', ylabel='density', title='(c) Rounding'); ax[2].set_yscale('log'); ax[2].set_ylim(.3, 3e3); ax[2].legend(handlelength=1, loc='upper right', fontsize=6, bbox_to_anchor=(1.12, 1.03), labelspacing=.2)
    ax[3].axhline(50, color='k', lw=.6, ls='--'); ax[3].set(ylabel='last bits changed (%)', title='(d) Lowest bit', ylim=(0, 62)); ax[3].set_xticks(range(3), ['SPZ', 'SOG', 'comp.\nPLY']); out(f, 'fig_formats')
def qim():
    """lattices for bit 0 and bit 1, the vote of a value, the total of many votes"""
    f, ax = plt.subplots(1, 3, figsize=(7.1, 1.75)); f.subplots_adjust(wspace=.32); s = .1; d = .3; x = np.arange(-1, 4) * s
    a = ax[0]
    for b, c, y in ((0, B, 1), (1, O, 0)):
        L = (x + (b / 2 + d) * s); L = L[(L > 0) & (L < .3)]; a.hlines(y, 0, .3, color='#bbbbbb', lw=.6); a.plot(L, L * 0 + y, 'o' if b == 0 else 's', color=c, ms=5)
    v = .108; a.plot([v], [.5], 'k*', ms=7); a.annotate('', (.13, .93), (v, .54), arrowprops=dict(arrowstyle='->', lw=.8, color=B)); a.annotate('', (.08, .07), (v, .46), arrowprops=dict(arrowstyle='->', lw=.8, color=O)); a.text(v + .012, .43, 'value $c$', fontsize=7)
    a.set_yticks([1, 0], ['bit 0', 'bit 1']); a.set(ylim=(-.35, 1.35), xlabel='base colour', title='(a) Two shifted lattices'); a.annotate('', (.13, 1.2), (.23, 1.2), arrowprops=dict(arrowstyle='<->', lw=.6)); a.text(.18, 1.23, '$s$', ha='center', fontsize=8)
    t = np.linspace(0, .3, 400); a = ax[1]; w = np.cos(2 * np.pi * (t / s - d)); a.plot(t, w, color='k', lw=1); a.fill_between(t, 0, w, where=w > 0, color=B, alpha=.35, lw=0); a.fill_between(t, 0, w, where=w < 0, color=O, alpha=.35, lw=0); a.axhline(0, color='k', lw=.4); a.set(xlabel='base colour', ylabel='vote', title='(b) Vote of one value', yticks=[-1, 0, 1]); a.text(.13, .3, '0', ha='center', color=B, fontsize=9, weight='bold'); a.text(.18, -.45, '1', ha='center', color=O, fontsize=9, weight='bold')
    X = io.load('Guitar', False); g = V.choose_grid(X[:, :3]); k = V.size(X[:, :3], g, 'quiet'); m = message(k // 8 - 32); y = V.write_quiet(K, X[:, :3], X[:, C], m, g, k); a = ax[2]; e = np.linspace(-3.2, 3.2, 65)
    for key, l, c in ((K, 'right key', G), (bytes(32), 'wrong key', GR)): S, v = V.totals(key, X[:, :3], y, g, k, .06); a.hist(S / np.sqrt(v), e, histtype='stepfilled' if key == K else 'step', color=c, alpha=.75 if key == K else 1, label=l, density=True)
    a.set(xlabel=r'total $S_j/\sqrt{v_j}$', ylabel='density', title='(c) Totals over about 160 values'); a.set_ylim(0, a.get_ylim()[1] * 1.3); a.legend(ncol=2, loc='upper center', handlelength=1); out(f, 'fig_qim')
def quiet():
    """where the quiet mode makes its changes"""
    nm = 'Relic'; X = io.load(nm, False); Q, c = X[:, :3], X[:, C]; g = V.choose_grid(Q); k = V.size(Q, g, 'quiet'); m = message(k // 8 - 32); y = V.write_quiet(K, Q, c, m, g, k); q, up, dn = V.costs(Q, c); w = np.minimum(up, dn); ch = np.abs(V.level(y) - q) > .5; cm = cam(nm, X, 0, 480)
    f, ax = plt.subplots(1, 4, figsize=(7.1, 1.95), gridspec_kw=dict(width_ratios=[1, 1, 1, 1.15])); f.subplots_adjust(wspace=.08); pic(ax[0], Rn.render(X, cm), '(a) Scene')
    def paint(col): Z = X.copy(); Z[:, C] = (col - .5) / .28209479; return Rn.render(Z, cm)
    r = np.argsort(np.argsort(w.min(1))) / len(w); pic(ax[1], paint(plt.cm.cividis(1 - r)[:, :3]), '(b) Cheap places (yellow)')
    pic(ax[2], paint(np.where(ch.any(1)[:, None], np.array([[.84, .37, 0]]), np.array([[.88, .88, .88]]))), '(c) Changed splats'); a = ax[3]; e = np.logspace(np.log10(w.min()) - .05, np.log10(w[w < 1e8].max()) + .05, 50); a.hist(w.ravel(), e, color='#bbbbbb', label='all values'); a.hist(w[ch], e, color=O, label='changed'); a.set_xscale('log'); a.set_yscale('log'); a.set(xlabel='price of a change', title='(d) Prices', ylabel='number of values'); a.yaxis.tick_right(); a.yaxis.set_label_position('right'); a.spines['right'].set_visible(True); a.spines['left'].set_visible(False); a.legend(loc='upper left', handlelength=1, fontsize=6); a.set_ylim(top=a.get_ylim()[1] * 20)
    print('changed splats', ch.any(1).mean(), 'values', ch.mean()); out(f, 'fig_quiet')
def views():
    f = plt.figure(figsize=(7.1, 7.0)); gs = f.add_gridspec(2, 1, hspace=.12); L = [NAMES[:6], NAMES[6:]]
    for u, N in enumerate(L):
        g = gs[u].subgridspec(3, 12, wspace=.06, hspace=.03); left = 6 - len(N)      # a shorter row is centred
        for j, nm in enumerate(N):
            z = np.load(os.path.join(RES, 'views_%s.npz' % nm))
            for i, (k, l) in enumerate((('clean', 'Original'), ('full', 'Full mode'), ('quiet', 'Quiet mode'))):
                a = f.add_subplot(g[i, left + 2 * j:left + 2 * j + 2]); pic(a, z[k], nm if i == 0 else None)
                if j == 0: a.set_ylabel(l)
    out(f, 'fig_views')
LIM = 1.12                       # smallest signal-to-noise ratio of the totals that the code can still decode
def model():
    r = res('model'); f, ax = plt.subplots(1, 3, figsize=(7.1, 1.9)); f.subplots_adjust(wspace=.36); a = ax[0]
    for z, c, m in zip(r['theta'], (Y, B, G), 'o^s'): a.plot(z['t'], z['ok'], '-' + m, color=c, ms=2.5, lw=.9, label='$k=%s$' % f"{z['k']:,}".replace(',', '{,}'))
    a.axvline(LIM, color='k', lw=.6, ls='--'); a.set(xlabel=r'ratio $\theta$', ylabel='messages read', title='(a) Limit of the code'); a.legend(fontsize=6, loc='lower right')
    M = np.linspace(.6, 1.7, 100); p = 2 * M**2 / (2 * M**2 + LIM**2); sg = [next(z for z in np.arange(0, 1, .001) if M0 * np.sqrt(2) * (q := np.exp(-2 * np.pi**2 * (z * V.LEVEL / .06)**2)) / np.sqrt(1 - q * q + 1e-12) < LIM) for M0 in M]
    for a, key, x, th, l, t in ((ax[1], 'del', 'p', p, 'deleted splats (%)', '(b) Deletion'), (ax[2], 'noise', 'z', sg, 'colour noise (levels)', '(c) Colour noise')):
        q = 100 if key == 'del' else 1; Ms = sorted({w['M'] for w in r[key]}); 
        for M0 in Ms:
            for x0 in sorted({w[x] for w in r[key]}): v = np.mean([w['ok'] for w in r[key] if w['M'] == M0 and w[x] == x0]); a.scatter([M0], [q * x0], s=9, marker='o', facecolors=B if v == 1 else ('white' if v > 0 else 'none'), edgecolors=B if v > 0 else 'none', linewidths=.6); v == 0 and a.scatter([M0], [q * x0], s=6, marker='x', color=O, linewidths=.6)
        a.plot(M, q * np.array(th), color='k', lw=1); a.set(xlabel='margin $M$', ylabel=l, title=t)
    from matplotlib.lines import Line2D; ax[1].legend([Line2D([], [], marker='o', ls='', color=B, ms=3), Line2D([], [], marker='o', ls='', color=B, mfc='white', ms=3), Line2D([], [], marker='x', ls='', color=O, ms=3), Line2D([], [], color='k', lw=1)], ['always', 'sometimes', 'never read', 'theory'], fontsize=6, loc='upper left', ncol=2, frameon=True, framealpha=1, edgecolor='none', handlelength=1.2, columnspacing=.8, handletextpad=.3, borderpad=.1); ax[1].set_ylim(17, 119); ax[1].set_yticks([20, 40, 60, 80, 100]); out(f, 'fig_model')
def capacity():
    N = [n for n in NAMES if os.path.exists(os.path.join(RES, 'cap_%s.json' % n))]; r = {n: res('cap_' + n) for n in N}; f, ax = plt.subplots(1, 3, figsize=(7.1, 2.05), gridspec_kw=dict(width_ratios=[1.45, 1, 1])); f.subplots_adjust(wspace=.33); a = ax[0]
    for k, l, c, m, z in (('direct', 'as written', 'k', 'o', 6.5), ('spz', 'SPZ', B, 'o', 5.4), ('sog', 'SOG', O, 's', 4), ('cply', 'comp. PLY', G, '^', 3.4), ('del30', '30% deleted', P, 'D', 2.6), ('del50', '50% deleted', Y, 'x', 2.6)): a.plot([q['q'] for q in r[N[0]]['load']], [100 * np.mean([r[n]['load'][i][k] for n in N]) for i in range(8)], '-' + m, color=c, ms=z, mfc='white' if k == 'direct' else c, lw=.9, label=l)
    a.axvline(.5, color=GR, lw=.6, ls='--'); a.set(xlabel='load $q$', ylabel='scenes read exactly (%)', title='(a) Full mode', ylim=(-5, 108), xlim=(.26, 1.03), xticks=[.3, .4, .5, .6, .7, .8, .9, 1]); lg = a.legend(fontsize=6, loc='lower left', labelspacing=.3, handlelength=1.6, frameon=True, framealpha=1, edgecolor='none', borderpad=.1); [h.set_markersize(3.2) for h in lg.get_lines()]
    a = ax[1]
    for M, c, m in ((.7, G, 'o'), (1.0, B, '^'), (1.3, O, 's')):
        v = [20, 40, 80, 160, 320, 640]; w = [[q['changed'] * 100 for n in N for q in r[n]['quiet'] if q['v'] == x and q['margin'] == M] for x in v]; a.plot(v, [np.mean(x) for x in w], '-' + m, color=c, ms=3, lw=.9, label='$M=%.1f$' % M)
    a.set_xscale('log'); a.set_xticks(v, v); a.minorticks_off(); a.set(xlabel='values per coded bit $v$', ylabel='values changed (%)', title='(b) Quiet mode', ylim=(0, None)); a.legend(fontsize=6); a = ax[2]
    for n, c, m in zip(N, (B, O, G, P, Y), 'o^sDv'): a.plot([q['e'] for q in r[n]['grid']], [q['bytes'] / 1000 for q in r[n]['grid']], '-', color=c, lw=.9, label=n); [a.plot(q['e'], q['bytes'] / 1000, m, color=c, ms=3.2 if q['chain'] else 6, mfc=c if q['chain'] else 'white', zorder=2 if q['chain'] else 5) for q in r[n]['grid']]
    a.set_xticks(range(-2, 4), ['1/4', '1/2', '1', '2', '4', '8']); a.set(xlabel='cell size / chosen cell size', ylabel='message (kB)', title='(c) Cell size'); a.set_ylim(0, a.get_ylim()[1] * 1.45); a.legend(fontsize=6, ncol=2, loc='upper right', columnspacing=.8, handlelength=1.2); out(f, 'fig_capacity')
def detection():
    r = {n: res('det_' + n) for n in NAMES}; f, ax = plt.subplots(1, 2, figsize=(7.1, 2.15), gridspec_kw=dict(width_ratios=[1.7, 1])); f.subplots_adjust(wspace=.24); a = ax[0]; x = np.arange(len(NAMES))
    for i, (k, l, c) in enumerate((('full', 'full mode', O), ('sparse', 'plain QIM, same message', Y), ('quiet', 'quiet mode', B))): a.bar(x + (i - 1) * .27, [r[n][k]['auc'] for n in NAMES], .25, color=c, label=l, bottom=0); a.plot(x + (i - 1) * .27, [r[n][k]['auc10'] for n in NAMES], '_', color='k', ms=5, mew=1, label='ten blocks together' if i == 2 else None)
    a.axhline(.5, color='k', lw=.6, ls='--'); a.set_xticks(x, NAMES, rotation=35, ha='right'); a.set(ylim=(.4, 1.02), ylabel='AUC', title='(a) All scenes'); h, l = a.get_legend_handles_labels(); a.legend(ncol=4, loc='upper center', bbox_to_anchor=(.5, 1.32), columnspacing=1, handlelength=1); a = ax[1]; m = ['votes_20', 'votes_40', 'votes_80', 'quiet', 'votes_320']; v = [20, 40, 80, 160, 320]
    for n in NAMES: a.plot(v, [r[n][q]['auc'] for q in m], '-o', ms=2, lw=.8, color=B if n not in HARD else O, alpha=.8)
    a.set_xscale('log'); a.set_xticks(v, v); a.minorticks_off(); a.axhline(.5, color='k', lw=.6, ls='--'); a.set(xlabel='values per coded bit $v$', title='(b) Quiet mode, message size', ylim=(.4, 1.02)); a.plot([], [], '-o', ms=2, color=B, label='other scenes'); a.plot([], [], '-o', ms=2, color=O, label=', '.join(HARD)); a.legend(fontsize=6); out(f, 'fig_detection')
HARD = ('Apartment', 'Lizard', 'Truck')
def phase():
    r = res('sec_Guitar'); f, ax = plt.subplots(1, 3, figsize=(7.1, 1.75)); f.subplots_adjust(wspace=.35); x = np.arange(51) / 50
    for a, k, t, c in ((ax[0], 'fixed', '(a) Steps without keyed shift', O), (ax[1], 'hidden', '(b) Steps with keyed shift', B)): a.stairs(r['full']['phase'][k], x, fill=True, color=c, alpha=.8, label='hidden message'); a.stairs(r['full']['phase']['clean'], x, color='k', lw=.8, label='original'); a.set(xlabel='position inside a step', ylabel='relative frequency', title=t, ylim=(0, 31 if k == 'fixed' else 2.3)); a.legend(loc='upper center', ncol=2, columnspacing=1, handlelength=1, fontsize=6)
    X = io.load('Guitar', False); g = V.choose_grid(X[:, :3]); k = V.size(X[:, :3], g, 'full'); y = V.hide(K, X[:, :3], X[:, C], message(k // 8 - 32), 'full', g); z = lambda q: V.totals(q, X[:, :3], y, g, k, .1); S0, v0 = z(K); A = []
    for b in range(256): q = bytearray(K); q[b // 8] ^= 1 << b % 8; S, v = z(bytes(q)); w = (v > 0) & (v0 > 0); A.append(100 * ((S < 0) == (S0 < 0))[w].mean())
    a = ax[2]; a.scatter(range(256), A, s=4, color=B, linewidths=0); a.axhline(50, color='k', lw=.6, ls='--'); a.axhline(100, color=G, lw=1); a.text(250, 97, 'right key', color=G, ha='right', va='top', fontsize=7); a.text(250, 56, 'one key bit wrong', color=B, ha='right', fontsize=7); a.set(xlabel='changed key bit', ylabel='equal coded bits (%)', title='(c) Key sensitivity', ylim=(40, 104)); out(f, 'fig_phase')
def search():
    r = res('speed'); N = list(r); f, ax = plt.subplots(1, 2, figsize=(7.1, 1.95)); f.subplots_adjust(wspace=.25); a = ax[0]; x = np.arange(len(N))
    a.semilogy(x, [r[n]['full']['z'] for n in N], 'o', color=O, ms=4, label='full mode'); a.semilogy(x, [r[n]['quiet']['z'] for n in N], 's', color=B, ms=4, label='quiet mode'); a.semilogy(x, [max(r[n]['clean_z'], .5) for n in N], 'x', color=GR, ms=4, label='nothing hidden'); a.set_xticks(x, N, rotation=35, ha='right'); a.set(ylabel='highest score', title='(a) Finding the settings with the key', ylim=(.5, 6000)); a.legend(ncol=3, loc='upper center', handletextpad=.1, columnspacing=.8); a = ax[1]; n = [r[q]['n'] / 1e6 for q in N]
    for m, k, l, c, s in (('full', 'write', 'write, full', O, 'o'), ('quiet', 'write', 'write, quiet', B, 's'), ('full', 'read', 'read', G, '^'), ('full', 'search', 'search', GR, 'x')): a.loglog(n, [r[q][m][k] for q in N], '-' + s, ms=3, lw=.8, color=c, label=l)
    a.set(xlabel='million splats', ylabel='time (s)', title='(b) Time'); a.legend(fontsize=6, ncol=2); out(f, 'fig_speed')
if __name__ == '__main__':
    for n in sys.argv[1:] or ('formats', 'qim', 'quiet', 'views', 'model', 'capacity', 'detection', 'phase', 'search'): globals()[n](); print(n, flush=True)
