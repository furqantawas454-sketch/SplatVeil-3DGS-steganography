"""Scenes as float32 arrays (N, 14 or more): x y z, 3 scales, 4 rotation, opacity, 3 base colours, then SH. Conversion with splat-transform."""
import os, subprocess, tempfile
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__)); DATA = os.environ.get('SPLAT_DATA', os.path.join(ROOT, 'data'))
TOOL = os.environ.get('SPLAT_TOOL', os.path.join(ROOT, 'tool/node_modules/.bin/splat-transform')); C = slice(11, 14)
SCENES = dict(Guitar='guitar.ply', Biker='biker.ply', Skull='gs_Skull.splat', Relic='skull.ply', Halo='Halo_Believe.splat', Apartment='apartment.sog', Lizard='hornedlizard.spz',
              Racoon='racoonfamily.spz', Hotel='hotel-culpture.compressed.ply', Truck='truck.ksplat', Garden='garden.ksplat')
def names(d): return ['x', 'y', 'z', 'scale_0', 'scale_1', 'scale_2', 'rot_0', 'rot_1', 'rot_2', 'rot_3', 'opacity', 'f_dc_0', 'f_dc_1', 'f_dc_2'] + ['f_rest_%d' % i for i in range(d - 14)]
def read_ply(p):
    with open(p, 'rb') as f: b = f.read()
    e = b.index(b'end_header\n') + 11; h = b[:e].decode().split('\n'); n = [int(l.split()[2]) for l in h if l.startswith('element vertex')][0]
    q = [l.split()[2] for l in h if l.startswith('property float ')]; ix = {a: i for i, a in enumerate(q)}
    return np.ascontiguousarray(np.frombuffer(b, '<f4', n * len(q), e).reshape(n, -1)[:, [ix[a] for a in names(14 + sum(a.startswith('f_rest') for a in q))]])
def write_ply(p, X):
    h = 'ply\nformat binary_little_endian 1.0\nelement vertex %d\n' % len(X) + ''.join('property float %s\n' % a for a in names(X.shape[1])) + 'end_header\n'
    with open(p, 'wb') as f: f.write(h.encode()); f.write(np.ascontiguousarray(X).astype('<f4').tobytes())
def tool(*a): subprocess.run([TOOL, '-w', *a], check=True, capture_output=True)
def convert(X, *formats, actions=()):
    """write X as PLY, pass it through the formats one after the other, and read the result as PLY"""
    with tempfile.TemporaryDirectory() as t:
        a = t + '/a.ply'; write_ply(a, X)
        for i, f in enumerate(formats): m, r = t + '/m.' + f, t + '/r%d.ply' % i; tool(a, *(actions if i == 0 else ()), m); tool(m, r); a = r
        return read_ply(a)
def visible(X): return X[X[:, 10] > -np.log(509)]           # drops splats whose opacity is below 1/510: 8-bit formats store it as 0, and SOG then loses their colour
def load(name, sh=True):
    c = os.path.join(DATA, name + '.npy')
    if not os.path.exists(c):
        with tempfile.TemporaryDirectory() as t: tool(os.path.join(DATA, SCENES[name]), t + '/a.ply'); X = read_ply(t + '/a.ply')
        np.save(c, X[np.isfinite(X).all(1)])
    X = np.load(c, mmap_mode='r'); return np.ascontiguousarray(visible(X if sh else X[:, :14]))
