# Review viewer

A page that spins every model in `models/` in your browser, with a brushed body and a mirror bar. Nothing is uploaded or hosted: it runs from your own computer.

## Open it

You need Python 3 (no installs) and, once, Git LFS so the model files are real files and not placeholders (`brew install git-lfs`, then `git lfs install`).

From the repository folder, after pulling the latest:

```
python tools/viewer.py
```

Your browser opens on the viewer. Stop it with Ctrl+C.

**On your phone:** run `python tools/viewer.py --lan` instead. It prints a line like `http://192.168.1.20:8000/viewer/`. Open that on the phone while it is on the same Wi-Fi as the computer.

After a `git pull` brings new models, reload the page; the list rebuilds itself. Pick a model from **Models** (on a phone, the button top left).

## What you can do

- Drag to turn, pinch or scroll to zoom, two fingers or right-drag to move.
- **Finish**: as designed, all brushed, or all mirror, to judge each finish on its own.
- **View**: front, side, top, three-quarter. **Spin** toggles the turntable. **Light / dark** changes the backdrop.
- The top right shows the size, weight at 925 and whether it needs a hallmark, read from the weight file beside the model.

## How it picks the finish

A mesh, or a material, whose name contains `bar`, `mirror` or `polish` is shown as mirror polish. Everything else is the brushed body. The current pipeline (B5a) writes one mesh per piece, so today every model shows all brushed, and the page says so. Exporting the bar as its own named mesh is listed as a follow-up on the B6 pull request.

## Files

| Path | What it is |
| --- | --- |
| `viewer/index.html`, `viewer.js`, `style.css` | The page |
| `viewer/vendor/three/` | three.js 0.170 (MIT), copied in so it works offline |
| `tools/viewer.py` | Serves the page and builds the model list from `models/**/*.glb` |
| `viewer/models.json` | The model list. Generated, not committed. `python tools/viewer.py --manifest` writes it for a static host |

## Hosting

Not hosted anywhere. The repository is private, so putting this on a public address is Matt's call.
