"""B10 style concepts. A broad taste test, not finished products.

Fourteen different ways a block of silver can carry a bar of light, each
built twice: as a pendant-sized slab and as the head of a ring. They are
deliberately far apart so Matt can pick by eye. Several break the design
language on purpose; STYLES says which guideline each one breaks.

Each style is one function that builds a block in a local frame:
X is the width, Y the thickness (the front faces -Y) and Z the long side.
The ring lays the same block on a band with its front facing up.

Defaults come from spec/params.yaml. Nothing here has been checked for
making; that is B7's job once Matt has narrowed the field.
"""
import functools
import math
from pathlib import Path

import cadquery as cq
import yaml

NAME = "concepts"
DESIGN_LANGUAGE_VERSION = "1.1"

_SPEC = yaml.safe_load((Path(__file__).resolve().parents[2] / "spec" / "params.yaml").read_text())
_S = {k: v["value"] for k, v in _SPEC["style"].items()}
BAR, DEPTH, MARGIN = _S["bar_width"], _S["bar_depth"], _S["bar_end_margin"]
RADIUS, CHAMFER = _S["edge_radius"], _S["chamfer"]

RENDER_VIEWS = ["front"]   # one picture per variant; see models/_studies/render.py

PARAMS = {
    "style": "monolith",
    "form": "pendant",        # pendant or ring
    "height": 30.0,           # long side of the block
    "width": 12.0,
    "thickness": 5.0,
    "ring_inner_diameter": 17.9,   # about UK P
    "band_thickness": 2.0,
    "band_width": 6.0,
}


# ---------------------------------------------------------------- helpers

def _slab(h, w, t, radius=RADIUS, chamfer=CHAMFER):
    """Soft by default, sharp where it matters: round outline and back, chamfered face."""
    b = cq.Workplane("XY").box(w, t, h).translate((0, 0, h / 2))
    b = b.edges("|Y").fillet(radius)
    b = b.faces(">Y").edges().fillet(radius)
    return b.faces("<Y").edges().chamfer(chamfer)


def _cutter(wx, dy, hz, x, y_front, z_mid):
    """A box whose front sits 1 mm proud of y_front and reaches dy into the block."""
    return cq.Workplane("XY").box(wx, dy + 1, hz).translate((x, y_front + dy - (dy + 1) / 2, z_mid))


def _in_box(x0, x1, y0, y1, z0, z1, eps=1e-3):
    def test(c):
        return x0 - eps <= c.x <= x1 + eps and y0 - eps <= c.y <= y1 + eps and z0 - eps <= c.z <= z1 + eps
    return test


# ----------------------------------------------------------------- styles
# Each returns (solid, test) where test(face centre) says "this face is mirror polished".
# Small chamfers are found and polished automatically.

def monolith(h, w, t):
    f = -t / 2
    b = _slab(h, w, t).cut(_cutter(BAR, DEPTH, h - 2 * MARGIN, 0, f, h / 2))
    return b, _in_box(-BAR / 2, BAR / 2, f + 1e-2, f + DEPTH, 0, h)


def slot(h, w, t):
    m = 3.0
    cut = cq.Workplane("XY").box(BAR, t + 2, h - 2 * m).translate((0, 0, h / 2))
    b = _slab(h, w, t).cut(cut)
    return b, _in_box(-BAR / 2, BAR / 2, -t / 2 + 1e-2, t / 2 - 1e-2, 0, h)


def pebble(h, w, t):
    f = -t / 2
    r = t / 2 - 0.25
    b = cq.Workplane("XY").box(w, t, h).translate((0, 0, h / 2))
    b = b.edges("|Y").fillet(min(w / 2 - 0.5, 3.5)).edges().fillet(r)
    bw = 1.0
    b = b.cut(_cutter(bw, 0.7, h - 2 * 4.5, 0, f, h / 2))
    return b, _in_box(-bw / 2, bw / 2, f + 1e-2, f + 0.7, 0, h)


def ridge(h, w, t):
    rise = min(1.8, t * 0.4)
    f = -t / 2
    pts = [(-w / 2, f + rise), (0, f), (w / 2, f + rise), (w / 2, t / 2), (-w / 2, t / 2)]
    b = cq.Workplane("XY").polyline(pts).close().extrude(h)
    b = b.edges("|Z").edges(">Y").fillet(RADIUS)
    b = b.faces(">Z or <Z").edges().chamfer(0.3)
    # the left-hand facet is the light
    return b, lambda c: c.x < -0.5 and c.y < f + rise and 0.5 < c.z < h - 0.5


def terrace(h, w, t):
    f = -t / 2
    b = _slab(h, w, t)
    steps = [(BAR + 6.0, 0.6), (BAR + 3.0, 1.2), (BAR, 1.8)]
    for i, (wx, d) in enumerate(steps):
        b = b.cut(_cutter(wx, d, h - 2 * (MARGIN + (2 - i) * 0.0), 0, f, h / 2))
    return b, _in_box(-BAR / 2, BAR / 2, f + 1.8 - 1e-2, f + 1.8, 0, h)


def split(h, w, t):
    f = -t / 2
    d = t - 1.4
    b = _slab(h, w, t).cut(_cutter(BAR, d, h + 2, 0, f, h / 2))
    return b, _in_box(-BAR / 2, BAR / 2, f + 1e-2, f + d, -1, h + 1)


def rod(h, w, t):
    dia = min(w, t * 1.8)
    flat = dia * 0.30
    b = cq.Workplane("XY").circle(dia / 2).extrude(h)
    b = b.cut(cq.Workplane("XY").box(dia, dia, h + 2).translate((0, -flat - dia / 2, h / 2)))
    b = b.faces(">Z or <Z").edges().fillet(0.8)
    return b, lambda c: abs(c.y + flat) < 1e-3


def louvre(h, w, t):
    f = -t / 2
    b = _slab(h, w, t)
    bw, pitch, n = 1.0, 2.0, 5 if w >= 11 else 3
    for i in range(n):
        x = (i - (n - 1) / 2) * pitch
        b = b.cut(_cutter(bw, DEPTH, h - 2 * MARGIN, x, f, h / 2))
    return b, lambda c: f + 1e-2 < c.y <= f + DEPTH + 1e-3


def wedge(h, w, t):
    f = -t / 2
    thick, thin = t * 1.35, t * 0.5
    pts = [(f, 0), (f, h), (f + thin, h), (f + thick, 0)]
    b = cq.Workplane("YZ").polyline(pts).close().extrude(w / 2, both=True)
    b = b.edges("not(<Y)").fillet(0.8)
    b = b.faces("<Y").edges().chamfer(CHAMFER)
    b = b.cut(_cutter(BAR, DEPTH, h - 2 * MARGIN, 0, f, h / 2))
    return b, _in_box(-BAR / 2, BAR / 2, f + 1e-2, f + DEPTH, 0, h)


def window(h, w, t):
    ww, m = w * 0.42, 4.0
    cut = cq.Workplane("XY").box(ww, t + 2, h - 2 * m).translate((0, 0, h / 2))
    b = _slab(h, w, t).cut(cut)
    return b, _in_box(-ww / 2, ww / 2, -t / 2 + 1e-2, t / 2 - 1e-2, 0, h)


def rib(h, w, t):
    proud = 0.8
    f = -t / 2 + proud
    b = cq.Workplane("XY").box(w, t - proud, h).translate((0, proud / 2, h / 2))
    b = b.edges("|Y").fillet(RADIUS).faces(">Y").edges().fillet(RADIUS).faces("<Y").edges().chamfer(CHAMFER)
    r = cq.Workplane("XY").box(BAR, proud + 1, h - 2 * MARGIN).translate((0, f - proud + (proud + 1) / 2, h / 2))
    b = b.union(r)
    return b, lambda c: c.y < f - 1e-3


def notch(h, w, t):
    f = -t / 2
    n = 2.0
    b = _slab(h, w, t)
    b = b.cut(cq.Workplane("XY").box(n + 1, n + 1, h + 2).translate((w / 2 - n + (n + 1) / 2, f + n - (n + 1) / 2, h / 2)))
    return b, lambda c: (abs(c.x - (w / 2 - n)) < 1e-3 and c.y < f + n) or (abs(c.y - (f + n)) < 1e-3 and c.x > w / 2 - n)


def bevel(h, w, t):
    f = -t / 2
    c = min(t * 0.45, w * 0.3)
    pts = [(-w / 2, f + c), (-w / 2 + c, f), (w / 2 - c, f), (w / 2, f + c), (w / 2, t / 2), (-w / 2, t / 2)]
    b = cq.Workplane("XY").polyline(pts).close().extrude(h)
    b = b.edges("|Z").edges(">Y").fillet(RADIUS)
    b = b.faces(">Z or <Z").edges().chamfer(0.3)
    return b, lambda p: p.y < f + c - 1e-3 and abs(p.x) > w / 2 - c and 0.5 < p.z < h - 0.5


def arc(h, w, t):
    R = w * 1.1                      # the front face bows outwards
    f = -t / 2
    front = cq.Workplane("XY").circle(R).extrude(h).translate((0, f + R, 0))
    b = cq.Workplane("XY").box(w, t, h).translate((0, 0, h / 2)).intersect(front)
    b = b.edges("|Z").edges(">Y").fillet(RADIUS)
    b = b.faces(">Z or <Z").edges().fillet(0.5)
    b = b.cut(_cutter(BAR, DEPTH, h + 2, 0, f, h / 2))
    return b, _in_box(-BAR / 2, BAR / 2, f + 1e-2, f + DEPTH, -1, h + 1)


# name: (function, title, one line, guideline broken or None, pendant size h w t, ring head size h w t)
STYLES = {
    "monolith": (monolith, "Monolith", "The current direction: soft slab, crisp face, one recessed bar", None, (30, 12, 5), (14, 10, 5)),
    "slot": (slot, "Slot", "The bar is cut right through, so light passes", None, (30, 12, 5), (14, 10, 5)),
    "split": (split, "Split", "A deep cut runs edge to edge: two blocks joined at the back",
              "Where the bar stops (short of the edge)", (30, 12, 5), (14, 10, 5)),
    "terrace": (terrace, "Terrace", "Steps walk down to the bar, like a stair or a quarry", "One bar (reads as three)", (30, 13, 5.5), (14, 11, 5.5)),
    "rib": (rib, "Rib", "The bar stands proud of the face instead of sinking in", "Bar depth (a recessed channel)", (30, 12, 5), (14, 10, 5)),
    "notch": (notch, "Notch", "The bar moves to the corner: one long edge is cut away", "One bar (centred on a face)", (30, 12, 5), (14, 10, 5)),
    "louvre": (louvre, "Louvre", "A grille of fine bars", "One bar", (30, 12, 5), (14, 10, 5)),
    "window": (window, "Window", "The bar grows into an opening; the piece becomes a frame", "One block (reads as a frame)", (30, 14, 4), (14, 11, 4.5)),
    "ridge": (ridge, "Ridge", "No bar: the face folds along a ridge and one whole facet is mirror", "One bar; two finishes", (30, 12, 5), (14, 10, 5)),
    "bevel": (bevel, "Bevel", "No bar: two wide mirror bevels frame a brushed face", "One bar; one chamfer size", (30, 12, 5), (14, 10, 5)),
    "wedge": (wedge, "Wedge", "The slab tapers from heavy to fine", "Shared grid; visible mass at the thin end", (30, 12, 5), (14, 10, 5)),
    "arc": (arc, "Arc", "The face bows outwards and the bar runs edge to edge over it", "Curves (open question)", (30, 13, 5.5), (14, 11, 5.5)),
    "rod": (rod, "Rod", "A round bar with one flat milled along it; the flat is the light", "Curves (open question); one bar", (32, 9, 9), (15, 8, 8)),
    "pebble": (pebble, "Pebble", "As soft as it goes: everything rounded, one fine bar", "Sharp where it matters", (28, 12, 5.5), (14, 10, 5.5)),
}

VARIANTS = {}
for _i, (_name, _s) in enumerate(STYLES.items(), 1):
    for _form, _dims in (("pendant", _s[4]), ("ring", _s[5])):
        VARIANTS[f"c{_i:02d}-{_name}-{_form}"] = {
            "style": _name, "form": _form,
            "height": float(_dims[0]), "width": float(_dims[1]), "thickness": float(_dims[2]),
        }


# ------------------------------------------------------------------- build

def _is_small_chamfer(face):
    kind = face.geomType()
    if kind not in ("PLANE", "CONE"):
        return False
    if kind == "PLANE":
        n = face.normalAt(face.Center())
        if max(abs(n.x), abs(n.y), abs(n.z)) > 0.999:
            return False
    longest = max(e.Length() for e in face.Edges())
    return face.Area() / longest < 1.3


def _ring_placement(h, t, ring_inner_diameter):
    """Lay the block on the band: front up, long side along the finger."""
    seat = ring_inner_diameter / 2 + 1.0          # underside of the block
    def place(shape):
        return shape.rotate((0, 0, 0), (1, 0, 0), -90).translate((0, -h / 2, seat + t / 2))
    return place, seat


def _band(w, seat, ring_inner_diameter, band_thickness, band_width):
    ri = ring_inner_diameter / 2
    ro = ri + band_thickness
    px, pz = w / 2 - 0.3, seat + 0.6               # where the shoulders meet the block
    d = math.hypot(px, pz)
    a = math.atan2(pz, px) - math.acos(ro / d)     # tangent point on the band
    tx, tz = ro * math.cos(a), ro * math.sin(a)
    prof = (cq.Workplane("XZ").moveTo(tx, tz).threePointArc((0, -ro), (-tx, tz))
            .lineTo(-px, pz).lineTo(px, pz).close().extrude(band_width / 2, both=True))
    try:
        prof = prof.edges("not(|Y)").fillet(0.7)
    except Exception:
        pass
    return prof, ri


@functools.lru_cache(maxsize=4)
def _assemble(style, form, height, width, thickness, ring_inner_diameter, band_thickness, band_width):
    block, test = STYLES[style][0](height, width, thickness)
    solid = block.val()
    mirror = [f.Center() for f in solid.Faces() if test(f.Center()) or _is_small_chamfer(f)]
    if form == "pendant":
        return block, [(c.x, c.y, c.z) for c in mirror]
    place, seat = _ring_placement(height, thickness, ring_inner_diameter)
    band, ri = _band(width, seat, ring_inner_diameter, band_thickness, band_width)
    placed = place(solid)
    ring = band.union(cq.Workplane(obj=placed))
    hole = cq.Workplane("XZ").circle(ri).extrude(height + 20, both=True)
    ring = ring.cut(hole)
    pts = [place(cq.Vertex.makeVertex(c.x, c.y, c.z)).Center() for c in mirror]
    return ring, [(c.x, c.y, c.z) for c in pts]


def build(**p):
    return _assemble(**p)[0]


def mirror_points(**p):
    """Centres of the faces that are mirror polished (everything else is brushed)."""
    return _assemble(**p)[1]


def sheet():
    """Rows for the contact sheet: (variant, code, title, words, guideline broken)."""
    rows = []
    for name, v in VARIANTS.items():
        s = STYLES[v["style"]]
        rows.append((name, name.split("-")[0].upper(), s[1], s[2], s[3], v["form"]))
    return rows
