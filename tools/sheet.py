#!/usr/bin/env python3
"""Contact sheets from the hero renders, for a quick side-by-side read.

    python tools/sheet.py models/monolith

Writes to <piece>/renders/sheets/:
    lineup.jpg          every variant's three-quarter view in one grid, with name and weight
    <variant>.jpg       one strip per variant, of whichever views were rendered:
                        three-quarter, bar face, profile, on the hand

--match, --view and --name make further lineups, e.g. the round 2 signets on the hand:
    python tools/sheet.py models/monolith --match signet --view worn --name signet-worn
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

VIEWS = ["hero", "close", "face", "profile", "worn"]
TILE = 640
INK = (236, 236, 238)
DIM = (150, 152, 158)
GROUND = (14, 14, 16)


def _font(px: int):
    for name in ("DejaVuSans.ttf", "Arial.ttf", "Helvetica.ttc", "arial.ttf"):
        try:
            return ImageFont.truetype(name, px)
        except OSError:
            continue
    return ImageFont.load_default(size=px)


def _weights(piece: Path) -> dict[str, dict]:
    out = {}
    for f in sorted(piece.glob("*weight.json")):
        report = json.loads(f.read_text())
        out[report["variant"]] = report
    # Keep the order the model lists its variants in, so the proposal comes first.
    order = re.findall(r'^\s+"([\w-]+)": \{', (piece / "model.py").read_text(), flags=re.M)
    return dict(sorted(out.items(), key=lambda kv: order.index(kv[0]) if kv[0] in order else len(order)))


def _label(draw, xy, title, sub):
    x, y = xy
    draw.text((x + 24, y + 20), title, fill=INK, font=_font(34))
    draw.text((x + 24, y + 64), sub, fill=DIM, font=_font(24))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("piece", type=Path)
    parser.add_argument("--columns", type=int, default=3)
    parser.add_argument("--match", action="append", default=[],
                        help="only variants whose name contains this go in the lineup; repeat for either-or")
    parser.add_argument("--exclude", default="", help="variants whose name contains this stay out of the lineup")
    parser.add_argument("--view", default="hero", help="which view the lineup shows")
    parser.add_argument("--name", default="lineup", help="file name of the lineup, without .jpg")
    parser.add_argument("--skip", nargs="*", default=[], help="variants to leave out of the lineup")
    args = parser.parse_args(argv)
    hero = args.piece / "renders" / "hero"
    out = args.piece / "renders" / "sheets"
    out.mkdir(parents=True, exist_ok=True)
    reports = _weights(args.piece)
    names = [v for v in reports if (hero / f"{v}-hero.jpg").exists()]
    if not names:
        print(f"no hero renders in {hero}; run tools/hero.py first", file=sys.stderr)
        return 1

    for v in names:
        have = [view for view in VIEWS if (hero / f"{v}-{view}.jpg").exists()]
        strip = Image.new("RGB", (TILE * len(have), TILE), GROUND)
        for i, view in enumerate(have):
            strip.paste(Image.open(hero / f"{v}-{view}.jpg").resize((TILE, TILE), Image.LANCZOS), (i * TILE, 0))
        r = reports[v]
        bb = r["bounding_box_mm"]
        _label(ImageDraw.Draw(strip), (0, 0), v.split("-", 1)[-1],
               f"{r['weight_g']:.1f} g  ·  {bb['x']:.0f} x {bb['y']:.0f} x {bb['z']:.0f} mm")
        strip.save(out / f"{v}.jpg", quality=88, optimize=True)

    lineup = [v for v in names if v not in args.skip and (not args.match or any(m in v for m in args.match))
              and not (args.exclude and args.exclude in v)
              and (hero / f"{v}-{args.view}.jpg").exists()]
    cols = args.columns
    rows = -(-len(lineup) // cols)
    sheet = Image.new("RGB", (TILE * cols, TILE * rows), GROUND)
    draw = ImageDraw.Draw(sheet)
    for i, v in enumerate(lineup):
        x, y = (i % cols) * TILE, (i // cols) * TILE
        sheet.paste(Image.open(hero / f"{v}-{args.view}.jpg").resize((TILE, TILE), Image.LANCZOS), (x, y))
        _label(draw, (x, y), v.split("-", 1)[-1], f"{reports[v]['weight_g']:.1f} g")
    sheet.save(out / f"{args.name}.jpg", quality=88, optimize=True)
    print(out / f"{args.name}.jpg")
    return 0


if __name__ == "__main__":
    sys.exit(main())
