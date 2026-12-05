"""Monolith ring v0 (B5b). One block of silver on a band, carrying one bar.

Axes: millimetres, Z up. The finger passes along Y, so the front view
(-Y) looks through the ring. The block sits on top (+Z) and its top face
carries the bar.

How the solid is made:

    taper   the front silhouette (band circle and block, joined by straight
            shoulders) is extruded along the finger and intersected with the
            side silhouette (block width tapering down to the band width).
    step    a plain band with a plain box on top, no shoulders.

Then the finger hole is cut, edges are rounded (soft by default), the edges
that frame the bar face get the crisp chamfer, the bar channel is cut with
chamfered lips, and a small flat is cut inside under the block for the
hallmark.

Defaults come from spec/params.yaml. Anything this piece sets differently is
listed in OVERRIDES with its reason. The bar is a placeholder channel until
B3 decides how the bar is made.
"""
import math
from pathlib import Path

import cadquery as cq
import yaml

NAME = "monolith"
DESIGN_LANGUAGE_VERSION = "2.0"

_SPEC = yaml.safe_load((Path(__file__).resolve().parents[2] / "spec" / "params.yaml").read_text())
_STYLE = {k: v["value"] for k, v in _SPEC["style"].items()}
_FIXED = {k: v["value"] for k, v in _SPEC["fixed"].items()}
_PIECE = _SPEC["pieces"]["monolith"]

# UK ring sizes. BS 6820:1987: size C has an inner circumference of 40 mm and
# each whole letter adds 1.25 mm (half sizes add 0.625 mm).
# Source: https://en.wikipedia.org/wiki/Ring_size#United_Kingdom,_Ireland_and_Australia
# (citing BS 6820:1987), read 30 Nov 2026. A maker's own mandrel can differ by
# a few tenths of a millimetre; confirm against theirs before a sample is cut.
UK_SIZE_C_CIRCUMFERENCE = 40.0
UK_SIZE_STEP = 1.25


def uk_inner_diameter(size: str) -> float:
    """Inner diameter in mm for a UK size such as "P" or "P 1/2"."""
    text = size.upper().replace("UK", "").replace("½", " 1/2").strip()
    letter, half = text[0], ("1/2" in text or text.endswith(".5"))
    if not ("A" <= letter <= "Z"):
        raise ValueError(f"not a UK ring size: {size!r}")
    steps = ord(letter) - ord("C") + (0.5 if half else 0.0)
    return (UK_SIZE_C_CIRCUMFERENCE + UK_SIZE_STEP * steps) / math.pi


PARAMS = {
    "ring_size": _PIECE["ring_size_default"].replace("UK", "").strip(),   # UK P
    # Block: the plan's 10 x 14 mm face.
    "block_across": _PIECE["envelope"]["block_length"],   # 14, across the finger (X)
    "block_along": _PIECE["envelope"]["block_width"],     # 10, along the finger (Y)
    "block_top": 4.5,          # silver above the finger hole at the centre of the block
    "block_wall": 4.0,         # height of the block's upright sides (style.min_slab_edge)
    "shoulder": "taper",       # "taper": band rises into the block. "step": box on a band. "slab": one slab with a hole.
    "belt_radius": 2.0,        # softens the line where the upright sides turn into the shoulders
    # Band
    "band_thickness": 2.2,
    "band_width": 6.0,         # at the palm side
    "taper_end": -3.0,         # height (Z, from the ring centre) where the band reaches band_width
    "taper_flow": 12.0,        # radius that blends the taper into the band
    # Bar (placeholder channel until B3)
    "bar_axis": "long",        # "long" or "short" side of the block face
    "bar_offset": 0.0,         # sideways shift from the centre line
    "bar_width": _STYLE["bar_width"],
    "bar_depth": _STYLE["bar_depth"],
    "bar_end_margin": _PIECE["overrides"]["bar_end_margin"]["value"],   # 0: runs edge to edge
    # Edges
    "edge_radius": _STYLE["edge_radius"],
    "corner_radius": _STYLE["edge_radius"],   # the four upright corners of the block
    "inner_radius": _STYLE["inner_corner_radius"],   # comfort edge of the finger hole
    "face_edge": "chamfer",    # "chamfer" (primary, crisp) or "radius" (soft)
    "chamfer": _STYLE["chamfer"],
    "bar_lip_chamfer": _STYLE["chamfer"],
    # Hallmark flat inside, under the block: long side along the finger.
    "hallmark_length": _FIXED["hallmark_zone"]["length"],
    "hallmark_width": _FIXED["hallmark_zone"]["width"],
}

# Where the default model differs from spec/params.yaml, and why.
OVERRIDES = {
    "bar_end_margin": "0 instead of 2.0: the plan has the channel running across the whole block face (already in params.yaml).",
    "band_thickness": "2.0, above the 1.6 minimum: a 1.0 mm outer radius and a 0.5 mm comfort radius need 2.0 to leave any band between them.",
    "block_wall": "3.0: the block's upright side is the slab edge the eye reads, so it sits at the visible-mass minimum.",
}

PARAMS["bar_angle"] = 0.0          # degrees the bar is turned on the face (45 = corner to corner on a square)
PARAMS["bar_wrap"] = False         # True: the channel carries on round the whole ring
PARAMS["taper_style"] = "straight" # "straight" sides, or "curve": one S-curve from the face to the band
PARAMS["shoulder_sweep"] = False   # True: the shoulders sweep in with a concave curve, seen from the front
PARAMS["bar_open"] = 0.0           # length of the line that is cut right through to the finger (0 = none)
PARAMS["line_finish"] = "mirror"   # finish of the line: "mirror", "satin", "blasted", "blackened" or "inlay"
                                   # (blackened: only the channel is oxidised dark; the chamfers stay mirror)
PARAMS["slot_finish"] = "body"     # rail only: finish of the walls of the through slot:
                                   # "body" (brushed), "blackened" or "blasted"
PARAMS["rail"] = False             # True: the line is cut right through the face and down both shoulders,
                                   # so the ring is two rails joined only at the palm side
PARAMS["rail_join_z"] = 0.0        # height (from the ring centre) below which the two rails stay joined
PARAMS["edge_style"] = "radius"   # "radius" (soft by default) or "chamfer" (the sharp departure)

_SIGNET = {"block_across": 12.0, "block_along": 12.0}

VARIANTS = {
    # Matt's two picks from rounds 1 and 2 (1 and 5 Dec). Everything else was discarded; it is in git history.
    "monolith-signet-across": {**_SIGNET},
    "monolith-signet-across-uk-t": {**_SIGNET, "ring_size": "T"},
    "monolith-signet-orbit": {**_SIGNET, "bar_wrap": True},
    # Round 3 (Matt, 5 Dec): across and orbit are the keepers. Quieter versions of each.
    # The face is 12 mm, the width of the Hull bracelet, and carries the same 1.5 mm line.
    "monolith-across-fine": {**_SIGNET, "bar_width": 1.0, "bar_depth": 0.6},
    "monolith-across-shallow": {**_SIGNET, "bar_depth": 0.4, "bar_lip_chamfer": 0.2},
    "monolith-across-pure": {**_SIGNET, "face_edge": "radius", "bar_lip_chamfer": 0.2},
    "monolith-across-low": {**_SIGNET, "block_top": 3.5, "block_wall": 3.0},
    "monolith-orbit-fine": {**_SIGNET, "bar_wrap": True, "bar_width": 1.0, "bar_depth": 0.6},
    "monolith-orbit-pure": {**_SIGNET, "bar_wrap": True, "face_edge": "radius", "bar_lip_chamfer": 0.2},
    "monolith-orbit-band": {**_SIGNET, "bar_wrap": True, "band_width": 9.0, "block_top": 3.5, "block_wall": 3.0},
    # Matt, 5 Dec (later): the top completely open to the skin, held only by the back of the ring.
    "monolith-across-rail": {**_SIGNET, "rail": True, "bar_width": 2.0, "band_width": 8.0},
    "monolith-across-rail-fine": {**_SIGNET, "rail": True, "band_width": 8.0},
    "monolith-across-rail-slim": {**_SIGNET, "rail": True, "bar_width": 2.0},
    # Matt's pick (rail fine) on a thinner band
    "monolith-across-rail-fine-slim": {**_SIGNET, "rail": True},
    "monolith-across-rail-fine-mid": {**_SIGNET, "rail": True, "band_width": 7.0},
    "monolith-across-rail-fine-slim-deep": {**_SIGNET, "rail": True, "band_thickness": 2.6},
    "monolith-across-rail-wide": {**_SIGNET, "rail": True, "bar_width": 5.0, "band_width": 9.0, "bar_lip_chamfer": 0.2},
    # Matt, 5 Dec: cut the line right through so skin shows; the line need not be polished.
    "monolith-across-open": {**_SIGNET, "bar_open": 8.0},
    "monolith-across-split": {**_SIGNET, "bar_open": 12.0},
    "monolith-orbit-open": {**_SIGNET, "bar_wrap": True, "bar_open": 8.0},
    # dark against texture, on the picked ring and on the closed line
    "monolith-across-rail-fine-dark": {**_SIGNET, "rail": True, "band_width": 8.0, "slot_finish": "blackened"},
    "monolith-across-rail-fine-blasted": {**_SIGNET, "rail": True, "band_width": 8.0, "slot_finish": "blasted"},
    "monolith-across-dark": {**_SIGNET, "line_finish": "blackened"},
    # a flush dark inlay: the pocket is drawn 0.03 mm deep only so the line is its own face
    "monolith-across-inlay": {**_SIGNET, "line_finish": "inlay", "bar_depth": 0.03, "bar_lip_chamfer": 0.01},
    "monolith-orbit-inlay": {**_SIGNET, "bar_wrap": True, "line_finish": "inlay", "bar_depth": 0.12, "bar_lip_chamfer": 0.01},
    "monolith-across-satin": {**_SIGNET, "line_finish": "satin"},
    "monolith-across-blasted": {**_SIGNET, "line_finish": "blasted"},
    "monolith-orbit-satin": {**_SIGNET, "bar_wrap": True, "line_finish": "satin"},
    "monolith-orbit-blasted": {**_SIGNET, "bar_wrap": True, "line_finish": "blasted"},
}

VARIANT_NOTES = {
    "monolith-signet-across-uk-t": "Across at UK T, the second size.",
    "monolith-signet-across": "Square 12 x 12 mm signet, bar centred, running across the finger.",
    "monolith-signet-orbit": "The centred bar carries on down the shoulders and all the way round the band.",
    "monolith-across-fine": "Across with a finer line: 1.0 mm wide, 0.6 deep.",
    "monolith-across-shallow": "Across with the line half as deep (0.4 mm), so its floor catches light from more angles.",
    "monolith-across-pure": "Across with no polished chamfer round the face: the line is the only crisp thing on the ring.",
    "monolith-across-low": "Across on a lower block, 3.5 mm off the finger instead of 4.5.",
    "monolith-orbit-fine": "Orbit with a finer line: 1.0 mm wide, 0.6 deep.",
    "monolith-orbit-pure": "Orbit with no polished chamfer round the face: one line, all the way round, and nothing else.",
    "monolith-orbit-band": "Orbit on a lower block and a wide 9 mm band, the closest to the Hull bracelet.",
    "monolith-across-rail": "The top fully open: a 2 mm slot through the face and both shoulders, two rails joined at the palm, 8 mm band.",
    "monolith-across-rail-fine": "The same with a 1.5 mm slot.",
    "monolith-across-rail-fine-slim": "The pick (1.5 mm slot) on the thinner 6 mm band.",
    "monolith-across-rail-fine-mid": "The pick on a 7 mm band, halfway between.",
    "monolith-across-rail-fine-slim-deep": "The 6 mm band made 0.4 mm thicker (2.6 mm), which adds strength without adding width.",
    "monolith-across-rail-fine-dark": "The pick with the walls of the slot blackened (oxidised), so the line reads dark from every angle.",
    "monolith-across-rail-fine-blasted": "The pick with the walls of the slot bead-blasted: a frosted, matt line.",
    "monolith-across-dark": "The closed line with its channel blackened and the lips polished back.",
    "monolith-across-inlay": "The closed line as a flush dark inlay: no channel, a dark 1.5 mm stripe level with the face.",
    "monolith-orbit-inlay": "The flush dark inlay carried round the whole band, as on the Hull.",
    "monolith-across-rail-wide": "A 5 mm opening: the face becomes two 3.5 mm bars with a clear band of skin between, on a 9 mm band.",
    "monolith-across-rail-slim": "The same on the standard 6 mm band: lighter to look at, and the weakest of the three.",
    "monolith-across-open": "Across with the middle 8 mm of the line cut right through, so skin shows.",
    "monolith-across-split": "Across with the whole line cut through: the face is two halves with skin between.",
    "monolith-orbit-open": "Orbit with the line cut through over the finger and carried on as a channel round the band.",
    "monolith-across-satin": "Across with the line and face edge satin instead of mirror.",
    "monolith-across-blasted": "Across with the line and face edge bead-blasted: a frosted, matt line.",
    "monolith-orbit-satin": "Orbit with the line satin instead of mirror.",
    "monolith-orbit-blasted": "Orbit with the line bead-blasted: a frosted, matt line.",
}


def _fillet_vertices(sketch, points, radius, tol=1e-4):
    """Round the sketch corners that sit at the given (x, y) points."""
    if radius <= 0:
        return sketch
    for px, py in points:
        sketch = sketch.reset().vertices(
            cq.selectors.BoxSelector((px - tol, py - tol, -1), (px + tol, py + tol, 1))
        ).fillet(radius)
    return sketch.reset()


def _front_solid(p, ro, zt, hx, zs, depth):
    """The silhouette seen looking through the ring, extruded along the finger."""
    if p["shoulder_sweep"] and hx < ro - 0.5:
        # Concave shoulders: an arc that leaves the block side upright and lands tangent on the band.
        r = (hx * hx + zs * zs - ro * ro) / (2 * (ro - hx))
        if r > 0.3:
            cx = hx + r
            k = ro / (ro + r)
            tx, tz = cx * k, zs * k                      # where the arc meets the band circle
            a0, a1 = math.pi, math.atan2(-zs, -cx) % (2 * math.pi)
            am = (a0 + a1) / 2
            mx, mz = cx + r * math.cos(am), zs + r * math.sin(am)
            outline = (cq.Workplane("XZ").moveTo(-hx, zt).lineTo(hx, zt).lineTo(hx, zs)
                       .threePointArc((mx, mz), (tx, tz)).threePointArc((0, -ro), (-tx, tz))
                       .threePointArc((-mx, mz), (-hx, zs)).close())
            return outline.extrude(depth, both=True)
    front = (cq.Sketch().arc((0, 0), ro, 0.0, 360.0)
             .segment((-hx, zs), (hx, zs)).segment((hx, zs), (hx, zt))
             .segment((hx, zt), (-hx, zt)).segment((-hx, zt), (-hx, zs)).hull())
    front = _fillet_vertices(front, [(-hx, zs), (hx, zs)], p["belt_radius"])
    return cq.Workplane("XZ").placeSketch(front).extrude(depth, both=True)


def _belt_height(p, ro, zt):
    hx = p["block_across"] / 2
    # The upright side must end above the band's own circle, or there is no shoulder to draw.
    return max(zt - p["block_wall"], math.sqrt(max(ro * ro - hx * hx, 0.0)) + 0.3)


def _taper_body(p, ri, ro, zt):
    zs = _belt_height(p, ro, zt)
    hx, hy, hw = p["block_across"] / 2, p["block_along"] / 2, p["band_width"] / 2
    depth = max(p["block_along"], p["block_across"]) + 10
    front_solid = _front_solid(p, ro, zt, hx, zs, depth)

    zl = min(p["taper_end"], zs - 0.5)
    if p["taper_style"] == "curve" and hy - hw > 1e-6:
        side_solid = (cq.Workplane("YZ").moveTo(-hy, zt).lineTo(hy, zt).lineTo(hy, zs)
                      .spline([(hw, zl)], tangents=[(0, -1), (0, -1)], includeCurrent=True)
                      .lineTo(hw, -ro - 2).lineTo(-hw, -ro - 2).lineTo(-hw, zl)
                      .spline([(-hy, zs)], tangents=[(0, 1), (0, 1)], includeCurrent=True)
                      .close().extrude(depth, both=True))
        return front_solid.intersect(side_solid)
    pts = [(-hy, zt), (hy, zt), (hy, zs), (hw, zl), (hw, -ro - 2), (-hw, -ro - 2), (-hw, zl), (-hy, zs), (-hy, zt)]
    side = cq.Sketch().polygon(pts)
    if hy - hw > 1e-6:
        side = _fillet_vertices(side, [(hy, zs), (-hy, zs)], p["belt_radius"])
        side = _fillet_vertices(side, [(hw, zl), (-hw, zl)], p["taper_flow"])
    side_solid = cq.Workplane("YZ").placeSketch(side).extrude(depth, both=True)
    return front_solid.intersect(side_solid)


def _slab_body(p, ri, ro, zt):
    """One flat slab with the finger hole through it: square shoulders above, round below."""
    hx = max(p["block_across"] / 2, ro)
    outline = (cq.Workplane("XZ").moveTo(-hx, 0).lineTo(-hx, zt).lineTo(hx, zt).lineTo(hx, 0)
               .threePointArc((0, -hx), (-hx, 0)).close())
    return outline.extrude(p["block_along"] / 2, both=True)


def _step_body(p, ri, ro, zt, soften):
    """A plain box on a plain band. Each part is softened before they are joined,
    so the line where the box meets the band stays crisp."""
    band = cq.Workplane("XZ").circle(ro).extrude(p["band_width"] / 2, both=True)
    band = soften(band, None, p["edge_radius"])
    hx = p["block_across"] / 2
    # The box runs down into the band wall, so no ledge shows from the front.
    mid = (ri + ro) / 2
    bottom = math.sqrt(max(mid * mid - hx * hx, 0.0))
    h = zt - bottom
    block = cq.Workplane("XY").box(p["block_across"], p["block_along"], h).translate((0, 0, zt - h / 2))
    block = soften(block, "|Z", p["corner_radius"])
    block = soften(block, _Pick(lambda e: _on_top(e, bottom)), p["edge_radius"])
    return band.union(block)


def _on_bore(edge, ri, tol=0.02):
    pts = [edge.positionAt(t) for t in (0.0, 0.31, 0.5, 0.77, 1.0)]
    return all(abs(math.hypot(q.x, q.z) - ri) < tol for q in pts)


def _on_top(edge, zt, tol=1e-4):
    return all(abs(edge.positionAt(t).z - zt) < tol for t in (0.0, 0.5, 1.0))


def _is_upright(edge, tol=1e-4):
    a, b = edge.positionAt(0.0), edge.positionAt(1.0)
    return abs(a.x - b.x) < tol and abs(a.y - b.y) < tol and abs(a.z - b.z) > 0.1


class _Pick(cq.Selector):
    def __init__(self, test):
        self.test = test

    def filter(self, objects):
        return [o for o in objects if self.test(o)]


def build(**p):
    ri = uk_inner_diameter(p["ring_size"]) / 2
    ro = ri + p["band_thickness"]
    zt = ri + p["block_top"]
    sharp = p["edge_style"] == "chamfer"

    def soften(wp, selector, r):
        if r <= 0:
            return wp
        picked = wp.edges(selector) if selector is not None else wp.edges()
        if not picked.vals():
            return wp
        return picked.chamfer(r) if sharp else picked.fillet(r)

    bore = cq.Workplane("XZ").circle(ri).extrude(50, both=True)
    if p["shoulder"] == "step":
        body = _step_body(p, ri, ro, zt, soften).cut(bore)
    else:
        body = (_slab_body if p["shoulder"] == "slab" else _taper_body)(p, ri, ro, zt).cut(bore)

        def reaches_top(e):
            return max(e.positionAt(0.0).z, e.positionAt(1.0).z) > zt - 1e-3

        # The four upright corners of the block first, then every other outside edge.
        # A slab or a swept shoulder has no separate block corners: the outline is one run of edges.
        if p["shoulder"] != "slab" and not p["shoulder_sweep"]:
            body = soften(body, _Pick(lambda e: _is_upright(e) and reaches_top(e)), p["corner_radius"])
        body = soften(body, _Pick(lambda e: not _on_top(e, zt) and not _on_bore(e, ri)), p["edge_radius"])
    # Comfort edge on the finger hole: always a radius, because it is against skin.
    body = body.edges(_Pick(lambda e: _on_bore(e, ri))).fillet(p["inner_radius"])
    # The edges framing the bar face: crisp chamfer (primary), or soft in the departure.
    top = body.edges(_Pick(lambda e: _on_top(e, zt)))
    body = top.fillet(p["edge_radius"]) if p["face_edge"] == "radius" else top.chamfer(p["chamfer"])

    # The bar: one straight channel across the block face.
    along_x = (p["block_across"] >= p["block_along"]) == (p["bar_axis"] == "long")
    turn = (0.0 if along_x else 90.0) + p["bar_angle"]
    run = math.hypot(p["block_across"], p["block_along"]) if p["bar_angle"] else (
        p["block_across"] if along_x else p["block_along"])
    length = run - 2 * p["bar_end_margin"] if p["bar_end_margin"] > 0 else run + 4
    w, d, lip = p["bar_width"], p["bar_depth"], p["bar_lip_chamfer"]
    # Section of the channel: a slot with chamfered lips, drawn across the bar.
    section = [(-w / 2, -d), (w / 2, -d), (w / 2, -lip), (w / 2 + lip, 0), (w / 2 + lip, 1),
               (-w / 2 - lip, 1), (-w / 2 - lip, 0), (-w / 2, -lip)]
    cutter = cq.Workplane("YZ").polyline(section).close().extrude(length / 2, both=True)
    cutter = cutter.translate((0, p["bar_offset"], 0)).rotate((0, 0, 0), (0, 0, 1), turn).translate((0, 0, zt))
    body = body.cut(cutter)
    if p["bar_wrap"] and p["shoulder"] == "taper":
        # Carry the channel on round the ring: a slice the width of the bar, minus the same
        # silhouette drawn bar_depth smaller.
        hx = p["block_across"] / 2
        zs = _belt_height(p, ro, zt)
        inner = _front_solid(p, ro - d, zt - d, hx - d, zs, 30)
        slice_ = cq.Workplane("XY").box(80, w, 80).translate((0, p["bar_offset"], 0))
        body = body.cut(slice_.cut(inner))

    if p["bar_open"] > 0:
        # Cut the middle of the line right through, so skin shows. Only for a bar across the finger.
        window = (cq.Workplane("XY").box(p["bar_open"], w, zt + 2, centered=(True, True, False))
                  .translate((0, p["bar_offset"], 0)))
        body = body.cut(window)
        # Break the two long edges where the slot meets the finger: they are against skin.
        def slot_edge(e):
            pts = [e.positionAt(t) for t in (0.0, 0.5, 1.0)]
            return (all(abs(abs(q.y - p["bar_offset"]) - w / 2) < 1e-4 for q in pts)
                    and all(abs(math.hypot(q.x, q.z) - ri) < 0.02 for q in pts))
        try:
            body = body.edges(_Pick(slot_edge)).chamfer(0.2)
        except Exception:
            pass

    if p["rail"]:
        # Open the whole top: a slot the width of the line, through the face and down both
        # shoulders to rail_join_z, with rounded ends. Below that the two rails are one band.
        zj = p["rail_join_z"]
        slot = (cq.Workplane("XY").box(80, w, zt + 2 - zj, centered=(True, True, False))
                .translate((0, p["bar_offset"], zj)))
        ends = (cq.Workplane("YZ").circle(w / 2).extrude(40, both=True)
                .translate((0, p["bar_offset"], zj)))
        body = body.cut(slot).cut(ends)

        def slot_skin_edge(e):
            pts = [e.positionAt(t) for t in (0.0, 0.5, 1.0)]
            return all(abs(abs(q.y - p["bar_offset"]) - w / 2) < 1e-4 and q.z > zj + 1e-3
                       and abs(math.hypot(q.x, q.z) - ri) < 0.02 for q in pts)
        try:   # round the slot's edges on the finger side. The outside edges are left for the maker.
            body = body.edges(_Pick(slot_skin_edge)).fillet(0.3)
        except Exception:
            pass

    # Hallmark flat: hidden inside the ring, under the block, long side along the finger.
    hl, hw = p["hallmark_length"], p["hallmark_width"]
    if hl > 0 and hw > 0:
        flat = cq.Workplane("XY").box(hw, hl, ri).translate((0, 0, ri / 2 + 0.02))
        body = body.cut(flat)
    return body


def finish_of(face, **p):
    """Which finish a face carries: "bar" (mirror: channel and primary chamfers) or "body" (brushed)."""
    ri = uk_inner_diameter(p["ring_size"]) / 2
    zt = ri + p["block_top"]
    c = face.Center()
    bb = face.BoundingBox()
    line = "bar" if p["line_finish"] == "mirror" else "bar-" + p["line_finish"]
    half_w = p["bar_width"] / 2 + 0.02   # a meshed face reports a slightly larger box
    in_line = bb.ymin >= p["bar_offset"] - half_w and bb.ymax <= p["bar_offset"] + half_w
    if p["rail"] and p["slot_finish"] != "body" and in_line:
        return "bar-" + p["slot_finish"]
    if p["line_finish"] in ("blackened", "inlay"):
        # only the channel itself goes dark; lips and face chamfers are polished back to mirror
        in_top = bb.zmax <= zt + 1e-4 and bb.zmin >= zt - max(p["bar_depth"], p["chamfer"]) - 1e-4
        if in_line and bb.zmax < zt - 1e-4 + 1e-3 and (p["bar_wrap"] or in_top):
            n = face.normalAt(c)
            if not (abs(n.z) > 0.999 and abs(c.z - zt) < 1e-4):
                return "bar-" + p["line_finish"]
        line = "bar"
    if p["bar_wrap"]:
        half = p["bar_width"] / 2 + 1e-3
        if bb.ymin >= p["bar_offset"] - half and bb.ymax <= p["bar_offset"] + half:
            return line
    if bb.zmax <= zt + 1e-4 and bb.zmin >= zt - max(p["bar_depth"], p["chamfer"]) - 1e-4 and bb.zmax - bb.zmin < 1.0:
        n = face.normalAt(c)
        flat_top = abs(n.z) > 0.999 and abs(c.z - zt) < 1e-4
        if not flat_top and p["face_edge"] == "chamfer":
            return line
        if not flat_top:
            # soft departure: only the channel is mirror
            along_x = (p["block_across"] >= p["block_along"]) == (p["bar_axis"] == "long")
            off = (c.y if along_x else c.x) - p["bar_offset"]
            return line if abs(off) <= p["bar_width"] / 2 + p["bar_lip_chamfer"] + 1e-3 else "body"
    return "body"
