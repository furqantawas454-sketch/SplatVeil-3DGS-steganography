"""Downloads the eleven public test scenes into data/ (about 250 MB) and runs a quick test on Guitar."""
import hashlib, os, urllib.request
import numpy as np
import splatio as io, splatveil as V
RAW, LFS = 'https://raw.githubusercontent.com/', 'https://media.githubusercontent.com/media/'
PC = 'playcanvas/engine/%s/examples/assets/splats/'
SCENES = {                                                          # file: (address, first 16 digits of SHA-256)
    'guitar.ply': (RAW + PC % 'v1.70.0' + 'guitar.ply', '30a160da4e036d1d'),
    'biker.ply': (RAW + PC % 'v1.70.0' + 'biker.ply', '39d7404235e030c2'),
    'skull.ply': (RAW + PC % 'v2.10.0' + 'skull.ply', '648530dbd6b1801d'),
    'apartment.sog': (RAW + PC % 'main' + 'apartment.sog', '961aad67c47e6ee2'),
    'hotel-culpture.compressed.ply': (RAW + PC % 'main' + 'hotel-culpture.compressed.ply', '0a8235ddc3d5d936'),
    'gs_Skull.splat': (RAW + 'BabylonJS/Assets/master/splats/gs_Skull.splat', '9e8454a952f09c35'),
    'Halo_Believe.splat': (RAW + 'BabylonJS/Assets/master/splats/Halo_Believe.splat', '728e7796cdeb96f1'),
    'hornedlizard.spz': (RAW + 'nianticlabs/spz/main/samples/hornedlizard.spz', 'a076ca6aeb9f1a8f'),
    'racoonfamily.spz': (RAW + 'nianticlabs/spz/main/samples/racoonfamily.spz', '2e068d893730955c'),
    'truck.ksplat': (LFS + 'saemranian/saemranian.github.io/main/assets/data/truck_high.ksplat', '4d2d48b0cc9cf328'),
    'garden.ksplat': (LFS + 'Splattr-app/gaussian-converter/main/converter_core/test_data/garden.ksplat', '657430e0ce7d3662'),
}
os.makedirs(io.DATA, exist_ok=True)
for name, (url, digest) in SCENES.items():
    path = os.path.join(io.DATA, name)
    if not os.path.exists(path):
        print('downloading', name, flush=True)
        urllib.request.urlretrieve(url, path)
    with open(path, 'rb') as f:
        if hashlib.sha256(f.read()).hexdigest()[:16] != digest: print('warning:', name, 'differs from the file used in the paper')

X = io.load('Guitar', False)
P, c, key, text = X[:, :3], X[:, io.C], os.urandom(32), b'Hello from a guitar.'
for mode in V.STEP:
    Y = X.copy(); Y[:, io.C] = V.hide(key, P, c, text, mode)
    Z = io.convert(Y, 'sog')                                        # new order, rounded numbers
    score, m, g, k = V.search(key, Z[:, :3], Z[:, io.C])[0]
    print(mode, 'mode after SOG:', V.read(key, Z[:, :3], Z[:, io.C], g, k, V.STEP[m]))
