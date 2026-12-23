import json, os, sys, numpy as np, splatveil as V, splatio as io, render as Rn
ROOT = io.ROOT; RES = os.path.join(ROOT, 'results'); FIG = os.path.join(ROOT, 'figures'); os.makedirs(RES, exist_ok=True); os.makedirs(FIG, exist_ok=True)
K = bytes(range(32)); NAMES = list(io.SCENES); MODES = ('full', 'quiet'); C = io.C
SOURCE = dict(Guitar='PLY', Biker='PLY', Skull='SPLAT', Relic='PLY', Halo='SPLAT', Apartment='SOG', Lizard='SPZ', Racoon='SPZ', Hotel='comp. PLY', Truck='KSPLAT', Garden='KSPLAT')
# camera: direction, up vector, distance, field of view, upward shift (distance and shift in units of the scene radius)
CAM = dict(Skull=((.45, -.25, 1), (0, -1, 0), 4.0, 45, .42), Guitar=((1, -.1, .25), (0, -1, 0), 7.5, 45, 1.0), Biker=((-1, -.1, .35), (0, -1, 0), 3.6, 45, 0),
           Lizard=((.6, .5, .6), (0, 1, 0), 2.1, 50, 0), Racoon=((.25, .12, 1), (0, 1, 0), 2.1, 50, .17), Relic=((0, -.1, 1), (0, -1, 0), 3.7, 45, .42), Halo=((0, -.3, 1), (0, -1, 0), 3.2, 45, 0),
           Apartment=((0, 0, 0), (0, -1, 0), 0, 65, 0), Hotel=((0, -.25, 1), (0, -1, 0), .5, 60, -.1), Truck=((0, -.35, 1), (0, -1, 0), .48, 60, 0), Garden=((-1, -.9, -1), (0, -1, 0), 1.6, 55, 0))
def save(name, obj): json.dump(obj, open(os.path.join(RES, name + '.json'), 'w'), indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o))
def res(name): return json.load(open(os.path.join(RES, name + '.json')))
def cam(name, X, turn=0, size=480):
    d, up, dist, fov, shift = CAM[name]; Y = X[::max(1, len(X) // 200000), :3]; c = np.median(Y, 0); s = np.median(np.linalg.norm(Y - c, axis=1)); c = c + shift * s * np.array(up, float); t = np.radians(turn); d = np.array(d, float)
    if dist == 0: a = np.array([np.sin(t), -up[1] * d[1], np.cos(t)]); return Rn.look(c, c + a, up, size, size, fov)      # inside a room, looking outwards
    d = np.array([np.cos(t) * d[0] + np.sin(t) * d[2], d[1], -np.sin(t) * d[0] + np.cos(t) * d[2]])
    return Rn.look(c + d / np.linalg.norm(d) * s * dist, c, up, size, size, fov)
def psnr(a, b): m = ((a.astype(float) - b)**2).mean(); return 99.0 if m == 0 else 10 * np.log10(1 / m)
def ssim(a, b):
    from skimage.metrics import structural_similarity as f; return f(a, b, channel_axis=2, data_range=1.0)
def message(n, seed=0): return np.random.default_rng([seed, n]).bytes(n)
def spz_colour(c): return V.value(np.round(V.level(c))).astype(np.float32)       # what SPZ keeps of a base colour
