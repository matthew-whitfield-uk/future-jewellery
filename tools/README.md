# Model pipeline

One command turns a piece's parametric script into every file a review needs.

## Set up once

You need Python 3.10 to 3.13 and git.

```
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install -r tools/requirements.txt
```

The first install downloads CadQuery and OpenCascade, a few hundred MB.

## Build a piece

From the repository root, with the virtual environment active:

```
python tools/build.py models/_sample
```

That reads `models/_sample/model.py` and writes, next to it:

| File | What it is for |
| --- | --- |
| `sample.step` | The exact solid. Open and edit in Plasticity; send to makers. |
| `sample.stl` | Mesh in millimetres, for resin printing. |
| `sample.glb` | Mesh for the browser viewer (glTF convention: metres, Y up). |
| `weight.json` | Volume in mm3, weight in grams at 925, bounding box, whether it needs a hallmark, the parameters used and the design-language version. |
| `renders/sample-front.png`, `-side`, `-top`, `-three-quarter` | Review stills, 1200 px square, all at one scale with a 10 mm bar. |

Other forms:

```
python tools/build.py --all                # every piece in models/
python tools/build.py models/x --no-renders  # faster, skips the PNGs
```

Weight comes from the exact solid, not the mesh. The mesh volume is also in `weight.json` as a cross-check. Density is defined once, in `tools/pipeline/material.py`.

Rebuilding an unchanged model gives byte-identical STEP, STL, GLB and `weight.json`, so a diff only shows real changes.

## Test it

```
python -m unittest discover -s tools/tests -v
```

The tests include the 10 x 10 x 10 mm cube, which must report 1000 mm3 and 10.36 g.

## Writing a model

Each piece is a folder `models/<piece>/` with a `model.py` that defines:

```python
NAME = "monolith"                  # used in output file names
DESIGN_LANGUAGE_VERSION = "0.1"    # the spec/design-language.md version it follows
PARAMS = {"width": 10.0, ...}      # defaults, in millimetres
VARIANTS = {                        # optional; one output set per variant
    "monolith-uk-n": {"ring_size": "N"},
    "monolith-uk-r": {"ring_size": "R"},
}

def build(**params):               # returns one CadQuery solid
    ...
```

- Millimetres. Z is up. The front of the piece faces -Y.
- `build()` must return exactly one solid. The pipeline stops if it gets more, or an invalid one.
- With one variant, the weight file is `weight.json`. With several, each variant gets `<variant>.weight.json`.
- `models/_sample/model.py` is a working example.
- Optional: `mirror_region(**params)` returns a function that takes an (n, 3) array of points in mm and says which are in the mirror-polished zone (the bar and its lips). The GLB then holds two meshes, `body` and `bar`, and the viewer shows two finishes. STEP, STL and weight are unaffected. `models/monolith/variants/model.py` uses it.

## Renders

Renders come from a small software renderer in `tools/pipeline/render.py` (numpy, no GPU), so they look the same on any machine. Views: front (looking at the -Y face), side (the +X face), top, and three-quarter from front right and above. They are stills for a quick read on a phone; the browser viewer (B6) is for spinning and materials.

## Studio stills

`tools/studio/` makes the nicer review pictures: brushed body, mirror bar, soft studio light, every piece at one scale. It drives headless Chromium with three.js, so it needs Node, the `playwright` package and the three.js copy that comes with the viewer (B6).

```
node tools/studio/shoot.mjs --three viewer/vendor/three --out models/x/studio --views hero,front,top models/x/*.glb
node tools/studio/shoot.mjs --three viewer/vendor/three --out models/x/studio --views hero --bg dark models/x/*.glb
python tools/studio/contact_sheet.py models/x
```

These are for looking at. They are not byte-for-byte repeatable across machines the way the pipeline renders are.

## Binary files

STEP, STL and GLB files are meant to live in Git LFS. See `docs/git-lfs.md`.
