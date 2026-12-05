"""Studio renders and sheets for the third-piece candidates: each one solo, worn and close up.

    python models/_third/render.py                 # render everything, then build the sheets
    python models/_third/render.py t01 t04         # only variants whose name starts with these
    python models/_third/render.py --view=worn     # only one view
    python models/_third/render.py --sheets        # rebuild the sheets from existing renders
    python models/_third/render.py --fast          # small, noisy drafts for checking poses

Uses the studio (lights, silver, camera) from models/_studies/render.py, and adds
what a mixed set of pieces needs: a pose per piece, pairs, and plain forms to
wear them on (an ear, a hand, a wrist, a shirt cuff, a shirt and tie). The forms
are there for scale and placement, not as likenesses.

Needs the pipeline requirements plus Blender as a Python module (pip install bpy).
"""
from __future__ import annotations

import importlib.util
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from pipeline.build import load_model, to_solid  # noqa: E402

_spec = importlib.util.spec_from_file_location("studio", ROOT / "models" / "_studies" / "render.py")
R = importlib.util.module_from_spec(_spec)
_argv, sys.argv = sys.argv, sys.argv[:1]      # the studio module reads --view= from argv at import
_spec.loader.exec_module(R)
sys.argv = _argv

FIELD = 3.2          # scene units across the picture width
WORN_HEIGHT = 1.9    # scene units: where the point of interest sits in a worn view
SKIN = (0.30, 0.235, 0.20)
SHIRT = (0.42, 0.44, 0.47)
TIE = (0.03, 0.032, 0.04)
SLEEVE = (0.03, 0.032, 0.038)


# ---------- small matrix helpers (4x4, millimetres) ----------

def T(x=0.0, y=0.0, z=0.0):
    m = np.eye(4); m[:3, 3] = (x, y, z); return m


def S(s):
    m = np.eye(4); m[0, 0] = m[1, 1] = m[2, 2] = s; return m


def Rot(axis, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    m = np.eye(4)
    i, j = {"x": (1, 2), "y": (2, 0), "z": (0, 1)}[axis]
    m[i, i] = c; m[i, j] = -s; m[j, i] = s; m[j, j] = c
    return m


def Axes(x, y, z):
    """Rotation sending the model's X, Y, Z to the given directions."""
    m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2] = x, y, z; return m


FACE_FRONT = Rot("x", 90)        # a flat piece's face (+Z) turned to look at the camera (-Y)

# ---------- what to show for each piece ----------
# brush: the direction the body is brushed in (model axis), or "around" for rings and cuffs.
# solo: poses (one per piece of a pair), mm across the picture, turn, camera slope.
# worn: the form, the pose on it, the point to look at, mm across, turn, slope.
# close: the solo set-up again, tighter, looking at this point (posed mm).
SHOTS = {
    "tile": dict(
        brush=(1, 0, 0),
        solo=dict(poses=[T(-4, 3, 2.9) @ Rot("x", 40), T(8.5, -4.5, 0) @ Rot("z", 24)], frame=34, turn=18, slope=0.72),
        worn=dict(form="ear", pose=T(0, -1.0, 0) @ FACE_FRONT, aim=(3, 0, 20), frame=72, turn=-28, slope=0.08, level=0.33, height=2.5),
        close=dict(aim=(-4, 2, 4.5), frame=17)),
    "rail": dict(
        brush=(1, 0, 0),
        solo=dict(poses=[T(-5, 3, 11) @ Rot("z", 14) @ Axes((0, 0, 1), (-1, 0, 0), (0, -1, 0)),
                         T(6, -6, 0) @ Rot("z", -24)], frame=40, turn=10, slope=0.62),
        worn=dict(form="ear", pose=T(0, -1.0, -8.6) @ Axes((0, 0, 1), (-1, 0, 0), (0, -1, 0)), aim=(3, 0, 16), frame=72, turn=-28, slope=0.08, level=0.33, height=2.5),
        close=dict(aim=(-5, 2, 13), frame=20)),
    "earcuff": dict(
        brush="around",
        solo=dict(poses=[T(0, 0, 6.6) @ Rot("y", -100)], frame=26, turn=52, slope=0.55),
        worn=dict(form="ear", pose=T(14.9, -0.2, 33) @ Axes((0, 1, 0), (0, 0, 1), (1, 0, 0)), aim=(3, 0, 20), frame=72, turn=-28, slope=0.08, level=0.33, height=2.5),
        close=dict(aim=(0, 0, 7.5), frame=15)),
    "band": dict(
        brush="around",
        solo=dict(poses=[T(0, 0, 11.2)], frame=40, turn=58, slope=0.62),
        worn=dict(form="hand", pose=np.eye(4), aim=(-4, -6, 6), frame=74, turn=24, slope=0.95),
        close=dict(aim=(0, 0, 20), frame=22)),
    "slim": dict(
        brush="around",
        solo=dict(poses=[T(0, 0, 22.2)], frame=92, turn=58, slope=0.62),
        worn=dict(form="wrist", pose=np.eye(4), aim=(0, 0, 12), frame=125, turn=-52, slope=0.85),
        close=dict(aim=(0, 0, 44), frame=40)),
    "plate": dict(
        brush=(1, 0, 0), chain=True,
        solo=dict(poses=[T(0, 26, 4.0) @ Rot("x", 90)], frame=92, turn=22, slope=0.80),
        worn=dict(form="wrist", pose=np.eye(4), aim=(0, 0, 12), frame=125, turn=-52, slope=0.85),
        close=dict(aim=(0, 0, 4), frame=46)),
    "link": dict(
        brush=(1, 0, 0),
        solo=dict(poses=[T(-9, 4, 6) @ Rot("z", 12) @ FACE_FRONT, T(11, -3, 11) @ Rot("z", 28)], frame=52, turn=14, slope=0.66),
        worn=dict(form="cuff", pose=T(0, -30, 31.6), aim=(0, -24, 26), frame=84, turn=-52, slope=0.85),
        close=dict(aim=(10, -4, 13), frame=26)),
    "slide": dict(
        brush=(1, 0, 0),
        solo=dict(poses=[Rot("z", 0)], frame=62, turn=32, slope=0.80),
        worn=dict(form="tie", pose=T(-4, 0, 0) @ FACE_FRONT, aim=(-2, 0, 4), frame=100, turn=-18, slope=0.14, level=0.45),
        close=dict(aim=(18, 0, 3.8), frame=30)),
}


def face_meshes(shape, box):
    """Tessellate face by face. A face that lies inside the line's box is polished."""
    lo, hi = np.array(box[:3]) - 1e-3, np.array(box[3:]) + 1e-3
    verts, tris, mats = [], [], []
    for face in shape.Faces():
        v, t = face.tessellate(0.004, 0.06)
        if not t:
            continue
        b = face.BoundingBox()
        mirror = bool(np.all(np.array([b.xmin, b.ymin, b.zmin]) >= lo) and np.all(np.array([b.xmax, b.ymax, b.zmax]) <= hi))
        base = len(verts)
        verts += [p.toTuple() for p in v]
        tris += [(a + base, bb + base, c + base) for a, bb, c in t]
        mats += [1 if mirror else 0] * len(t)
    return np.array(verts, float), tris, mats


def brushed(name, brush):
    """The studio's brushed silver, re-aimed for a model kept in millimetres with its own brush direction."""
    import bpy
    around = brush == "around"
    m = R.silver(name, 0.30, True, around=around)
    nt = m.node_tree
    mapping = next(n for n in nt.nodes if n.bl_idname == "ShaderNodeMapping")
    if around:
        mapping.inputs["Scale"].default_value = (90, 90, 14)
    else:
        tan = next(n for n in nt.nodes if n.bl_idname == "ShaderNodeVectorTransform")
        tan.inputs["Vector"].default_value = brush
        mapping.inputs["Scale"].default_value = tuple(0.6 if b else 90 for b in brush)
    return m


def to_blender(m):
    from mathutils import Matrix
    return Matrix([list(map(float, row)) for row in m])


def add_mesh(verts, faces, material, world, collections=()):
    import bpy, bmesh
    mesh = bpy.data.meshes.new("piece")
    mesh.from_pydata(np.asarray(verts, float).tolist(), [], faces)
    mesh.materials.append(material)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.delete(bm, geom=[x for x in bm.verts if not x.link_faces], context="VERTS")
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        if len(e.link_faces) == 2:
            e.smooth = e.calc_face_angle(0.0) < math.radians(20)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("piece", mesh)
    for c in collections:
        bpy.data.collections[c].objects.link(obj)
    if not collections:
        bpy.context.scene.collection.objects.link(obj)
    obj.matrix_world = to_blender(world)
    return obj


def primitive(kind, material, world, local=None, **kw):
    """A smooth Blender primitive in millimetres, placed by `local`, then by the scene matrix."""
    import bpy
    getattr(bpy.ops.mesh, f"primitive_{kind}_add")(**kw)
    o = bpy.context.object
    o.data.materials.append(material)
    for p in o.data.polygons:
        p.use_smooth = True
    o.matrix_world = to_blender(world @ (np.eye(4) if local is None else local))
    return o


def scaled(sx, sy, sz):
    m = np.eye(4); m[0, 0], m[1, 1], m[2, 2] = sx, sy, sz; return m


def tube(points, radii, material, world):
    """A round tube through points (mm), for the rim of the ear."""
    import bpy
    cu = bpy.data.curves.new("tube", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 1.0
    cu.bevel_resolution = 8
    cu.use_fill_caps = True
    sp = cu.splines.new("NURBS")
    sp.points.add(len(points) - 1)
    for p, xyz, r in zip(sp.points, points, radii):
        p.co = (*xyz, 1.0)
        p.radius = r
    sp.use_endpoint_u = True
    sp.order_u = 4
    sp.resolution_u = 16
    cu.materials.append(material)
    o = bpy.data.objects.new("tube", cu)
    bpy.context.scene.collection.objects.link(o)
    o.matrix_world = to_blender(world)
    return o


# ---------- forms to wear the pieces on (all in millimetres, in the worn pose's own frame) ----------

def form_ear(world, mats):
    """Side of a head and an ear. The lobe is centred on the origin, facing -Y; the back of the ear is +X."""
    skin = mats["skin"]
    out = [primitive("uv_sphere", skin, world, T(-30, 92, 30) @ scaled(88, 86, 115), segments=96, ring_count=48, radius=1)]
    lean = T(1, 0, 30) @ Rot("y", 10)
    out.append(primitive("uv_sphere", skin, world, T(0.5, 2.4, 1.0) @ scaled(8.6, 3.4, 10.5), segments=48, ring_count=24, radius=1))   # lobe
    out.append(primitive("uv_sphere", skin, world, lean @ T(0, 3.2, 1.5) @ scaled(14.5, 3.2, 27.5), segments=64, ring_count=32, radius=1))  # the ear itself
    rim, radii = [], []
    for k in range(25):
        a = math.radians(-70 + k * (262 / 24))
        rim.append(tuple((lean @ np.array([13.6 * math.cos(a), 0.4, 26.8 * math.sin(a) + 1.5, 1]))[:3]))
        radii.append(2.9 if 2 < k < 22 else 2.2)
    out.append(tube(rim, radii, skin, world))
    inner = [tuple((lean @ np.array([6.5 * math.cos(math.radians(a)) + 2.0, 1.0, 14.0 * math.sin(math.radians(a)) + 3, 1]))[:3])
             for a in range(-75, 116, 19)]
    out.append(tube(inner, [2.3] * len(inner), skin, world))
    out.append(primitive("uv_sphere", skin, world, T(-10.5, 2.4, 20) @ scaled(3.8, 3.0, 5.5), segments=32, ring_count=16, radius=1))   # tragus
    return out


def form_hand(world, mats, ring_id=18.0):
    """Four straight fingers and the back of a hand; the ring finger runs along Y through the origin."""
    import bpy
    skin = mats["skin"]
    rf = ring_id / 2 - 0.1
    gap = 2 * rf + 4.2
    out = []

    def finger(x, tip_y, knuckle_y, radius, drop=0.0):
        length = knuckle_y - tip_y
        out.append(primitive("cylinder", skin, world, T(x, (tip_y + knuckle_y) / 2, -drop) @ Rot("x", 90) @ scaled(radius, radius, length),
                             vertices=64, radius=1, depth=1))
        out.append(primitive("uv_sphere", skin, world, T(x, tip_y, -drop) @ scaled(radius, radius * 1.25, radius), segments=64, ring_count=32, radius=1))

    finger(0.0, -66, 22, rf)
    finger(-gap, -74, 22, rf * 1.04, 0.5)
    finger(gap, -50, 20, rf * 0.9, 1.2)
    finger(-2 * gap, -62, 20, rf, 2.0)
    slab = primitive("cube", skin, world, T(-gap / 2, 62, 0.2), size=1)
    slab.data.transform(to_blender(scaled(4 * gap + 3, 90, 2 * rf * 1.12)))
    bevel = slab.modifiers.new("round", "BEVEL")
    bevel.width = rf * 1.05
    bevel.segments = 16
    out.append(slab)
    return out


def form_wrist(world, mats):
    arm = R.arm_form(0, 1.0)
    arm.matrix_world = to_blender(world @ T(0, 0, -R.WRIST_HEIGHT))
    return [arm]


def form_cuff(world, mats):
    """A hand coming out of a shirt cuff and a jacket sleeve. The arm runs along Y, hand at +Y."""
    out = form_wrist(world, mats)
    out.append(primitive("cylinder", mats["shirt"], world, T(0, -40, 0) @ Rot("x", 90) @ scaled(38, 31, 66), vertices=96, radius=1, depth=1))
    out.append(primitive("cylinder", mats["sleeve"], world, T(0, -125, 0) @ Rot("x", 90) @ scaled(48, 42, 130), vertices=96, radius=1, depth=1))
    return out


def form_tie(world, mats):
    """A shirt front and a tie, facing -Y. The tie bar's folded end sits at the tie's edge."""
    out = [primitive("cube", mats["shirt"], world, T(0, 40.0 - 1.8, 0) @ scaled(600, 80, 600), size=1)]
    out.append(primitive("cube", mats["shirt"], world, T(0, -1.9, 0) @ scaled(30, 1.0, 600), size=1))     # the placket
    import bpy
    w0, w1 = 33.0, 27.0       # half width of the tie low and high in the picture
    verts = [(-w0, 0, -200), (w0, 0, -200), (w1, 0, 200), (-w1, 0, 200),
             (-w0, -0.5, -200), (w0, -0.5, -200), (w1, -0.5, 200), (-w1, -0.5, 200)]
    faces = [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    mesh = bpy.data.meshes.new("tie")
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(mats["tie"])
    tie = bpy.data.objects.new("tie", mesh)
    bpy.context.scene.collection.objects.link(tie)
    tie.matrix_world = to_blender(world @ T(0, -1.95, 0))
    out.append(tie)
    return out


FORMS = {"ear": form_ear, "hand": form_hand, "wrist": form_wrist, "cuff": form_cuff, "tie": form_tie}


def chain(world, material, rx=31.2, rz=25.2, x_hole=14.6, pitch=3.3):
    """A fine cable chain round the wrist from one end of the plate to the other (in the model's frame)."""
    out = []
    a0 = math.acos(x_hole / rx)
    # walk the ellipse by arc length, from the right-hand hole down under the wrist to the left-hand hole
    pts, a, step = [], a0, 0.002
    travelled, target = 0.0, 0.0
    end = a0 - (2 * math.pi - (math.pi - 2 * a0))
    while a > end:
        if travelled >= target:
            pts.append(a)
            target += pitch
        a -= step
        travelled += step * math.hypot(rx * math.sin(a), rz * math.cos(a))
    for i, a in enumerate(pts):
        p = np.array([rx * math.cos(a), 0, rz * math.sin(a)])
        t = np.array([rx * math.sin(a), 0, -rz * math.cos(a)]); t /= np.linalg.norm(t)
        b = np.array([0.0, 1.0, 0.0])
        n = np.cross(t, b)
        frame = np.eye(4)
        if i % 2:
            frame[:3, 0], frame[:3, 1], frame[:3, 2] = t * 1.35, n, b
        else:
            frame[:3, 0], frame[:3, 1], frame[:3, 2] = t * 1.35, b, -n
        frame[:3, 3] = p
        out.append(primitive("torus", material, world, frame, major_radius=1.45, minor_radius=0.42, major_segments=32, minor_segments=12))
    return out


def aim(cam, z, slope):
    from mathutils import Vector
    cam.location = Vector((0, -R.DISTANCE, R.DISTANCE * slope + z))
    direction = Vector((0, 0, z)) - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def render_all(prefixes, only_views):
    import bpy
    model = load_model(HERE)
    sc, cam = R.setup_scene()
    sc.cycles.samples = 128
    if "--fast" in sys.argv:      # a draft pass for checking poses
        sc.cycles.samples = 20
        sc.render.resolution_x, sc.render.resolution_y = 360, 480
    mirror = R.silver("mirror", 0.035, False)
    mats = {"skin": R.plain("skin", SKIN, 0.0, 0.62), "shirt": R.plain("shirt", SHIRT, 0.0, 0.85),
            "tie": R.plain("tie", TIE, 0.0, 0.7), "sleeve": R.plain("sleeve", SLEEVE, 0.0, 0.9),
            "chain": R.silver("chain", 0.16, False),
            "inlay": R.plain("inlay", (0.012, 0.012, 0.014), 0.0, 0.12)}
    out = HERE / "renders"
    out.mkdir(exist_ok=True)
    for name, params in model.VARIANTS.items():
        if prefixes and not any(name.startswith(p) for p in prefixes):
            continue
        style = params["style"]
        shot = SHOTS[style]
        shape = to_solid(model.build(**params))
        verts, tris, kinds = face_meshes(shape, model.line_box(**params))
        body = brushed(f"brushed-{style}", shot["brush"])
        for view in ("solo", "worn", "close"):
            if only_views and view not in only_views:
                continue
            spec = {**shot["solo"], **shot["close"]} if view == "close" else shot[view]
            scale = FIELD / spec["frame"]
            if view == "worn":
                poses = [spec["pose"]]
                height = spec.get("height", WORN_HEIGHT)
                world = Rot("z", spec["turn"]) @ T(0, 0, height) @ S(scale) @ T(*(-np.array(spec["aim"], float)))
                z, level = height, spec.get("level", 0.6)
            else:
                poses = spec["poses"]
                focus = spec.get("aim", (0, 0, None))
                world = Rot("z", spec["turn"]) @ S(scale) @ T(-focus[0], -focus[1], 0)
                tall = max(float((p @ np.c_[verts, np.ones(len(verts))].T)[2].max()) for p in poses)
                z = (focus[2] if focus[2] is not None else tall * 0.45) * scale
                level = 0.5
            for light, base in R.GENERAL:
                node = bpy.data.objects[light].active_material.node_tree.nodes["Emission"]
                node.inputs["Strength"].default_value = base * level
            made = []
            for pose in poses:
                for index, (material, groups) in enumerate(((body, ("pieces",)), (mirror, ("pieces", "mirrors")))):
                    faces = [t for t, k in zip(tris, kinds) if k == index]
                    if faces:
                        made.append(add_mesh(verts, faces, material, world @ pose, groups))
                fill = model.inlay(**params)
                if fill is not None:
                    fv, ft, _ = face_meshes(fill.val(), (0, 0, 0, 0, 0, 0))
                    made.append(add_mesh(fv, ft, mats["inlay"], world @ pose))
                if shot.get("chain"):
                    made += chain(world @ pose, mats["chain"])
            if view == "worn":
                made += FORMS[spec["form"]](world, mats)
            aim(cam, z, spec["slope"])
            sc.render.filepath = str(out / f"{name}-{view}.png")
            bpy.ops.render.render(write_still=True)
            for o in made:
                bpy.data.objects.remove(o, do_unlink=True)
            print("rendered", name, view, flush=True)


def sheets():
    """One row per candidate: solo, worn, close. Grouped by where the piece is worn."""
    from PIL import Image, ImageDraw, ImageFont
    model = load_model(HERE)
    out = HERE / "renders"

    def font(size, bold=False):
        p = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if bold else ""))
        return ImageFont.truetype(str(p), size) if p.exists() else ImageFont.load_default(size)

    names = list(model.VARIANTS)
    groups = [("ear", "On the ear", names[0:3]), ("hand-and-wrist", "On the hand and wrist", names[3:6]), ("dress", "On a shirt", names[6:8])]
    tw, th, label_h, pad, head = 480, 640, 96, 14, 96
    for slug, title, group in groups:
        W = 3 * tw + 2 * pad
        H = head + len(group) * (th + label_h + pad) + pad
        img = Image.new("RGB", (W, H), (16, 16, 18))
        d = ImageDraw.Draw(img)
        d.text((pad, 18), f"Third piece, round 1  ·  {title}", font=font(36, True), fill=(240, 240, 240))
        d.text((pad, 62), "On its own, worn, close up. Brushed body; the line is a flush dark inlay, or a slot cut through. Orange = deliberate departure.",
               font=font(19), fill=(170, 170, 175))
        for i, name in enumerate(group):
            kind, title_, words, breaks, count = model.STYLES[model.VARIANTS[name]["style"]][1:]
            weight = json.loads((HERE / f"{name}.weight.json").read_text())["weight_g"]
            x, y = pad, head + i * (th + label_h + pad)
            for k, view in enumerate(("solo", "worn", "close")):
                f = out / f"{name}-{view}.png"
                if f.exists():
                    img.paste(Image.open(f).convert("RGB").resize((tw, th), Image.LANCZOS), (x + k * tw, y))
            accent = (255, 150, 60) if breaks else (240, 240, 240)
            d.rectangle([x, y + th, x + 3 * tw, y + th + label_h], fill=(30, 30, 33))
            d.text((x + 12, y + th + 10), f"{name.split('-')[0].upper()}  {kind}: {title_}", font=font(28, True), fill=accent)
            grams = f"{weight:.1f} g" + (" each" if count == 2 else "")
            d.text((x + 3 * tw - 12, y + th + 14), grams, font=font(22), fill=(200, 200, 205), anchor="ra")
            d.text((x + 12, y + th + 54), words + (f"   DEPARTURE from: {breaks}" if breaks else ""), font=font(19), fill=accent if breaks else (200, 200, 205))
            if breaks:
                d.rectangle([x, y, x + 3 * tw - 1, y + th + label_h - 1], outline=accent, width=3)
        img.save(out / f"sheet-{slug}.jpg", quality=90)
        print("wrote", f"renders/sheet-{slug}.jpg")


if __name__ == "__main__":
    args = sys.argv[1:]
    views = [a.split("=")[1] for a in args if a.startswith("--view=")]
    prefixes = [a for a in args if not a.startswith("-")]
    if "--sheets" not in args:
        render_all(prefixes, views)
    if not prefixes and not views:
        sheets()
