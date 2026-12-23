# SplatVeil: hiding encrypted messages in 3D Gaussian splatting scenes

Code for the paper *Order-Free Steganography in 3D Gaussian Splatting Scenes: Exact Recovery of Encrypted Messages after Format Conversion* (Furqan Ahmad).

SplatVeil hides a message in the base colours of a finished splat scene. The message can be read again after the scene was converted to SPZ, SOG (Spatially Ordered Gaussians) or compressed PLY (Polygon File Format), sorted, cropped or thinned out. The receiver needs only the file and the key.

* AES-256-GCM protects the message; a wrong or changed message is never returned
* The place of each bit follows from the key and the position of the splat, not from its row in the file
* **Full mode**: kilobytes of data, easy to detect
* **Quiet mode**: short messages, about 6% of the colour values change by one 8-bit level

## Quick use

```python
import splatveil as V, splatio as io
X = io.visible(io.read_ply('scene.ply'))             # without fully transparent splats; (n, d) floats: position, scales, rotation, opacity, base colour, SH
P, c = X[:, :3], X[:, io.C]
X[:, io.C] = V.hide(key, P, c, b'my message', 'quiet')   # key: 32 secret bytes; mode: 'quiet' or 'full'
io.write_ply('scene_out.ply', X)                     # convert, sort or crop this file as you like

score, mode, g, k = V.search(key, P2, c2)[0]         # P2, c2: positions and colours of the received file
text = V.read(key, P2, c2, g, k, V.STEP[mode])       # the message, or None
```

`V.room(P, V.choose_grid(P), mode)` gives the largest message size in bytes.

## Requirements and running

Python 3.10 or newer, then `pip install -r requirements.txt`. The conversion tests use Node.js and the PlayCanvas tool:

```
npm install --prefix tool @playcanvas/splat-transform@3.13.1
```

`./run_all.sh` runs everything. Script 00 downloads the scenes (about 250 MB) into `data/`. The measured values of the paper are in `results/`, so `12_tables.py` can be run without repeating the experiments. The key in `common.py` is for tests only.

## Files

| File | Purpose |
|---|---|
| `splatveil.py` | The method: addresses, encryption, code, two writers, reader, search |
| `splatio.py` | PLY reader and writer, format conversion |
| `detect.py` | The detector: features and classifier |
| `render.py` | CPU renderer for the pictures |
| `common.py` | Test key, cameras, PSNR, SSIM, helper functions |

## Scripts, figures and tables

| Script | Produces |
|---|---|
| `00_download_scenes.py` | Test scenes and a quick test |
| `01_scenes_and_quality.py SCENE` | Table 1 (scenes), Table 2 (quality), pictures of Fig. 7 |
| `02_conversion.py SCENE` | Table 3 (format conversion) |
| `03_edits.py SCENE` | Table 4 (edited files) |
| `04_detection.py SCENE` | Table 7 (detection), Table 11 (parts of the price), data for Fig. 9 |
| `05_unseen_scenes.py` | Table 9 (detector trained on other scenes), after script 04 for all scenes |
| `06_security.py SCENE` | Table 6 (wrong keys), data for Fig. 8 |
| `07_capacity.py SCENE` | Data for Fig. 10 |
| `08_speed.py` | Table 12, data for Fig. 11 |
| `09_model.py` | Section 5, data for Fig. 6 |
| `10_rounded_originals.py` | Table 8 (rounded originals) |
| `13_low_bits.py SCENE` | Section 6.3, test with 16 low bits |
| `11_figures.py` | Figs. 1, 2 and 5 to 11 |
| `12_tables.py` | LaTeX files of the measured tables, written to `paper/` |

Figures 3 and 4 are drawn in LaTeX. Tables 5, 10 and 13 use values from the cited papers next to ours.

## Test scenes

Guitar, Biker, Relic, Hotel and Apartment: PlayCanvas engine (Apartment by Stéphane Agullo, CC BY 4.0). Skull and Halo: BabylonJS Assets. Lizard and Racoon: Niantic SPZ samples. Truck: Tanks and Temples. Garden: Mip-NeRF 360. The scenes are not included here; please follow the licences of their owners.

## Limits

The full mode can be detected easily, and the quiet mode can be detected in some scenes, so test your scene with `detect.py` first. Never publish the original scene. Rotating or scaling the scene, or colour noise of about one level, destroys the message.

## License

MIT, see `LICENSE`.
