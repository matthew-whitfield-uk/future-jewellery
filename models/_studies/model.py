"""B10 form studies. A taste test, not a product.

One baseline slab (the Core pendant's nominal 30 x 12 x 5 mm) and twelve
studies. Each study changes ONE named variable from the baseline, so a
reaction to a picture is a reaction to that variable.

Defaults come from spec/params.yaml. Z is up, the front faces -Y, and the
front face carries the bar.

Edge treatment follows design language 1.1: soft by default (radius on the
outline corners and the back edges), sharp where it matters (a chamfer on
the edges framing the front face and on the lips of the bar).
"""
from pathlib import Path

import cadquery as cq
import yaml

NAME = "studies"
DESIGN_LANGUAGE_VERSION = "1.1"

_SPEC = yaml.safe_load((Path(__file__).resolve().parents[2] / "spec" / "params.yaml").read_text())
_S = {k: v["value"] for k, v in _SPEC["style"].items()}
_CORE = _SPEC["pieces"]["core"]["envelope"]
EDGE_BREAK = _SPEC["fixed"]["min_edge_break"]["value"]   # smallest edge allowed on skin

PARAMS = {
    "height": _CORE["length"],          # 30, the long side, standing up
    "width": _CORE["width"],            # 12
    "thickness": _CORE["thickness"],    # 5, the slab edge
    "edge_radius": _S["edge_radius"],   # 1.0, soft default edges
    "chamfer": _S["chamfer"],           # 0.4, primary edges
    "bar": True,
    "bar_width": _S["bar_width"],       # 1.5
    "bar_depth": _S["bar_depth"],       # 0.8
    "bar_offset": 0.0,                  # bar centre, measured from the middle of the face
    "bar_end_margin": _S["bar_end_margin"],  # 2.0; 0 runs the bar out through both ends
    "all_sharp": False,                 # every edge gets only the minimum edge break
    "round_ends": False,                # the outline ends in full half circles
}

# name: (overrides, variable changed, what changed in plain words, guideline broken or None)
STUDIES = {
    "s00-baseline": ({}, "none", "The defaults: 30 x 12 x 5 mm, radius 1.0, chamfer 0.4, bar centred and stopping 2 mm short", None),
    "s01-tall-narrow": ({"height": 36.0, "width": 9.0}, "block proportion", "36 x 9 mm face instead of 30 x 12", None),
    "s02-short-wide": ({"height": 22.0, "width": 16.0}, "block proportion", "22 x 16 mm face instead of 30 x 12", None),
    "s03-thin": ({"thickness": 3.0}, "edge thickness", "3 mm thick instead of 5 (the current minimum)", None),
    "s04-thick": ({"thickness": 7.0}, "edge thickness", "7 mm thick instead of 5", None),
    "s05-radius-half": ({"edge_radius": 0.5}, "edge radius", "Radius 0.5 mm instead of 1.0", None),
    "s06-radius-two": ({"edge_radius": 2.0}, "edge radius", "Radius 2.0 mm instead of 1.0", None),
    "s07-all-sharp": ({"all_sharp": True}, "edge radius", "No radius anywhere: every edge only broken by 0.2 mm",
                      "Soft by default"),
    "s08-big-chamfer": ({"chamfer": 0.8}, "chamfer size", "Primary chamfer 0.8 mm instead of 0.4", None),
    "s09-bar-off-centre": ({"bar_offset": -3.0}, "bar position", "Bar 3 mm left of centre", None),
    "s10-bar-edge-to-edge": ({"bar_end_margin": 0.0}, "bar length", "Bar runs out through the top and bottom",
                             "Where the bar stops"),
    "s11-no-bar": ({"bar": False}, "bar", "No bar at all", "One bar"),
    "s12-round-ends": ({"round_ends": True}, "outline", "Top and bottom are full half circles",
                       "Straight sides (curves are an open question)"),
}
VARIANTS = {name: s[0] for name, s in STUDIES.items()}


def build(height, width, thickness, edge_radius, chamfer, bar, bar_width, bar_depth,
          bar_offset, bar_end_margin, all_sharp, round_ends):
    front = -thickness / 2
    if round_ends:
        body = cq.Workplane("XZ").slot2D(height, width, 90).extrude(thickness / 2, both=True)
    else:
        body = cq.Workplane("XY").box(width, thickness, height)
    body = body.translate((0, 0, height / 2))

    if all_sharp:
        body = body.edges().chamfer(EDGE_BREAK)
        lip = EDGE_BREAK
    else:
        if not round_ends:
            body = body.edges("|Y").fillet(edge_radius)          # outline corners
        body = body.faces(">Y").edges().fillet(edge_radius)      # back edges, against skin
        body = body.faces("<Y").edges().chamfer(chamfer)         # edges framing the bar face
        lip = min(chamfer, 0.4)                                  # bar lips stay fine

    if bar:
        if bar_end_margin > 0:
            length, z0 = height - 2 * bar_end_margin, bar_end_margin
        else:
            length, z0 = height + 2, -1
        channel = (
            cq.Workplane("XY")
            .box(bar_width, bar_depth + 1, length)
            .translate((bar_offset, front + bar_depth - (bar_depth + 1) / 2, z0 + length / 2))
        )
        body = body.cut(channel)
        # Chamfer the two long lips of the bar where they meet the front face.
        if bar_end_margin > 0:
            def is_lip(e):
                c = e.Center()
                return (abs(c.y - front) < 1e-6 and abs(abs(c.x - bar_offset) - bar_width / 2) < 1e-6
                        and e.Length() > length - 1e-3)
            lips = [e for e in body.val().Edges() if is_lip(e)]
            if len(lips) == 2:
                body = body.newObject(lips).chamfer(min(lip, bar_depth / 2))
                body = cq.Workplane(obj=body.val())
    return body


def mirror_points(**p):
    """Centres of the faces that are mirror polished: the bar and the chamfers."""
    front = -p["thickness"] / 2
    pts = []
    for f in build(**p).val().Faces():
        c, kind = f.Center(), f.geomType()
        mirror = kind == "CONE"
        if kind == "PLANE":
            n = f.normalAt(c)
            mirror = max(abs(n.x), abs(n.y), abs(n.z)) < 0.999
        if p["bar"] and front + 1e-3 < c.y < front + p["bar_depth"] + 1e-3 \
                and abs(c.x - p["bar_offset"]) < p["bar_width"] / 2 + 1e-3:
            mirror = True
        if mirror:
            pts.append((c.x, c.y, c.z))
    return pts


def sheet():
    """Rows for the contact sheet: (variant, code, title, words, guideline broken, form)."""
    rows = []
    for name, (_, variable, words, breaks) in STUDIES.items():
        code, _, rest = name.partition("-")
        rows.append((name, code.upper(), rest.replace("-", " "), f"{variable}: {words}" if variable != "none" else words, breaks, "pendant"))
    return rows
