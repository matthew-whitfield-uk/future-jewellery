"""Ring concept variants (B4, round 1: the ring).

Nine rings in clearly different styles, each one block of silver carrying one
bar of light. They are sketches to react to, not finished designs: every
number below is a first guess and can be regenerated.

Conventions: millimetres, Z up, the finger runs along Y, the top of the hand
is +Z and the front view (-Y) looks down the finger through the ring.

Each concept is a function returning one solid, plus a mirror region saying
which faces are mirror polished (the bar and its lips). The rest is brushed.
"""
import math

import cadquery as cq
import numpy as np

NAME = "ring"
DESIGN_LANGUAGE_VERSION = "1.1"

# UK ring size -> inner diameter in mm. Nominal value for size P only; B5b owns
# the full, sourced size table and this should import it once B5b is merged.
RING_INNER_DIAMETER = {"P": 17.8}

# Defaults from spec/params.yaml (design language 1.1).
BAR_WIDTH = 1.5
BAR_DEPTH = 0.8
EDGE_RADIUS = 1.0
CHAMFER = 0.4
BORE_RADIUS = 0.6      # comfort radius where the ring meets the finger

DEBUG = False

PARAMS = {"concept": "tower", "ring_size": "P", "dims": {}}


# ---------------------------------------------------------------- helpers

class Where(cq.Selector):
    """Select edges by a plain function."""

    def __init__(self, test):
        self.test = test

    def filter(self, objs):
        return [o for o in objs if self.test(o)]


def _pts(e, n=5):
    return [e.positionAt(t) for t in np.linspace(0, 1, n)]


def on_bore(e, r_in, tol=1e-3):
    return all(abs(math.hypot(p.x, p.z) - r_in) < tol for p in _pts(e))


def soften(wp, test, radius, label, kind="fillet", fallbacks=(0.75, 0.5)):
    """Fillet or chamfer the edges picked by test. Falls back to smaller sizes
    and finally leaves the edges alone, with a printed note, if the kernel
    cannot build it."""
    for scale in (1.0, *fallbacks):
        r = radius * scale
        try:
            sel = wp.edges(Where(test))
            if not sel.vals():
                print(f"  note: {label}: no edges matched")
                return wp
            out = sel.fillet(r) if kind == "fillet" else sel.chamfer(r)
            if out.val().isValid() and len(out.val().Solids()) == 1:
                if scale != 1.0:
                    print(f"  note: {label}: {kind} reduced to {r:.2f} mm")
                return out
        except Exception as exc:
            if DEBUG:
                print(f"  debug: {label} at {r:.2f}: {type(exc).__name__}: {str(exc)[:120]}")
    print(f"  note: {label}: {kind} failed, edges left as cut")
    return wp


def annulus(r_in, r_out, width):
    return cq.Workplane("XZ").circle(r_out).circle(r_in).extrude(width / 2, both=True)


def bore_cutter(r_in, length=60):
    return cq.Workplane("XZ").circle(r_in).extrude(length / 2, both=True)


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0).translate(
        ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))


def comfort(wp, r_in, radius=BORE_RADIUS):
    return soften(wp, lambda e: on_bore(e, r_in), radius, "bore comfort radius")


def in_box(x0, x1, y0, y1, z0, z1):
    def test(p):
        return ((p[:, 0] > x0) & (p[:, 0] < x1) & (p[:, 1] > y0) & (p[:, 1] < y1)
                & (p[:, 2] > z0) & (p[:, 2] < z1))
    return test


LIP = CHAMFER + 0.06    # how far the mirror region reaches past the bar to take in its lips
BIG = 100.0


# ---------------------------------------------------------------- concepts

def tower(r_in, d):
    """A tall post over the finger with a slit of daylight cut through it."""
    r_out = r_in + d["band_thickness"]
    hw, hd, top = d["block_width"] / 2, d["block_depth"] / 2, d["top"]
    block = box(-hw, hw, -hd, hd, 0, top)
    block = block.edges(Where(lambda e: e.Center().z > 0.1)).fillet(EDGE_RADIUS)
    band = annulus(r_in, r_out, d["band_width"])
    band = soften(band, lambda e: not on_bore(e, r_in), EDGE_RADIUS, "band rim")
    body = band.union(block, clean=False).cut(bore_cutter(r_in), clean=False)
    body = comfort(body, r_in)
    z0, z1 = d["slit_bottom"], d["slit_top"]
    body = body.cut(box(-BAR_WIDTH / 2, BAR_WIDTH / 2, -BIG, BIG, z0, z1))
    body = soften(
        body,
        lambda e: abs(abs(e.Center().y) - hd) < 1e-3 and abs(e.Center().x) < BAR_WIDTH / 2 + 1e-3
        and z0 - 1e-3 < e.Center().z < z1 + 1e-3,
        CHAMFER, "slit lips", kind="chamfer")
    mirror = in_box(-BAR_WIDTH / 2 - LIP, BAR_WIDTH / 2 + LIP, -BIG, BIG, z0 - LIP, z1 + LIP)
    return body, mirror


def quad(r_in, d):
    """Square outside, round inside: a block with a finger hole and a bar on the roof."""
    s, w = d["side"] / 2, d["width"] / 2
    body = cq.Workplane("XZ").rect(2 * s, 2 * s).extrude(w, both=True)
    body = body.edges("|Y").fillet(d["corner_radius"])
    body = body.cut(bore_cutter(r_in), clean=False)
    body = soften(body, lambda e: not on_bore(e, r_in) and abs(abs(e.Center().y) - w) < 1e-3,
                  EDGE_RADIUS, "outer rim")
    body = comfort(body, r_in)
    hl = d["bar_length"] / 2
    body = body.cut(box(-hl, hl, -BAR_WIDTH / 2, BAR_WIDTH / 2, s - BAR_DEPTH, s + 1))
    body = soften(body, lambda e: abs(e.Center().z - s) < 1e-3 and abs(e.Center().y) < BAR_WIDTH / 2 + 1e-3
                  and abs(e.Center().x) < hl + 1e-3, CHAMFER, "bar lips", kind="chamfer")
    mirror = in_box(-hl - LIP, hl + LIP, -BAR_WIDTH / 2 - LIP, BAR_WIDTH / 2 + LIP, s - BAR_DEPTH - 0.05, BIG)
    return body, mirror


def ledge(r_in, d):
    """A slab that sits on the band and cantilevers out to one side."""
    r_out = r_in + d["band_thickness"]
    x0, x1, hd, z0, z1 = d["slab_x0"], d["slab_x1"], d["slab_depth"] / 2, d["slab_bottom"], d["slab_top"]
    slab = box(x0, x1, -hd, hd, z0, z1).edges().fillet(EDGE_RADIUS)
    band = annulus(r_in, r_out, d["band_width"])
    band = soften(band, lambda e: not on_bore(e, r_in), EDGE_RADIUS, "band rim")
    body = band.union(slab, clean=False).cut(bore_cutter(r_in), clean=False)
    body = comfort(body, r_in)
    yc = d["bar_offset"]
    bx0, bx1 = x0 + d["bar_margin"], x1 - d["bar_margin"]
    body = body.cut(box(bx0, bx1, yc - BAR_WIDTH / 2, yc + BAR_WIDTH / 2, z1 - BAR_DEPTH, z1 + 1))
    body = soften(body, lambda e: abs(e.Center().z - z1) < 1e-3 and abs(e.Center().y - yc) < BAR_WIDTH / 2 + 1e-3
                  and bx0 - 1e-3 < e.Center().x < bx1 + 1e-3, CHAMFER, "bar lips", kind="chamfer")
    mirror = in_box(bx0 - LIP, bx1 + LIP, yc - BAR_WIDTH / 2 - LIP, yc + BAR_WIDTH / 2 + LIP,
                    z1 - BAR_DEPTH - 0.05, BIG)
    return body, mirror


def stele(r_in, d):
    """One thin plate standing across the hand, with a letterbox of light."""
    r_out = r_in + d["band_thickness"]
    t, top = d["plate_thickness"] / 2, d["top"]
    plate = cq.Workplane("XZ").circle(r_out).extrude(t, both=True).union(
        box(-r_out, r_out, -t, t, 0, top), clean=False)
    plate = plate.edges(Where(lambda e: abs(e.Center().z - top) < 1e-3 and abs(abs(e.Center().x) - r_out) < 1e-3)
                        ).fillet(d["top_corner_radius"])
    body = plate.cut(bore_cutter(r_in), clean=False)
    body = soften(body, lambda e: not on_bore(e, r_in) and abs(abs(e.Center().y) - t) < 1e-3,
                  EDGE_RADIUS, "plate rim")
    body = comfort(body, r_in)
    hl, z0 = d["bar_length"] / 2, d["bar_bottom"]
    z1 = z0 + BAR_WIDTH
    body = body.cut(box(-hl, hl, -BIG, BIG, z0, z1))
    body = soften(body, lambda e: abs(abs(e.Center().y) - t) < 1e-3 and abs(e.Center().x) < hl + 1e-3
                  and z0 - 1e-3 < e.Center().z < z1 + 1e-3, CHAMFER, "slot lips", kind="chamfer")
    mirror = in_box(-hl - LIP, hl + LIP, -BIG, BIG, z0 - LIP, z1 + LIP)
    return body, mirror


def span(r_in, d):
    """Two piers with a gap between them, and the bar left standing as a bridge."""
    r_out = r_in + d["band_thickness"]
    g, x1, hw, top = d["gap"] / 2, d["pier_outer"], d["width"] / 2, d["pier_top"]
    body = annulus(r_in, r_out, d["width"])
    for sign in (1, -1):
        body = body.union(box(min(sign * g, sign * x1), max(sign * g, sign * x1), -hw, hw, 0, top), clean=False)
    body = body.cut(bore_cutter(r_in), clean=False)
    try:
        body = body.clean()
    except Exception:
        pass
    # Pier corners first (the edges running front to back), then the whole outline front and back.
    body = soften(body, lambda e: e.geomType() == "LINE" and abs(e.Center().y) < 1e-3 and e.Center().z > top - 1e-3,
                  EDGE_RADIUS, "pier top corners")
    body = soften(body, lambda e: not on_bore(e, r_in) and abs(abs(e.Center().y) - hw) < 1e-3
                  and all(abs(abs(p.y) - hw) < 1e-3 for p in _pts(e)), EDGE_RADIUS, "outline")
    body = comfort(body, r_in)
    bx, bz0, bz1 = d["bar_half_length"], d["bar_bottom"], d["bar_top"]
    body = body.union(box(-bx, bx, -BAR_WIDTH / 2, BAR_WIDTH / 2, bz0, bz1), clean=False)
    body = soften(body, lambda e: abs(e.Center().z - bz1) < 1e-3 and abs(e.Center().y) < BAR_WIDTH / 2 + 1e-3,
                  0.2, "bar top edges", kind="chamfer", fallbacks=())
    mirror = in_box(-bx - 0.05, bx + 0.05, -BAR_WIDTH / 2 - 0.05, BAR_WIDTH / 2 + 0.05, bz0 - 0.05, BIG)
    return body, mirror


def pebble(r_in, d):
    """A soft, river-worn dome with one crisp cut across it."""
    r_out = r_in + d["band_thickness"]
    a, c, zc = d["dome_radius"], d["dome_height"], d["dome_centre_z"]
    # The dome is the top half of a flattened sphere. Below its widest point the
    # sides drop straight down to the finger, so nothing thin curls underneath.
    dome = cq.Workplane("XY").add(cq.Solid.revolve(_quarter_ellipse(a, c), 360, cq.Vector(0, 0, 0), cq.Vector(0, 0, 1)))
    dome = dome.translate((0, 0, zc)).union(cq.Workplane("XY").circle(a).extrude(zc), clean=False)
    band = annulus(r_in, r_out, d["band_width"])
    band = soften(band, lambda e: not on_bore(e, r_in), d["band_rim_radius"], "band rim")
    body = band.union(dome, clean=False).cut(bore_cutter(r_in), clean=False)
    # A smaller comfort radius here: the kernel cannot build 0.6 where the dome's sides meet the finger.
    body = soften(body, lambda e: on_bore(e, r_in) and e.geomType() != "LINE", 0.3, "bore comfort radius",
                  fallbacks=())
    top = zc + c
    floor = top - d["bar_depth"]
    body = body.cut(box(-BIG, BIG, -BAR_WIDTH / 2, BAR_WIDTH / 2, floor, top + 1), clean=False)
    body = soften(body, lambda e: e.Center().z > floor + 0.05 and abs(abs(e.Center().y) - BAR_WIDTH / 2) < 1e-3,
                  0.3, "bar lips", kind="chamfer", fallbacks=(0.67,))
    mirror = in_box(-BIG, BIG, -BAR_WIDTH / 2 - 0.4, BAR_WIDTH / 2 + 0.4, floor - 0.05, BIG)
    return body, mirror


def _quarter_ellipse(a, c):
    """A quarter ellipse in the XZ plane (x >= 0, z >= 0) as a face, to revolve about Z."""
    arc = cq.Edge.makeEllipse(a, c, pnt=cq.Vector(0, 0, 0), dir=cq.Vector(0, -1, 0), xdir=cq.Vector(1, 0, 0),
                              angle1=0, angle2=90)
    origin = cq.Vector(0, 0, 0)
    edges = [arc, cq.Edge.makeLine(arc.endPoint(), origin), cq.Edge.makeLine(origin, arc.startPoint())]
    return cq.Face.makeFromWires(cq.Wire.assembleEdges(edges))


def girdle(r_in, d):
    """A plain heavy band. The bar runs all the way round, off centre."""
    r_out = r_in + d["band_thickness"]
    w, yc = d["band_width"] / 2, d["bar_offset"]
    body = annulus(r_in, r_out, d["band_width"])
    body = soften(body, lambda e: not on_bore(e, r_in), EDGE_RADIUS, "band rim")
    body = comfort(body, r_in, 0.8)
    groove = cq.Workplane("XZ").circle(r_out + 1).circle(r_out - BAR_DEPTH).extrude(BAR_WIDTH / 2, both=True)
    body = body.cut(groove.translate((0, yc, 0)))
    body = soften(body, lambda e: e.geomType() == "CIRCLE" and abs(e.radius() - r_out) < 1e-3
                  and abs(e.Center().y - yc) < BAR_WIDTH / 2 + 1e-3, CHAMFER, "bar lips", kind="chamfer")

    def mirror(p):
        rad = np.hypot(p[:, 0], p[:, 2])
        return (np.abs(p[:, 1] - yc) < BAR_WIDTH / 2 + LIP) & (rad > r_out - BAR_DEPTH - 0.05)
    return body, mirror


def facet(r_in, d):
    """Eight flats, every edge crisp, tapering from a wide top to a narrow base."""
    a = d["apothem"]
    circum = a / math.cos(math.radians(22.5))
    body = cq.Workplane("XZ").polygon(8, 2 * circum).extrude(d["width_top"], both=True)
    body = body.rotate((0, 0, 0), (0, 1, 0), 22.5)
    ht, hb = d["width_top"] / 2, d["width_bottom"] / 2

    def hw(z):
        return hb + (ht - hb) * (z + a) / (2 * a)
    zz = a + 2
    wedge = cq.Workplane("YZ").polyline(
        [(-hw(zz), zz), (hw(zz), zz), (hw(-zz), -zz), (-hw(-zz), -zz)]).close().extrude(20, both=True)
    body = body.intersect(wedge).cut(bore_cutter(r_in), clean=False)
    body = soften(body, lambda e: not on_bore(e, r_in), CHAMFER, "all outer edges", kind="chamfer")
    body = comfort(body, r_in)
    body = body.cut(box(-BAR_WIDTH / 2, BAR_WIDTH / 2, -BIG, BIG, a - BAR_DEPTH, a + 1))
    body = soften(body, lambda e: abs(e.Center().z - a) < 1e-3 and abs(abs(e.Center().x) - BAR_WIDTH / 2) < 1e-3,
                  CHAMFER, "bar lips", kind="chamfer")
    mirror = in_box(-BAR_WIDTH / 2 - LIP, BAR_WIDTH / 2 + LIP, -BIG, BIG, a - BAR_DEPTH - 0.05, BIG)
    return body, mirror


def rift(r_in, d):
    """A heavy flat-topped band, cut clean through. The bar is the gap."""
    r_out = r_in + d["band_thickness"]
    table = d["table_height"]
    body = annulus(r_in, r_out, d["band_width"]).cut(box(-BIG, BIG, -BIG, BIG, table, BIG))
    body = soften(body, lambda e: not on_bore(e, r_in), EDGE_RADIUS, "outer edges")
    body = comfort(body, r_in, 0.8)
    ang = math.radians(d["skew_degrees"])
    slot = box(-BAR_WIDTH / 2, BAR_WIDTH / 2, -BIG, BIG, 0, BIG).rotate((0, 0, 0), (0, 0, 1), d["skew_degrees"])
    body = body.cut(slot)

    def off(p):          # signed distance from the middle plane of the slot
        return p.x * math.cos(ang) + p.y * math.sin(ang)
    body = soften(body, lambda e: e.Center().z > 0 and all(abs(abs(off(p)) - BAR_WIDTH / 2) < 1e-3 for p in _pts(e)),
                  CHAMFER, "gap lips", kind="chamfer", fallbacks=(0.75, 0.5))

    def mirror(p):
        dist = np.abs(p[:, 0] * math.cos(ang) + p[:, 1] * math.sin(ang))
        return (dist < BAR_WIDTH / 2 + LIP) & (p[:, 2] > 0)
    return body, mirror


# ---------------------------------------------------------------- round 2
# After Matt's first reaction (1 Dec 2026): simple forms that flow, generous
# radii, and one indentation that looks machined on purpose.

def _soft_band(r_in, r_out, width, rim, comfort_radius=0.8):
    body = annulus(r_in, r_out, width)
    body = soften(body, lambda e: not on_bore(e, r_in), rim, "band rim")
    return comfort(body, r_in, comfort_radius)


def cushion(r_in, d):
    """A soft square with a finger hole and one round-ended slot milled into the roof."""
    s, w = d["side"] / 2, d["width"] / 2
    body = cq.Workplane("XZ").rect(2 * s, 2 * s).extrude(w, both=True)
    body = body.edges("|Y").fillet(d["corner_radius"])
    body = body.cut(bore_cutter(r_in), clean=False)
    body = soften(body, lambda e: not on_bore(e, r_in) and abs(abs(e.Center().y) - w) < 1e-3,
                  d["rim_radius"], "outer rim")
    body = comfort(body, r_in, 0.8)
    slot = cq.Workplane("XY").slot2D(d["bar_length"], BAR_WIDTH).extrude(BAR_DEPTH + 1).translate((0, 0, s - BAR_DEPTH))
    body = body.cut(slot, clean=False)
    body = soften(body, lambda e: abs(e.Center().z - s) < 1e-3 and abs(e.Center().y) < BAR_WIDTH / 2 + 1e-3,
                  0.25, "slot lips", kind="chamfer", fallbacks=())
    hl = d["bar_length"] / 2
    mirror = in_box(-hl - 0.3, hl + 0.3, -BAR_WIDTH / 2 - 0.3, BAR_WIDTH / 2 + 0.3, s - BAR_DEPTH - 0.05, BIG)
    return body, mirror


def taper(r_in, d):
    """A band that swells from a slim base to a broad top, with one valley that fades out at both ends."""
    lift = (d["top_thickness"] - d["base_thickness"]) / 2
    r_out = r_in + (d["top_thickness"] + d["base_thickness"]) / 2
    ht, hb = d["width_top"] / 2, d["width_base"] / 2
    body = cq.Workplane("XZ").center(0, lift).circle(r_out).extrude(ht + 1, both=True)
    top, base = r_out + lift, -r_out + lift

    def hw(z):
        return hb + (ht - hb) * (z - base) / (top - base)
    wedge = cq.Workplane("YZ").polyline(
        [(-hw(top + 2), top + 2), (hw(top + 2), top + 2), (hw(base - 2), base - 2), (-hw(base - 2), base - 2)]
    ).close().extrude(20, both=True)
    body = body.intersect(wedge, clean=False).cut(bore_cutter(r_in), clean=False)
    body = soften(body, lambda e: not on_bore(e, r_in), d["rim_radius"], "outer rim")
    body = comfort(body, r_in, 0.6)
    floor = top - d["valley_depth"]
    body = body.cut(box(-BIG, BIG, -BAR_WIDTH / 2, BAR_WIDTH / 2, floor, BIG), clean=False)
    body = soften(body, lambda e: e.Center().z > floor + 0.02 and abs(abs(e.Center().y) - BAR_WIDTH / 2) < 1e-3,
                  0.25, "valley lips", kind="chamfer", fallbacks=())
    mirror = in_box(-BIG, BIG, -BAR_WIDTH / 2 - 0.3, BAR_WIDTH / 2 + 0.3, floor - 0.05, BIG)
    return body, mirror


def scallop(r_in, d):
    """A heavy rounded band with one flat milled across the top, leaning slightly."""
    r_out = r_in + d["band_thickness"]
    body = _soft_band(r_in, r_out, d["band_width"], d["rim_radius"])
    z = r_out - d["flat_depth"]
    cutter = box(-BIG, BIG, -BIG, BIG, z, BIG).rotate((0, 0, z), (1, 0, z), d["lean_degrees"])
    body = body.cut(cutter, clean=False)
    lean = math.radians(d["lean_degrees"])

    def mirror(p):       # the milled plane itself
        height = (p[:, 2] - z) * math.cos(lean) - p[:, 1] * math.sin(lean)
        return (np.abs(height) < 0.02) & (p[:, 2] > 0)
    return body, mirror


def notch(r_in, d):
    """A heavy rounded band with one round-bottomed valley milled across it, off centre."""
    r_out = r_in + d["band_thickness"]
    body = _soft_band(r_in, r_out, d["band_width"], d["rim_radius"])
    rc, depth = d["cutter_radius"], d["valley_depth"]
    cutter = cq.Workplane("XZ").center(0, r_out + rc - depth).circle(rc).extrude(BIG, both=True)
    cutter = cutter.rotate((0, 0, 0), (0, 1, 0), d["turn_degrees"])
    body = body.cut(cutter, clean=False)
    turn = math.radians(d["turn_degrees"])
    cx, cz = (r_out + rc - depth) * math.sin(turn), (r_out + rc - depth) * math.cos(turn)

    def mirror(p):
        return np.abs(np.hypot(p[:, 0] - cx, p[:, 2] - cz) - rc) < 0.02
    return body, mirror


def groove(r_in, d):
    """A cushion-edged band with a round-bottomed groove all the way round, off centre."""
    r_out = r_in + d["band_thickness"]
    body = _soft_band(r_in, r_out, d["band_width"], d["rim_radius"])
    rc, depth, yc = d["cutter_radius"], d["groove_depth"], d["groove_offset"]
    ring = cq.Solid.makeTorus(r_out + rc - depth, rc, cq.Vector(0, yc, 0), cq.Vector(0, 1, 0))
    body = body.cut(cq.Workplane("XY").add(ring), clean=False)

    def mirror(p):
        rad = np.hypot(p[:, 0], p[:, 2]) - (r_out + rc - depth)
        return np.abs(np.hypot(rad, p[:, 1] - yc) - rc) < 0.02
    return body, mirror


def dish(r_in, d):
    """A soft square with a finger hole and one shallow round dish milled into the roof."""
    s, w = d["side"] / 2, d["width"] / 2
    body = cq.Workplane("XZ").rect(2 * s, 2 * s).extrude(w, both=True)
    body = body.edges("|Y").fillet(d["corner_radius"])
    body = body.cut(bore_cutter(r_in), clean=False)
    body = soften(body, lambda e: not on_bore(e, r_in) and abs(abs(e.Center().y) - w) < 1e-3,
                  d["rim_radius"], "outer rim")
    body = comfort(body, r_in, 0.8)
    rc, depth = d["cutter_radius"], d["dish_depth"]
    ball = cq.Workplane("XY").sphere(rc).translate((0, 0, s + rc - depth))
    body = body.cut(ball, clean=False)

    def mirror(p):
        return np.abs(np.linalg.norm(p - np.array([0, 0, s + rc - depth]), axis=1) - rc) < 0.02
    return body, mirror


# Starting dimensions for each concept, in mm. All of them are first guesses.
CONCEPTS = {
    "tower": (tower, dict(band_thickness=2.4, band_width=5.5, block_width=8.5, block_depth=8.0,
                          top=18.5, slit_bottom=12.3, slit_top=16.8)),
    "quad": (quad, dict(side=23.0, width=6.0, corner_radius=3.0, bar_length=13.0)),
    "ledge": (ledge, dict(band_thickness=2.4, band_width=5.5, slab_x0=-5.0, slab_x1=12.5, slab_depth=7.5,
                          slab_bottom=9.5, slab_top=14.0, bar_offset=-1.5, bar_margin=2.0)),
    "stele": (stele, dict(band_thickness=2.4, plate_thickness=4.0, top=16.5, top_corner_radius=2.0,
                          bar_length=12.0, bar_bottom=11.5)),
    "span": (span, dict(band_thickness=2.6, width=7.0, gap=5.5, pier_outer=8.0, pier_top=14.6,
                        bar_half_length=7.0, bar_bottom=13.0, bar_top=15.0)),
    "pebble": (pebble, dict(band_thickness=2.0, band_width=4.5, band_rim_radius=1.2, dome_radius=7.5,
                            dome_height=5.0, dome_centre_z=9.6, bar_depth=0.8)),
    "girdle": (girdle, dict(band_thickness=2.6, band_width=9.0, bar_offset=1.5)),
    "facet": (facet, dict(apothem=11.7, width_top=9.5, width_bottom=4.5)),
    "rift": (rift, dict(band_thickness=3.0, band_width=8.0, table_height=11.0, skew_degrees=20.0)),
    # Round 2
    "cushion": (cushion, dict(side=23.5, width=7.0, corner_radius=6.5, rim_radius=1.6, bar_length=8.0)),
    "taper": (taper, dict(base_thickness=2.2, top_thickness=3.6, width_base=4.5, width_top=10.0,
                          rim_radius=1.2, valley_depth=0.9)),
    "scallop": (scallop, dict(band_thickness=3.0, band_width=7.5, rim_radius=1.6, flat_depth=1.0, lean_degrees=6.0)),
    "notch": (notch, dict(band_thickness=3.0, band_width=8.0, rim_radius=1.6, cutter_radius=2.5,
                          valley_depth=0.9, turn_degrees=18.0)),
    "groove": (groove, dict(band_thickness=3.0, band_width=8.5, rim_radius=2.0, cutter_radius=1.2,
                            groove_depth=0.8, groove_offset=1.6)),
    "dish": (dish, dict(side=23.5, width=7.0, corner_radius=6.5, rim_radius=1.6, cutter_radius=7.0, dish_depth=0.8)),
}

VARIANTS = {f"ring-{key}": {"concept": key, "dims": dims} for key, (_, dims) in CONCEPTS.items()}


def _make(concept, ring_size, dims):
    fn, defaults = CONCEPTS[concept]
    return fn(RING_INNER_DIAMETER[ring_size] / 2, {**defaults, **dims})


def build(concept, ring_size, dims):
    return _make(concept, ring_size, dims)[0]


def mirror_region(concept, ring_size, dims):
    return _make(concept, ring_size, dims)[1]
