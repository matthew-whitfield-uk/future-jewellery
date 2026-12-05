"""B10 round 3: refinements of the Hull cuff. A taste test, not a finished product.

Matt, 5 Dec 2026: Hull is the favourite by a long way ("a clean elegant
design that fits our aesthetic goals - futuristic, premium, elegant"). He
asked whether the overall shape could be made a little more interesting
while keeping the single light band on the brushed band.

The same day, on the rings (B5b): he picked Across and Orbit, called the
single line the thing serving the brand, and rejected anything fussy or
with prominent detailing. So the line here is the ring's line: centred,
1.5 mm wide, 0.8 mm deep, on a body with the same 1.0 mm radius.

Every variant keeps the same feature, one mirror-polished channel
running the whole way round a brushed band, and changes only the shape of
the band: its width along the arm, its thickness, its section or its outline.

Frame: the arm runs along Y. The wrist section is in XZ, wide in X. Z is up,
the top of the wrist is +Z and the opening is underneath.

Defaults come from spec/params.yaml. Nothing here has been checked for
making or for springing on and off.
"""
import functools
from pathlib import Path

import cadquery as cq
import yaml

NAME = "hull"
DESIGN_LANGUAGE_VERSION = "2.1"
RENDER_VIEWS = ["worn", "solo", "profile", "close"]
SHEET_TITLE = "B10 round 3  ·  the Hull, refined"
SHEET_LEAD = "Worn, on its own, in profile, and close up. Brushed band, one mirror channel. "

_SPEC = yaml.safe_load((Path(__file__).resolve().parents[2] / "spec" / "params.yaml").read_text())
_S = {k: v["value"] for k, v in _SPEC["style"].items()}
BAR, DEPTH = _S["bar_width"], _S["bar_depth"]
OPENING = _SPEC["fixed"]["cuff_min_opening"]["value"] + 3.0   # 28 mm, clear of the 25 mm floor

A, B = 29.0, 23.0     # inside of the cuff: a medium wrist, 58 x 46 mm
T = 2.6               # band thickness unless a variant says otherwise

PARAMS = {"style": "hull", "form": "bracelet", "line": "mirror"}   # line: mirror, satin, dark or gold


# ---------------------------------------------------------------- helpers

def _ext(sketch, y0, y1):
    return sketch.extrude((y1 - y0) / 2, both=True).translate((0, (y0 + y1) / 2, 0))


def _ellipse(t, dz=0.0):
    """Outline of a band t thick, as a function of how much to grow it."""
    return lambda grow: cq.Workplane("XZ").center(0, dz).ellipse(A + t + grow, B + t + grow)


def _soft_square(t, corner):
    def outline(grow):
        return (cq.Workplane("XZ").rect(2 * (A + t + grow), 2 * (B + t + grow))
                .extrude(1).edges("|Y").fillet(corner + t + grow).faces(">Y").wires().toPending())
    return outline


def _flat_top(t, drop):
    """An oval band t thick whose crown is milled flat, drop below its highest point."""
    def outline(grow):
        cut = cq.Workplane("XY").box(200, 10, 40).translate((0, 0, B + t - drop + grow + 20))
        return (cq.Workplane("XZ").ellipse(A + t + grow, B + t + grow).extrude(1).cut(cut)
                .faces(">Y").wires().toPending())
    return outline


def _gap():
    return cq.Workplane("XY").box(OPENING, 80, 80).translate((0, 0, -40))


def _edges(body, lo_bot, hi_bot, lo_top, hi_top):
    """Shape the two edges of the band: (lo, hi) along the arm at the opening and over the crown."""
    z0, z1 = -(B + 10), B + 10
    def curve(bot, top):
        pts = []
        for k in (0.0, 0.25, 0.5, 0.75, 1.0):
            s = k * k * (3 - 2 * k)                      # ease in and out, so the edge flows
            pts.append((bot + (top - bot) * s, z0 + (z1 - z0) * k))
        return pts
    hi, lo = curve(hi_bot, hi_top), curve(lo_bot, lo_top)
    wp = (cq.Workplane("YZ").moveTo(*hi[0]).spline(hi[1:], includeCurrent=True)
          .lineTo(*lo[-1]).spline(list(reversed(lo[:-1])), includeCurrent=True).close())
    return body.intersect(wp.extrude(45, both=True))


def _soften(body, r=1.0):
    for radius in (r, r * 0.75, r * 0.5, r * 0.3):
        try:
            return body.edges().fillet(radius)
        except Exception:
            continue
    return body


def _channel(outline, y=0.0, width=BAR, depth=DEPTH):
    return _ext(outline(2.0), y - width / 2, y + width / 2).cut(_ext(outline(-depth), y - width / 2 - 1, y + width / 2 + 1))


def _is_bar(y=0.0, width=BAR, eps=1e-3):
    def test(face):
        bb = face.BoundingBox()
        return bb.ymin >= y - width / 2 - eps and bb.ymax <= y + width / 2 + eps
    return test


def _cuff(outline, y0, y1, inner=None, edges=None, r=1.0, bar_y=0.0, bar_w=BAR, depth=DEPTH, keep=None):
    inner = inner or _ellipse(0.0)                       # the wrist itself
    b = _ext(outline(0), y0, y1).cut(_ext(inner(0), y0 - 2, y1 + 2)).cut(_gap())
    if edges:
        b = _edges(b, *edges)
    b = _soften(b, r)
    ch = _channel(outline, bar_y, bar_w, depth)
    if keep is not None:
        ch = ch.cut(keep)                                 # silver left standing in the line
    return b.cut(ch), _is_bar(bar_y, bar_w)


def _sector(t0, t1):
    """A slice seen along the arm, between two angles in degrees from the top of the wrist."""
    import math
    pts = [(0, 0)] + [(90 * math.sin(math.radians(t)), 90 * math.cos(math.radians(t))) for t in (t0, (t0 + t1) / 2, t1)]
    return _ext(cq.Workplane("XZ").polyline(pts).close(), -10, 10)


def _lofted(t_edge, t_mid, w, ruled):
    """A band whose section rises from thin edges to a thicker middle."""
    wp = cq.Workplane("XZ").workplane(offset=-w / 2).ellipse(A + t_edge, B + t_edge)
    wp = wp.workplane(offset=w / 2).ellipse(A + t_mid, B + t_mid)
    wp = wp.workplane(offset=w / 2).ellipse(A + t_edge, B + t_edge)
    b = wp.loft(combine=True, ruled=ruled)
    b = b.cut(_ext(_ellipse(0.0)(0), -w, w)).cut(_gap())
    b = _soften(b, 0.6)
    return b.cut(_channel(_ellipse(t_mid))), _is_bar()


# ----------------------------------------------------------------- styles

def hull():
    return _cuff(_ellipse(T), -6.0, 6.0)


def swell():
    return _cuff(_ellipse(T), -8.0, 8.0, edges=(-4.0, 4.0, -8.0, 8.0))


def waist():
    return _cuff(_ellipse(T), -7.5, 7.5, edges=(-7.5, 7.5, -4.5, 4.5))


def crown():
    # 3.8 mm over the wrist, easing to 1.8 mm at the ends
    return _cuff(_ellipse(2.8, dz=1.0), -6.0, 6.0)


def dome():
    return _lofted(1.5, 3.4, 13.0, ruled=False)


def ridge():
    return _lofted(1.4, 3.4, 14.0, ruled=True)


def cushion():
    return _cuff(_soft_square(T, 15.0), -6.0, 6.0, inner=_soft_square(0.0, 15.0))


def plateau():
    # the ring's flat face, at wrist scale: a 3.4 mm band with a flat about 16 mm wide on top
    return _cuff(_flat_top(3.4, 0.8), -6.0, 6.0)


def rail():
    return _cuff(_ellipse(3.8), -3.75, 3.75, r=1.3)


def fine():
    return _cuff(_ellipse(T), -6.0, 6.0, bar_w=1.0)


def open_line():
    # the line cut right through over the top of the wrist, so skin shows in it
    b, _ = _cuff(_ellipse(T), -6.0, 6.0)
    span = cq.Workplane("XZ").polyline([(0, 0), (-70, 49), (70, 49)]).close()      # 55 degrees each side of the top
    slot = _ext(_ellipse(T + 2)(0), -BAR / 2, BAR / 2).intersect(_ext(span, -5, 5))
    return b.cut(slot), _is_bar()


def inlay():
    # the line filled flush with a second material
    return _cuff(_ellipse(T), -6.0, 6.0, depth=0.05)


def signature():
    # one short bridge of brushed silver interrupts the line, off centre: a maker's mark you can see
    return _cuff(_ellipse(T), -6.0, 6.0, keep=_sector(17.0, 21.5))


def framed():
    # the line, plus a fine polished step along each rim
    b, _ = _cuff(_ellipse(T), -6.0, 6.0)
    for y in (-5.8, 5.8):
        b = b.cut(_channel(_ellipse(T), y, 1.2, 0.45))
    return b, lambda f: _is_bar()(f) or _is_bar(-5.8, 1.3)(f) or _is_bar(5.8, 1.3)(f)


# name: (function, title, one line, guideline broken or None)
STYLES = {
    "hull": (hull, "Hull", "Your favourite, unchanged, for comparison: 12 mm wide, 2.6 mm thick", None),
    "swell": (swell, "Swell", "Widens to 16 mm over the wrist and narrows to 8 mm at the ends", None),
    "waist": (waist, "Waist", "The reverse: slim over the wrist, flaring towards the ends", None),
    "crown": (crown, "Crown", "Same width all round, but thicker on top and finer at the ends", None),
    "dome": (dome, "Dome", "The outside is gently domed, so the band catches light as a curve", None),
    "cushion": (cushion, "Cushion", "The outline is a soft square rather than an oval", None),
    "plateau": (plateau, "Plateau", "The signet ring's flat face at wrist scale: the crown is milled flat and the line crosses it", None),
    "rail": (rail, "Rail", "Narrow and deep: a 7.5 mm bar, nearly 4 mm thick, with very round edges", None),
    "ridge": (ridge, "Ridge", "Two flat planes meet at a ridge and the light band runs along it", "Soft by default (a crisp fold in the body)"),
    "fine": (fine, "Fine", "The Hull with a finer line: 1.0 mm instead of 1.5", "One line width across the range"),
    "signature": (signature, "Signature", "One short bridge of brushed silver breaks the line, off centre: a mark you would know us by", None),
    "dark": (inlay, "Dark inlay", "The line is a second material set flush: a black ceramic or enamel inlay", "Silver only; and the avoid list (blackened recesses)"),
    "gold": (inlay, "Gold inlay", "The same, with the line inlaid in gold", "Silver only (a second material)"),
    "framed": (framed, "Framed", "The line plus a fine polished step along each rim", "One line (three polished features)"),
    "satin": (hull, "Satin line", "The Hull with the line left matte instead of polished: tone on tone, quieter", None),
    "open": (open_line, "Open line", "The line cut right through over the wrist, so skin shows in it; matte walls", None),
}

VARIANTS = {f"h{i:02d}-{name}": {"style": name, "line": {"satin": "satin", "open": "satin", "dark": "dark", "gold": "gold"}.get(name, "mirror")}
            for i, name in enumerate(STYLES)}


@functools.lru_cache(maxsize=4)
def _assemble(style, form, line):
    body, test = STYLES[style][0]()
    pts = [f.Center() for f in body.val().Faces() if test(f)]
    return body, [(c.x, c.y, c.z) for c in pts]


def build(**p):
    return _assemble(**p)[0]


def mirror_points(**p):
    return _assemble(**p)[1]


def line_finish(**p):
    """How the line is finished: mirror polished, satin (fine matte), or an inlay (dark, gold)."""
    return p["line"]


def sheet():
    return [(name, name.split("-")[0].upper(), STYLES[v["style"]][1], STYLES[v["style"]][2], STYLES[v["style"]][3], "bracelet")
            for name, v in VARIANTS.items()]
