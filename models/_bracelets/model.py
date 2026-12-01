"""B10 round 2: bracelet concepts. A broad taste test, not finished products.

Matt's round 1 feedback (1 Dec 2026): the pendant slabs do not work, and a
block with one cut is hard to judge off the body; try bracelets. And:
"I prefer simple design with well machined intent indentations that are done
with consideration and the rest of the design relies on nice border radius
and other design to have the piece flow."

So: twelve cuffs. Each is a soft, flowing body with generous radii and ONE
considered machined indentation, mirror polished. All are built on one wrist
size so they compare, and they are rendered worn.

Frame: the arm runs along Y. The wrist section is an ellipse in XZ, wide in
X. Z is up, the top of the wrist is +Z and the opening is underneath.

Defaults come from spec/params.yaml. Nothing here has been checked for
making or for springing on and off; that follows once the field is narrowed.
"""
import functools
import math
from pathlib import Path

import cadquery as cq
import yaml

NAME = "bracelets"
DESIGN_LANGUAGE_VERSION = "1.2"
RENDER_VIEWS = ["worn", "solo"]

_SPEC = yaml.safe_load((Path(__file__).resolve().parents[2] / "spec" / "params.yaml").read_text())
_S = {k: v["value"] for k, v in _SPEC["style"].items()}
BAR, DEPTH = _S["bar_width"], _S["bar_depth"]
OPENING = _SPEC["fixed"]["cuff_min_opening"]["value"] + 3.0   # 28 mm, clear of the 25 mm floor

# Inside of the cuff: a medium wrist, 58 x 46 mm.
A, B = 29.0, 23.0

PARAMS = {"style": "hull", "form": "bracelet"}


# ---------------------------------------------------------------- helpers

def _disc(off, y0, y1):
    """Elliptical plate: the wrist ellipse grown by off, between y0 and y1."""
    return (cq.Workplane("XZ").ellipse(A + off, B + off).extrude((y1 - y0) / 2, both=True)
            .translate((0, (y0 + y1) / 2, 0)))


def _gap(width=OPENING, top=False):
    z = 40 if top else -40
    return cq.Workplane("XY").box(width, 80, 80).translate((0, 0, z))


def _shell(o0, o1, y0, y1, gap=True):
    """A band: between offsets o0 and o1 from the wrist, from y0 to y1, open underneath."""
    s = _disc(o1, y0, y1).cut(_disc(o0, y0 - 1, y1 + 1))
    return s.cut(_gap()) if gap else s


def _wedge(t0, t1, y0=-40, y1=40):
    """A slice of pie seen along the arm, between angles t0 and t1 (degrees from the top, clockwise)."""
    pts = [(0, 0)]
    n = max(2, int(abs(t1 - t0) / 10) + 1)
    for i in range(n + 1):
        t = math.radians(t0 + (t1 - t0) * i / n)
        pts.append((90 * math.sin(t), 90 * math.cos(t)))
    return (cq.Workplane("XZ").polyline(pts).close().extrude((y1 - y0) / 2, both=True)
            .translate((0, (y0 + y1) / 2, 0)))


def _radial_box(theta, width, y0, y1):
    """A slab along a radius at angle theta, width across, from y0 to y1."""
    b = cq.Workplane("XY").box(width, y1 - y0, 60).translate((0, (y0 + y1) / 2, 30 + 8))
    return b.rotate((0, 0, 0), (0, 1, 0), theta)


def _soften(body, r=1.0):
    """Generous radius on every edge; fall back to a smaller one if the kernel refuses."""
    for radius in (r, r * 0.75, r * 0.5):
        try:
            return body.edges().fillet(radius)
        except Exception:
            continue
    return body


def _taper(body, top, bottom):
    """Let the band flow: full width `top` over the wrist, narrowing to `bottom` at the opening."""
    z0, z1 = -(B + 8), B + 8
    pts = [(-bottom / 2, z0), (bottom / 2, z0), (top / 2, z1 * 0.35), (top / 2, z1), (-top / 2, z1), (-top / 2, z1 * 0.35)]
    prism = cq.Workplane("YZ").polyline(pts).close().extrude(45, both=True)
    return body.intersect(prism)


def _band(w, t, taper_to=None, r=1.0):
    b = _shell(0, t, -w / 2, w / 2)
    if taper_to:
        b = _taper(b, w, taper_to)
    return _soften(b, r)


def _inside(y0, y1, zmin=-1e9, xmax=1e9, eps=1e-3):
    """Test for a face: its bounding box lies within y0..y1 (and above zmin, within |x| < xmax)."""
    def test(face):
        bb = face.BoundingBox()
        return (bb.ymin >= y0 - eps and bb.ymax <= y1 + eps and bb.zmin >= zmin - eps
                and max(abs(bb.xmin), abs(bb.xmax)) <= xmax + eps)
    return test


T = 2.6     # band thickness used by most


# ----------------------------------------------------------------- styles
# Each returns (solid, test) where test(face) says "this face is mirror polished".

def hull():
    b = _band(12.0, T)
    b = b.cut(_shell(T - DEPTH, T + 1, -BAR / 2, BAR / 2, gap=False))
    return b, _inside(-BAR / 2, BAR / 2)


def taper():
    b = _band(18.0, T, taper_to=7.0)
    cut = _shell(T - DEPTH, T + 1, -BAR / 2, BAR / 2, gap=False).intersect(_wedge(-42, 42))
    return b.cut(cut), _inside(-BAR / 2, BAR / 2)


def twin():
    b = _band(13.0, T)
    for y in (-2.25, 2.25):
        b = b.cut(_shell(T - 0.6, T + 1, y - 0.5, y + 0.5, gap=False))
    return b, lambda f: _inside(-2.75, -1.75)(f) or _inside(1.75, 2.75)(f)


def signet():
    w, rise, span = 16.0, 2.4, 25.0           # the crown: a thicker plateau over the top of the wrist
    b = _band(w, T, taper_to=7.0)
    crown = _soften(_shell(0.5, T + rise, -w / 2, w / 2, gap=False).intersect(_wedge(-span, span)), 1.2)
    b = b.union(crown)
    cut = _shell(T + rise - DEPTH, T + rise + 1, -BAR / 2, BAR / 2, gap=False).intersect(_wedge(-span + 5, span - 5))
    return b.cut(cut), _inside(-BAR / 2, BAR / 2, zmin=B * 0.5)


def scoop():
    w, t = 18.0, 3.4
    b = _band(w, t, taper_to=8.0, r=1.2)
    R = 60.0                                   # one shallow hollow milled across the top
    cyl = cq.Workplane("XZ").circle(R).extrude(5.0, both=True).translate((0, 0, B + t - 1.3 + R))
    cyl = cyl.edges().fillet(2.0)
    return b.cut(cyl), _inside(-5.0, 5.0, zmin=B + 0.5)


def pocket():
    w, t = 18.0, 3.0
    b = _band(w, t, taper_to=8.0, r=1.1)
    pk = cq.Workplane("XY").box(20.0, 6.0, 20).edges("|Z").fillet(1.0).translate((0, 0, B + t - 1.0 + 10))
    return b.cut(pk), _inside(-3.0, 3.0, zmin=B + 0.5, xmax=10.0)


def dash():
    b = _band(16.0, T, taper_to=7.0)
    for th in (-30.0, 0.0, 30.0):
        cut = _shell(T - DEPTH, T + 1, -BAR / 2, BAR / 2, gap=False).intersect(_wedge(th - 9, th + 9))
        b = b.cut(cut)
    return b, _inside(-BAR / 2, BAR / 2)


def notch():
    w = 16.0
    b = _band(w, T, taper_to=8.0)
    for s in (-1, 1):                          # one bite out of each edge, staggered
        bite = _radial_box(s * 14.0, 9.0, s * (w / 2 - 2.2), s * (w / 2 + 2)) if s > 0 else _radial_box(s * 14.0, 9.0, -(w / 2 + 2), -(w / 2 - 2.2))
        b = b.cut(bite)
    def test(f):
        bb = f.BoundingBox()
        return bb.zmin > B * 0.6 and (bb.xmax - bb.xmin) < 9.6 and (bb.ymax - bb.ymin) < 2.4 and abs((bb.ymax + bb.ymin) / 2) > w / 2 - 2.4 and f.Area() < 30
    return b, test


def slot():
    w, t, sw = 15.0, 3.0, 3.0
    b = _band(w, t, taper_to=8.0)
    cut = _shell(-1, t + 1, -sw / 2, sw / 2, gap=False).intersect(_wedge(-40, 40))
    return b.cut(cut), _inside(-sw / 2, sw / 2, zmin=B * 0.5)


def flat():
    R, d = 26.0, 6.5                          # round here: a rod bent to a circle
    half = math.degrees(math.asin((OPENING / 2) / (R + d / 2))) + 4
    rod = (cq.Workplane("XY").center(R + d / 2, 0).circle(d / 2)
           .revolve(360 - 2 * half, (-(R + d / 2), 0, 0), (-(R + d / 2), 1, 0)))
    rod = rod.rotate((0, 0, 0), (0, 1, 0), 90 + half)     # opening underneath
    try:
        rod = rod.edges().fillet(1.5)
    except Exception:
        pass
    top = R + d - 1.6                          # one flat milled across the top of the rod
    b = rod.cut(cq.Workplane("XY").box(80, 20, 20).translate((0, 0, top + 10)))
    return b, lambda f: f.geomType() == "PLANE" and abs(f.Center().z - top) < 1e-3


def bypass():
    w, t, g = 6.5, 3.0, 1.5
    over = 34.0                                # each rail runs this far past the top
    left = _shell(0, t, -g / 2 - w, -g / 2).intersect(_wedge(-180, over))
    right = _shell(0, t, g / 2, g / 2 + w).intersect(_wedge(-over, 180))
    b = _soften(left, 1.1).union(_soften(right, 1.1))
    for th in (-20.0, 20.0):
        b = b.union(_shell(0.4, t - 1.0, -g / 2 - 0.6, g / 2 + 0.6, gap=False).intersect(_wedge(th - 3, th + 3)))
    def test(f):
        bb = f.BoundingBox()
        return f.geomType() == "PLANE" and abs(abs(f.Center().y) - g / 2) < 1e-3 and bb.zmin > 0
    return b, test


def segments():
    w, t = 13.0, 3.6
    b = _band(w, t, r=1.2)
    cuts = None
    for i in range(-3, 4):
        box = _radial_box(i * 15.0, 1.5, -w, w).cut(_disc(t - 1.6, -w - 1, w + 1))
        cuts = box if cuts is None else cuts.union(box)
    b = b.cut(cuts)
    def test(f):
        bb = f.BoundingBox()
        return bb.zmin > 0 and f.Area() < 40 and (bb.ymax - bb.ymin) > w - 3.5 and f.geomType() in ("PLANE", "CYLINDER", "BSPLINE") and min(bb.xmax - bb.xmin, bb.zmax - bb.zmin) < 2.2
    return b, test


# name: (function, title, one line, guideline broken or None)
STYLES = {
    "hull": (hull, "Hull", "The plan's cuff: a soft flat bar bent open, one fine channel the whole way round", None),
    "taper": (taper, "Taper", "The band swells over the wrist and thins to the ends; a short channel sits on the crown", None),
    "signet": (signet, "Signet", "The ring idea at wrist scale: a slim band flowing up into one raised crown that carries the bar", None),
    "dash": (dash, "Dash", "Three short machined dashes in a row instead of one long bar", "One indentation by default (three)"),
    "twin": (twin, "Twin", "Two fine parallel channels, like rails", "One indentation by default (two)"),
    "pocket": (pocket, "Pocket", "One shallow machined pocket on the crown, polished floor", "A straight channel (this is a pocket)"),
    "scoop": (scoop, "Scoop", "A heavier band with one shallow hollow milled across the top", "A straight channel (this is a curved hollow)"),
    "notch": (notch, "Notch", "A clean bite machined out of each edge, staggered", "One indentation by default (two, on the edges)"),
    "slot": (slot, "Slot", "One long slot cut right through the crown, so skin shows", None),
    "flat": (flat, "Flat", "A round rod with one flat milled along the top; the flat is the light", "A recessed channel (the flat is the feature)"),
    "bypass": (bypass, "Bypass", "Two soft rails pass each other over the wrist; the gap between them is the bar", "One block (reads as two)"),
    "segments": (segments, "Segments", "Seven machined grooves across the top, so it reads as linked blocks", "One indentation by default (seven)"),
}

VARIANTS = {f"b{i:02d}-{name}": {"style": name} for i, name in enumerate(STYLES, 1)}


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


@functools.lru_cache(maxsize=4)
def _assemble(style, form):
    body, test = STYLES[style][0]()
    solid = body.val()
    pts = [f.Center() for f in solid.Faces() if test(f)]
    return body, [(c.x, c.y, c.z) for c in pts]


def build(**p):
    return _assemble(**p)[0]


def mirror_points(**p):
    return _assemble(**p)[1]


def sheet():
    return [(name, name.split("-")[0].upper(), STYLES[v["style"]][1], STYLES[v["style"]][2], STYLES[v["style"]][3], "bracelet")
            for name, v in VARIANTS.items()]
