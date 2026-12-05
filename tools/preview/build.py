#!/usr/bin/env python3
"""Pack built models into a 3D preview page that can be published as a private page.

    python tools/preview/build.py models/monolith --out /tmp/preview
    python tools/preview/build.py models/monolith --out /tmp/preview --only monolith-signet-across monolith-signet-orbit

Writes index.html and one <variant>.json per model into --out. The page lists
the models, spins the chosen one, and shows the mesh named "bar" as mirror
polish and everything else as brushed, like the review viewer (B6). It differs
from the viewer in one way: it needs no local server, so it can be opened from
a link on a phone.

Each model's GLB goes into a .json file as base64, because the hosting used
for these pages serves .json but not .glb. three.js loads from a CDN, so the
page needs a network connection.

Optional: a preview.json in the model folder, to name and group the models:

    {"title": "Monolith ring", "heading": "Monolith ring, round 2", "intro": "The square signet, round 2.",
     "models": {"monolith-signet-across": {"name": "Across", "line": "Centred, across the finger.",
                                           "group": "Your picks", "note": ""}}}

Models listed there come first, in that order. Without it every GLB in the
folder is shown under its file name.
"""
from __future__ import annotations

import argparse
import base64
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def weight_of(folder: Path, variant: str) -> dict:
    for name in (f"{variant}.weight.json", "weight.json"):
        path = folder / name
        if path.exists():
            return json.loads(path.read_text())
    return {}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path, help="a built piece folder, e.g. models/monolith")
    parser.add_argument("--out", type=Path, required=True, help="where to write the page")
    parser.add_argument("--only", nargs="*", help="variant names to include (default: all)")
    args = parser.parse_args(argv)

    meta_path = args.folder / "preview.json"
    meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}
    listed = meta.get("models", {})
    found = sorted(p.stem for p in args.folder.glob("*.glb"))
    order = [v for v in listed if v in found] + [v for v in found if v not in listed]
    if args.only:
        order = [v for v in order if v in args.only]
    if not order:
        parser.error(f"no .glb files to show in {args.folder}; run tools/build.py first")

    args.out.mkdir(parents=True, exist_ok=True)
    data = []
    for variant in order:
        glb = (args.folder / f"{variant}.glb").read_bytes()
        if glb.startswith(b"version https://git-lfs"):
            parser.error(f"{variant}.glb is a Git LFS placeholder; run `git lfs pull` first")
        (args.out / f"{variant}.json").write_text(json.dumps({"glb_base64": base64.b64encode(glb).decode()}))
        weight, info = weight_of(args.folder, variant), listed.get(variant, {})
        box = weight.get("bounding_box_mm")
        data.append({
            "key": variant,
            "name": info.get("name", variant),
            "line": info.get("line", ""),
            "group": info.get("group", meta.get("default_group", "Models")),
            "note": info.get("note", ""),
            "weight": round(weight.get("weight_g", 0.0), 1),
            "size": f"{box['x']:.1f} x {box['y']:.1f} x {box['z']:.1f} mm" if box else "",
        })

    title = meta.get("title", args.folder.name.strip("_").title())
    page = (HERE / "page.html").read_text()
    page = page.replace("__DATA__", json.dumps(data)).replace("__TITLE__", title)
    page = page.replace("__HEADING__", meta.get("heading", title)).replace("__INTRO__", meta.get("intro", f"{len(data)} models at one scale."))
    (args.out / "index.html").write_text(page)
    print(f"wrote {args.out / 'index.html'} and {len(data)} models")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
