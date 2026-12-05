"""B10 round 4: the Dome, at different levels of refinement. A taste test, not a finished product.

Matt, 5 Dec 2026, on round 3: "dome is my favourite but looks a bit
dumpy/clumsy as a standalone (not on a wrist). Lets take that general shape
and create a range of variants with different levels of refinement".

So every variant here is the Dome: a brushed band whose outside is gently
domed, carrying the one mirror line all the way round. What changes is how
much metal there is and where it sits: the width, the height of the dome,
how fine the edges are, and whether the band tapers towards its ends.

Frame: the arm runs along Y. The wrist section is in XZ, wide in X. Z is up,
the top of the wrist is +Z and the opening is underneath.

Defaults come from spec/params.yaml. Nothing here has been checked for
making or for springing on and off.
"""
import functools
from pathlib import Path

import cadquery as cq
import yaml

NAME = "dome"
DESIGN_LANGUAGE_VERSION = "2.1"
RENDER_VIEWS = ["solo", "profile", "worn", "close"]
SHEET_TITLE = "B10 round 4  ·  the Dome, refined"
SHEET_LEAD = "On its own, in profile, worn, and close up. Brushed domed band, one mirror line. "

_SPEC = yaml.safe_load((Path(__file__).resolve().parents[2] / "spec" / "params.yaml").read_text())
_S = {k: v["value"] for k, v in _SPEC["style"].items()}
BAR, DEPTH = _S["bar_width"], _S["bar_depth"]
OPENING = _SPEC["fixed"]["cuff_min_opening"]["value"] + 3.0   # 28 mm, clear of the 25 mm floor

A, B = 29.0, 23.0     # inside of the cuff: a medium wrist, 58 x 46 mm

PARAMS = {"style": "dome", "form": "bracelet", "line": "mirror"}


def _ext(sketch, y0, y1):
    return sketch.extrude((y1 - y0) / 2, both=True).translate((0, (y0 + y1) / 2, 0))


def _ellipse(t, dz=0.0):
    return lambda grow: cq.Workplane("XZ").center(0, dz).ellipse(A + t + grow, B + t + grow)


def _gap():
    return cq.Workplane("XY").box(OPENING, 80, 80).translate((0, 0, -40))


def _edges(body, bot, top):
    """Shape the two edges of the band: half width at the opening and over the crown."""
    z0, z1 = -(B + 10), B + 10
    def curve(sign):
        pts = []
        for k in (0.0, 0.25, 0.5, 0.75, 1.0):
            s = k * k * (3 - 2 * k)                      # ease in and out, so the edge flows
            pts.append((sign * (bot + (top - bot) * s), z0 + (z1 - z0) * k))
        return pts
    hi, lo = curve(1), curve(-1)
    wp = (cq.Workplane("YZ").moveTo(*hi[0]).spline(hi[1:], includeCurrent=True)
          .lineTo(*lo[-1]).spline(list(reversed(lo[:-1])), includeCurrent=True).close())
    return body.intersect(wp.extrude(45, both=True))


def _soften(body, r):
    for radius in (r, r * 0.75, r * 0.5, r * 0.3):
        try:
            return body.edges().fillet(radius)
        except Exception:
            continue
    return body


def _round_ends(body, r):
    """Round the corners of the two ends, seen from underneath, instead of leaving them square."""
    def at_end(e):
        bb = e.BoundingBox()
        return bb.zmax < 0 and bb.xlen < 0.05 and bb.zlen > bb.ylen
    edges = [e for e in body.val().Edges() if at_end(e)]
    for radius in (r, r * 0.85, r * 0.7, r * 0.5):
        try:
            out = body.newObject(edges).fillet(radius)
            if out.val().isValid():
                return out
        except Exception:
            continue
    raise ValueError("could not round the ends")


def _is_bar(width=BAR, eps=1e-3):
    def test(face):
        bb = face.BoundingBox()
        return bb.ymin >= -width / 2 - eps and bb.ymax <= width / 2 + eps
    return test


def _dome(w, t_edge, t_mid, dz=0.0, w_end=None, r=0.6, bar_w=BAR, depth=DEPTH, ends=0.0):
    """w wide over the wrist, t_edge thick at the rims rising to t_mid under the line.

    dz lifts the outside, so the band is dz thicker on top of the wrist and finer at the ends.
    w_end, if given, is the width the band narrows to at the opening.
    """
    wp = cq.Workplane("XZ").workplane(offset=-w / 2).center(0, dz).ellipse(A + t_edge, B + t_edge)
    wp = wp.workplane(offset=w / 2).ellipse(A + t_mid, B + t_mid)
    wp = wp.workplane(offset=w / 2).ellipse(A + t_edge, B + t_edge)
    b = wp.loft(combine=True)
    b = b.cut(_ext(_ellipse(0.0)(0), -w, w)).cut(_gap())
    if w_end:
        b = _edges(b, w_end / 2, w / 2)
    if ends:
        b = _round_ends(b, ends)
    b = _soften(b, r)
    outline = _ellipse(t_mid, dz)
    ch = _ext(outline(2.0), -bar_w / 2, bar_w / 2).cut(_ext(outline(-depth), -bar_w / 2 - 1, bar_w / 2 + 1))
    return b.cut(ch), _is_bar(bar_w)


# name: (keyword arguments, title, one line, guideline broken or None)
STYLES = {
    "dome": (dict(w=13.0, t_edge=1.5, t_mid=3.4),
             "Dome", "Round 3's Dome, unchanged, for comparison: 13 mm wide, 3.4 mm at the line", None),
    "lighter": (dict(w=13.0, t_edge=1.3, t_mid=2.8),
                "Lighter", "Same width, less metal: 2.8 mm at the line and finer rims", None),
    "low": (dict(w=13.0, t_edge=1.4, t_mid=2.2),
            "Low", "The dome almost flattened: halfway back to the Hull", None),
    "slim": (dict(w=10.0, t_edge=1.3, t_mid=2.8),
             "Slim", "Narrower, 10 mm, with the same lighter section", None),
    "fine": (dict(w=8.0, t_edge=1.3, t_mid=2.6),
             "Fine", "Narrower again, 8 mm: closer to a bangle than a cuff", None),
    "full": (dict(w=9.0, t_edge=1.3, t_mid=3.6, r=0.8),
             "Full", "Narrow but tall: a rounder, more jewel-like section", None),
    "taper": (dict(w=13.0, t_edge=1.3, t_mid=2.8, w_end=8.0),
              "Taper", "Lighter, and narrowing from 13 mm over the wrist to 8 mm at the ends", None),
    "lift": (dict(w=13.0, t_edge=1.7, t_mid=2.7, dz=0.6),
             "Lift", "Lighter, and thinning towards the ends: 3.3 mm on top, about 2 mm underneath", None),
    "sweep": (dict(w=12.0, t_edge=1.7, t_mid=2.6, dz=0.6, w_end=7.0),
              "Sweep", "Both at once: narrows and thins towards the ends, so the weight sits on top of the wrist", None),
    "soft": (dict(w=12.0, t_edge=1.7, t_mid=2.6, dz=0.6, w_end=7.0, ends=2.4),
             "Soft ends", "Sweep, with the two ends rounded off instead of cut square", None),
    "blade": (dict(w=13.0, t_edge=0.9, t_mid=2.8, r=0.3),
              "Blade", "Lighter, with the rims taken down to a fine 0.9 mm edge", "Soft by default (1.0 mm radius); a rim near the 0.8 mm floor"),
    "hairline": (dict(w=10.0, t_edge=1.3, t_mid=2.8, bar_w=1.0),
                 "Hairline", "Slim, with the line scaled down to 1.0 mm to suit the narrower band", "One line width across the range"),
}

VARIANTS = {f"d{i:02d}-{name}": {"style": name} for i, name in enumerate(STYLES)}


@functools.lru_cache(maxsize=4)
def _assemble(style, form, line):
    body, test = _dome(**STYLES[style][0])
    pts = [f.Center() for f in body.val().Faces() if test(f)]
    return body, [(c.x, c.y, c.z) for c in pts]


def build(**p):
    return _assemble(**p)[0]


def mirror_points(**p):
    return _assemble(**p)[1]


def line_finish(**p):
    return p["line"]


def sheet():
    return [(name, name.split("-")[0].upper(), STYLES[v["style"]][1], STYLES[v["style"]][2], STYLES[v["style"]][3], "bracelet")
            for name, v in VARIANTS.items()]
