"""B14 round 1: candidates for the third piece. A taste test across types, not finished products.

The ring is settled as Across Rail Fine (a square signet face opened by one
1.5 mm slot, two rails joined at the palm) and the bracelet as the Dome cuff
(a soft brushed band with one line all the way round). Each candidate here
carries one of those two ideas onto a different kind of object, so Matt can
pick the type by eye before any of them is refined:

    the slot    a line cut right through, leaving two rails (from the ring)
    the channel a recessed line on a brushed body (from the cuff), filled flush
                with a dark inlay, the line finish Matt picked on 5 Dec 2026

Axes: flat pieces lie face up (+Z) with their long side along X. Rings and
cuffs have the finger or arm along Y and their top at +Z.

Pairs (earrings, cufflinks) are modelled as one piece; weights are per piece.
"""
import functools
import math

import cadquery as cq

NAME = "third"
DESIGN_LANGUAGE_VERSION = "2.0"

LINE = 1.5          # the line on the ring and the cuff
LINE_EAR = 1.0      # override: on a 9 mm ear piece 1.5 mm reads as a stripe, not a line
RING_ID = 18.0      # UK P, as the ring models
WRIST = (29.0, 23.0)   # inner half-axes of a cuff, matching the wrist form in the renders

PARAMS = {"style": "tile"}


def _soften(body, radius, selector=None):
    """Round edges; fall back to smaller radii rather than fail on a tight corner."""
    for r in (radius, radius * 0.7, radius * 0.45):
        try:
            out = (body.edges(selector) if selector else body.edges()).fillet(r)
            if out.val().isValid():
                return out
        except Exception:
            continue
    return body


def _box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0).translate(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))


def _slot(length, width, z0, z1, x=0.0):
    """A round-ended slot along X, as a 1.5 mm cutter would leave it."""
    return cq.Workplane("XY").workplane(offset=z0).center(x, 0).slot2D(length, width).extrude(z1 - z0)


def _ring_xz(ro, ri, y0, y1, rx=1.0, rz=1.0):
    """An annulus (or elliptical band when rx, rz are half-axes) about the Y axis."""
    wp = cq.Workplane("XZ").workplane(offset=-y1)
    if rx == 1.0 and rz == 1.0:
        return wp.circle(ro).circle(ri).extrude(y1 - y0)
    t = ro
    return wp.ellipse(rx + t, rz + t).ellipse(rx, rz).extrude(y1 - y0)


def _wedge(a0, a1, reach=60.0, y=10.0):
    """A pie slice about the Y axis from angle a0 to a1 (degrees, 0 = +X, 90 = +Z)."""
    n = max(2, int(abs(a1 - a0) / 15) + 1)
    pts = [(0.0, 0.0)] + [(reach * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
                           reach * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    # Workplane "XZ" has its normal along -Y and local (x, y) = (X, Z).
    return cq.Workplane("XZ").workplane(offset=-y).polyline(pts).close().extrude(2 * y)


# --- the candidates. Each returns (solid, cutter): faces inside the cutter's box are the line. ---

def tile():
    """Stud: the signet face at ear scale. A soft square tile, one inlaid line edge to edge."""
    body = _box(-4.5, 4.5, -4.5, 4.5, 0, 2.4)
    body = _soften(body, 2.2, "|Z")
    body = _soften(body, 0.7, ">Z")
    body = _soften(body, 0.3, "<Z")
    cut = _box(-6, 6, -LINE_EAR / 2, LINE_EAR / 2, 1.8, 4)
    post = cq.Workplane("XY").circle(0.45).extrude(-10)
    return body.cut(cut).union(post), cut, body.intersect(cut)


def rail():
    """Bar earring: the ring's two rails, hung from the ear. One slot right through."""
    body = _box(-11, 11, -2.25, 2.25, 0, 2.6)
    body = _soften(body, 1.6, "|Z")
    body = _soften(body, 0.6, ">Z or <Z")
    cut = _slot(15.0, LINE_EAR, -1, 4, x=-2.0)
    post = cq.Workplane("XY").center(8.6, 0).circle(0.45).extrude(-10)
    return body.cut(cut).union(post), cut


def earcuff():
    """Ear cuff: the Dome cuff at a tenth of the size. Clips on the rim of the ear, no piercing."""
    body = _ring_xz(6.6, 5.0, -2.75, 2.75)
    body = body.cut(_wedge(-90 - 17, -90 + 17, y=5))
    body = _soften(body, 0.6)
    cut = _ring_xz(8.0, 6.1, -LINE_EAR / 2, LINE_EAR / 2)
    return body.cut(cut), cut, body.intersect(cut)


def band():
    """Band ring: the signet without its face. Two rails, the slot open over the top, joined at the palm."""
    ri = RING_ID / 2
    body = _ring_xz(ri + 2.2, ri, -3.0, 3.0)
    body = _soften(body, 0.8)
    cut = _ring_xz(ri + 4, ri - 1, -LINE / 2, LINE / 2).intersect(_wedge(-40, 220, y=3))
    return body.cut(cut), cut


def link():
    """Cufflink: the signet face on a shirt cuff. Fixed back, one piece, nothing to flip."""
    face = _box(-6, 6, -6, 6, 0, 3.2)
    face = _soften(face, 2.6, "|Z")
    face = _soften(face, 0.9, ">Z")
    face = _soften(face, 0.4, "<Z")
    cut = _box(-8, 8, -LINE / 2, LINE / 2, 2.5, 5)
    post = cq.Workplane("XY").circle(1.5).extrude(-8.5)
    back = cq.Workplane("XY").workplane(offset=-11.0).slot2D(16, 7).extrude(2.8)
    back = _soften(back, 1.0)
    return face.cut(cut).union(post).union(back), cut, face.intersect(cut)


def slide():
    """Tie bar: one strip folded back on itself, the slot showing the tie through it."""
    top = _box(-24, 26, -3, 3, 2.5, 3.8)
    low = _box(-24, 20, -3, 3, 0, 1.3)
    bend = (cq.Workplane("XZ").workplane(offset=-3).center(-24, 1.9).circle(1.9).circle(0.6).extrude(6)
            .cut(_box(-24, -20, -4, 4, -1, 5)))
    body = top.union(low).union(bend)
    body = _soften(body, 2.2, cq.selectors.BoxSelector((19, -4, -1), (27, 4, 5)).__and__(cq.selectors.ParallelDirSelector(cq.Vector(0, 0, 1))))
    body = _soften(body, 0.35)
    cut = _slot(32.0, LINE, 2.0, 5.0, x=1.0)
    return body.cut(cut), cut


def slim():
    """Slim cuff: the Dome cuff's narrow sibling, to wear with it or instead of it."""
    rx, rz = WRIST
    body = _ring_xz(2.4, 0, -3.5, 3.5, rx, rz)
    body = body.cut(_box(-14, 14, -5, 5, -40, 0))
    body = _soften(body, 1.0)
    cut = _ring_xz(3.0, 0, -LINE / 2, LINE / 2, rx + 1.8, rz + 1.8)
    return body.cut(cut), cut, body.intersect(cut)


def plate():
    """Chain bracelet: a short curved plate with the slot, on a bought-in chain."""
    rx, rz = WRIST
    body = _ring_xz(2.8, 0, -4.0, 4.0, rx + 0.6, rz + 0.6).intersect(_box(-17, 17, -6, 6, 0, 40))
    body = _soften(body, 1.0)
    cut = _ring_xz(6.0, 0, -LINE / 2, LINE / 2, rx - 1, rz - 1).intersect(_box(-11.5, 11.5, -2, 2, 0, 40))
    holes = None
    for sx in (-1, 1):
        h = cq.Workplane("XY").center(sx * 14.6, 0).circle(0.9).extrude(40)
        holes = h if holes is None else holes.union(h)
    return body.cut(cut).cut(holes), cut


# name: (builder, type, title, what it is, guideline broken or None, pieces in a set)
STYLES = {
    "tile": (tile, "Stud earrings", "Tile", "The signet face at ear scale: 9 mm soft square, one dark inlaid line", None, 2),
    "rail": (rail, "Bar earrings", "Rail", "The ring's two rails hung from the ear: 22 mm bar, slot right through", None, 2),
    "earcuff": (earcuff, "Ear cuff", "Orbit", "The cuff at a tenth of the size, clipped on the rim of the ear", None, 1),
    "band": (band, "Band ring", "Rail band", "The signet without its face: 6 mm band, slot open over the top", None, 1),
    "slim": (slim, "Slim cuff", "Hull slim", "The cuff's 7 mm sibling, to stack with it or wear alone", None, 1),
    "plate": (plate, "Chain bracelet", "Plate", "A 34 mm slotted plate on a fine chain", "One block (a chain is an applied, moving part)", 1),
    "link": (link, "Cufflinks", "Face", "The 12 mm signet face on a shirt cuff, fixed back, one piece", None, 2),
    "slide": (slide, "Tie bar", "Slide", "One folded strip, 52 mm, the tie showing through the slot", None, 1),
}

VARIANTS = {f"t{i + 1:02d}-{name}": {"style": name} for i, name in enumerate(STYLES)}


@functools.lru_cache(maxsize=None)
def _assemble(style):
    body, cut, *fill = STYLES[style][0]()
    box = cut.val().BoundingBox()
    return body, (box.xmin, box.ymin, box.zmin, box.xmax, box.ymax, box.zmax), (fill[0] if fill else None)


def build(style):
    return _assemble(style)[0]


def line_box(style):
    """The box holding the line's faces (the slot walls or the channel), which are polished."""
    return _assemble(style)[1]


def inlay(style):
    """The dark inlay that fills a channel flush with the surface, or None where the line is a slot.

    Matt, 5 Dec 2026: "dark inlay flush ... looked machined and purposeful". The silver
    solid (and its weight) is the body with the pocket; the inlay is a second material.
    """
    return _assemble(style)[2]
