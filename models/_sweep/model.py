"""B10 round 5: Soft ends with more width over the wrist. A taste test, not a finished product.

Matt, 5 Dec 2026, on round 4: "soft ends is probably my favourite - maybe
with a tad more width around the wrist. Dont want it to feel stingy, which
is why I prefer the on wrist look of sweep but the ends of soft ends".

Sweep and Soft ends are the same band over the wrist and differ only at the
ends, so this round keeps the Soft ends shape (a domed brushed band that
narrows and thins towards rounded ends, one mirror line all the way round)
and changes how generous it is on top of the wrist. Three more show the
line finishes left open from round 3 on the wider band.

The band itself is built by models/_dome/model.py.
"""
import functools
import importlib.util
from pathlib import Path

import cadquery as cq

_spec = importlib.util.spec_from_file_location("dome_model", Path(__file__).resolve().parents[1] / "_dome" / "model.py")
_d = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_d)

NAME = "sweep"
DESIGN_LANGUAGE_VERSION = "2.1"
RENDER_VIEWS = ["solo", "worn", "above", "profile", "close"]
SHEET_TITLE = "B10 round 5  ·  Soft ends, more generous"
SHEET_LEAD = "On its own, worn, from above, in profile, and close up. Brushed domed band, one line. "

PARAMS = {"style": "soft", "form": "bracelet", "line": "mirror"}

_BASE = dict(t_edge=1.7, t_mid=2.6, dz=0.6, ends=2.0)


def _open(body, w_slot=_d.BAR):
    """Cut the line right through over the top of the wrist, so skin shows in it."""
    span = cq.Workplane("XZ").polyline([(0, 0), (-70, 49), (70, 49)]).close()      # 55 degrees each side of the top
    slot = _d._ext(_d._ellipse(6.0)(0), -w_slot / 2, w_slot / 2).intersect(_d._ext(span, -5, 5))
    return body.cut(slot)


# name: (keyword arguments, line finish, title, one line, guideline broken or None)
STYLES = {
    "soft": (dict(w=12.0, w_end=7.0), "mirror",
             "Soft ends", "Round 4's Soft ends, unchanged, for comparison: 12 mm over the wrist", None),
    "plus1": (dict(w=13.0, w_end=7.0), "mirror",
              "A tad", "13 mm over the wrist, same ends", None),
    "plus2": (dict(w=14.0, w_end=7.0), "mirror",
              "Generous", "14 mm over the wrist, same ends", None),
    "plus3": (dict(w=15.5, w_end=7.5), "mirror",
              "Broad", "15.5 mm over the wrist: as wide as it can go before the taper looks forced", None),
    "deep": (dict(w=14.0, w_end=7.0, t_mid=3.0, dz=0.8), "mirror",
             "Deep", "Generous, and a little thicker on top: 3.8 mm at the line, same fine ends", None),
    "dark": (dict(w=14.0, w_end=7.0, depth=0.05), "dark",
             "Dark inlay", "Generous, with the line as a flush black ceramic or enamel inlay", "Silver only; and the avoid list (blackened recesses)"),
    "satin": (dict(w=14.0, w_end=7.0), "satin",
              "Blasted line", "Generous, with the line bead-blasted matte instead of polished: texture, no colour", None),
    "open": (dict(w=14.0, w_end=7.0), "satin",
             "Open line", "Generous, with the line cut right through over the wrist so skin shows", None),
    "black": (dict(w=14.0, w_end=7.0), "dark",
              "Blackened line", "Generous, with the recessed line blackened: silver darkened in the channel, no second material", "The avoid list (blackened recesses)"),
}

VARIANTS = {f"e{i:02d}-{name}": {"style": name, "line": STYLES[name][1]} for i, name in enumerate(STYLES)}


@functools.lru_cache(maxsize=4)
def _assemble(style, form, line):
    body, test = _d._dome(**{**_BASE, **STYLES[style][0]})
    if style == "open":
        body = _open(body)
    pts = [f.Center() for f in body.val().Faces() if test(f)]
    return body, [(c.x, c.y, c.z) for c in pts]


def build(**p):
    return _assemble(**p)[0]


def mirror_points(**p):
    return _assemble(**p)[1]


def line_finish(**p):
    return p["line"]


def sheet():
    return [(name, name.split("-")[0].upper(), STYLES[v["style"]][2], STYLES[v["style"]][3], STYLES[v["style"]][4], "bracelet")
            for name, v in VARIANTS.items()]
