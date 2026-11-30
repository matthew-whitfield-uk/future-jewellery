"""Pipeline sample. A test piece for the tools, not a design proposal.

A slab with one channel across the top, one through slot with rounded ends
and a small chamfer on every outside edge. It has flat faces, a recess,
a hole and curved faces, so a round trip through Plasticity exercises the
kinds of geometry the real pieces will use.

Every model script in models/<piece>/ follows this shape:

    NAME                     the piece name, used for output file names
    DESIGN_LANGUAGE_VERSION  the spec/design-language.md version it was built against
    PARAMS                   default parameters, in millimetres
    VARIANTS                 optional: {variant name: {param: value}} overrides
    build(**params)          returns one CadQuery solid, Z up, front facing -Y
"""
import cadquery as cq

NAME = "sample"
DESIGN_LANGUAGE_VERSION = "0.1"

# Bar width, bar depth and chamfer are the design-language starting values.
PARAMS = {
    "length": 24.0,
    "width": 12.0,
    "height": 6.0,
    "bar_width": 1.5,
    "bar_depth": 0.8,
    "slot_length": 6.0,
    "slot_width": 2.0,
    "chamfer": 0.4,
}


def build(length, width, height, bar_width, bar_depth, slot_length, slot_width, chamfer):
    body = cq.Workplane("XY").box(length, width, height).translate((0, 0, height / 2))
    body = body.edges().chamfer(chamfer)

    channel = (
        cq.Workplane("XY")
        .box(length + 2, bar_width, bar_depth + 1)
        .translate((0, 0, height - bar_depth + (bar_depth + 1) / 2))
    )
    slot = (
        cq.Workplane("XY")
        .center(length / 2 - slot_length / 2 - 3, -width / 4)
        .slot2D(slot_length, slot_width)
        .extrude(height + 2)
        .translate((0, 0, -1))
    )
    return body.cut(channel).cut(slot)
