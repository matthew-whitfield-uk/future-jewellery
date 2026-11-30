#!/usr/bin/env python3
"""Build every review file for a piece from its parametric script.

    python tools/build.py models/_sample            # one piece
    python tools/build.py models/_sample models/x   # several
    python tools/build.py --all                     # every folder in models/

Writes STEP, STL, GLB, weight.json and four PNG renders next to the
model script. See tools/README.md.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from pipeline.build import ROOT, ModelError, build_piece  # noqa: E402


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("pieces", nargs="*", type=Path, help="piece folders, e.g. models/_sample")
    parser.add_argument("--all", action="store_true", help="build every piece in models/")
    parser.add_argument("--no-renders", action="store_true", help="skip the PNG renders (faster)")
    args = parser.parse_args(argv)

    pieces = list(args.pieces)
    if args.all:
        pieces += sorted(p.parent for p in (ROOT / "models").glob("*/model.py"))
    if not pieces:
        parser.error("name a piece folder, or use --all")

    failed = False
    for piece in pieces:
        try:
            for r in build_piece(piece, renders=not args.no_renders):
                bb = r["bounding_box_mm"]
                print(f"{r['piece']}/{r['variant']}: {r['volume_mm3']:.1f} mm3, {r['weight_g']:.2f} g, "
                      f"{bb['x']:.1f} x {bb['y']:.1f} x {bb['z']:.1f} mm"
                      + ("" if r["mesh"]["watertight"] else "  WARNING: mesh not watertight"))
        except ModelError as e:
            print(f"{piece}: {e}", file=sys.stderr)
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
