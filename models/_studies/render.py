"""Studio renders and contact sheets for the form studies and style concepts.

    python models/_studies/render.py models/_studies            # render every variant, build the sheets
    python models/_studies/render.py models/_concepts c03 c09   # only variants whose name starts with these
    python models/_studies/render.py models/_studies --sheets   # rebuild the sheets from existing renders

Needs the pipeline requirements plus Blender as a Python module (pip install bpy).
Ray traced on the CPU with Cycles, so it runs anywhere, slowly: about a
minute per picture on four cores.

The body is brushed along its long side; the bar and the chamfers are mirror
polished (the model's mirror_points() says which faces). Every picture uses
one lens and one distance, so sizes compare across pictures.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from pipeline.build import load_model, to_solid  # noqa: E402

TILE = (720, 960)
SAMPLES = 160
SCALE = 0.1          # scene units per millimetre
FORM_SCALE = {"bracelet": 0.047}   # bigger pieces are shrunk to sit in the same lights
ZOOM = {"worn": 0.86, "close": 2.6, "above": 1.15}   # per view, on top of the form scale
WRIST_HEIGHT = 42.0  # mm, centre of the wrist above the floor in a worn view
TURN = 36            # degrees the piece is turned away from the camera
# form: {view: (turn about the vertical axis, camera height over distance, aim height in mm,
#               strength of the general lights: seen from above a ring catches far more of them)}
VIEWS = {
    "pendant": {"front": (TURN, 0.30, 17.2, 1.0), "back": (TURN + 180, 0.30, 17.2, 1.0)},
    "ring": {"front": (TURN + 22, 0.62, 13.0, 0.5)},
    "bracelet": {"worn": (-52, 0.85, 50.0, 0.6), "solo": (TURN + 22, 0.62, 26.0, 0.5),
                 "profile": (4, 0.16, 25.0, 0.8), "close": (TURN + 30, 0.55, 45.0, 0.5),
                 "above": (-78, 2.4, 58.0, 0.45)},   # worn, looking down on the top of the wrist
}
DISTANCE = 26.0
ONLY_VIEWS = [a.split("=")[1] for a in sys.argv if a.startswith("--view=")]
GENERAL = []        # (light name, base strength) of the lights that reach the brushed faces


def face_meshes(shape, points):
    """Tessellate face by face; a face whose centre is in points is mirror polished."""
    import numpy as np
    pts = np.array(points, float).reshape(-1, 3)
    verts, tris, mats = [], [], []
    for face in shape.Faces():
        v, t = face.tessellate(0.004, 0.06)
        if not t:
            continue
        c = np.array(face.Center().toTuple())
        mirror = len(pts) > 0 and float(np.abs(pts - c).max(axis=1).min()) < 1e-4
        base = len(verts)
        verts += [p.toTuple() for p in v]
        tris += [(a + base, b + base, cc + base) for a, b, cc in t]
        mats += [1 if mirror else 0] * len(t)
    return np.array(verts, float), tris, mats


def silver(name, roughness, brushed, around=False):
    import bpy
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.955, 0.945, 0.925, 1)
    b.inputs["Metallic"].default_value = 1.0
    b.inputs["Roughness"].default_value = roughness
    if brushed:
        b.inputs["Anisotropic"].default_value = 0.75
        # Brush direction: along the piece's long side (object Z).
        tan = nt.nodes.new("ShaderNodeVectorTransform")
        tan.vector_type = "VECTOR"; tan.convert_from = "OBJECT"; tan.convert_to = "WORLD"
        tan.inputs["Vector"].default_value = (0, 0, 1)
        nt.links.new(tan.outputs[0], b.inputs["Tangent"])
        # Fine grain so the brushing reads as lines, not just blur.
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (900, 900, 6)
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 1.0
        noise.inputs["Detail"].default_value = 3.0
        ramp = nt.nodes.new("ShaderNodeMapRange")
        ramp.inputs["To Min"].default_value = roughness - 0.07
        ramp.inputs["To Max"].default_value = roughness + 0.09
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        nt.links.new(mp.outputs[0], noise.inputs["Vector"])
        if around:
            # A cuff is brushed round its length: the grain follows the band, about the arm's axis (object Y).
            tan.inputs["Vector"].default_value = (0, 1, 0)
            geo = nt.nodes.new("ShaderNodeNewGeometry")
            cross = nt.nodes.new("ShaderNodeVectorMath")
            cross.operation = "CROSS_PRODUCT"
            nt.links.new(tan.outputs[0], cross.inputs[0])
            nt.links.new(geo.outputs["Normal"], cross.inputs[1])
            nt.links.new(cross.outputs["Vector"], b.inputs["Tangent"])
            sep = nt.nodes.new("ShaderNodeSeparateXYZ")
            ang = nt.nodes.new("ShaderNodeMath"); ang.operation = "ARCTAN2"
            rad = nt.nodes.new("ShaderNodeVectorMath"); rad.operation = "LENGTH"
            flat = nt.nodes.new("ShaderNodeVectorMath"); flat.operation = "MULTIPLY"
            flat.inputs[1].default_value = (1, 0, 1)
            comb = nt.nodes.new("ShaderNodeCombineXYZ")
            nt.links.new(tc.outputs["Object"], sep.inputs[0])
            nt.links.new(sep.outputs["X"], ang.inputs[0])
            nt.links.new(sep.outputs["Z"], ang.inputs[1])
            nt.links.new(tc.outputs["Object"], flat.inputs[0])
            nt.links.new(flat.outputs["Vector"], rad.inputs[0])
            nt.links.new(sep.outputs["Y"], comb.inputs["X"])
            nt.links.new(rad.outputs["Value"], comb.inputs["Y"])
            nt.links.new(ang.outputs[0], comb.inputs["Z"])
            mp.inputs["Scale"].default_value = (900, 900, 14)
            nt.links.new(comb.outputs[0], mp.inputs["Vector"])
        nt.links.new(noise.outputs["Fac"], ramp.inputs["Value"])
        nt.links.new(ramp.outputs[0], b.inputs["Roughness"])
    return m


def plain(name, color, metallic, roughness):
    import bpy
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = roughness
    return m


def emitter(name, size, location, rotation, strength, color=(1, 1, 1), one_sided=False):
    import bpy
    bpy.ops.mesh.primitive_plane_add(size=1, location=location, rotation=rotation)
    o = bpy.context.object
    o.name = name
    o.scale = (size[0], size[1], 1)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*color, 1)
    e.inputs["Strength"].default_value = strength
    # Lit side only; from behind the panel is not there at all.
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    clear = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    if one_sided:
        nt.links.new(geo.outputs["Backfacing"], mix.inputs[0])
    else:
        mix.inputs[0].default_value = 0.0
    nt.links.new(e.outputs[0], mix.inputs[1])
    nt.links.new(clear.outputs[0], mix.inputs[2])
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(mix.outputs[0], out.inputs[0])
    o.data.materials.append(m)
    o.visible_camera = False
    return o


def setup_scene():
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = SAMPLES
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 8
    sc.render.resolution_x, sc.render.resolution_y = TILE
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "Filmic" if "Filmic" in [
        v.name for v in type(sc.view_settings).bl_rna.properties["view_transform"].enum_items] else "AgX"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = -1.0

    world = bpy.data.worlds.new("studio")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.012, 0.012, 0.014, 1)
    sc.world = world

    # Floor and backdrop: one dark matte surface.
    bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, 0))
    floor = bpy.context.object
    fm = bpy.data.materials.new("floor")
    fm.use_nodes = True
    fb = fm.node_tree.nodes["Principled BSDF"]
    fb.inputs["Base Color"].default_value = (0.045, 0.046, 0.05, 1)
    fb.inputs["Roughness"].default_value = 0.42
    floor.data.materials.append(fm)

    r = math.radians
    # Big soft top light, a long strip each side for the bar to catch, a low fill in front.
    general = [emitter("top", (14, 10), (0, -1, 11), (0, 0, 0), 9),
               emitter("key", (3.2, 14), (-9, -6, 5.5), (r(90), 0, r(-58)), 15),
               emitter("rim", (2.0, 12), (9.5, 2, 5), (r(90), 0, r(78)), 14, (0.86, 0.92, 1.0)),
               emitter("fill", (9, 4), (2, -13, 3.2), (r(78), 0, 0), 3.5)]
    # A light card lying on the floor where the mirror bar looks, so the bar reads as a bar of light.
    # Only the piece sees it (light linking), so the floor stays dark.
    pieces = bpy.data.collections.new("pieces")
    sc.collection.children.link(pieces)
    a = r(2 * TURN)
    card = emitter("card", (1.6, 12), (math.sin(a) * 6.5, -math.cos(a) * 6.5, 0.02), (0, 0, a), 40, one_sided=True)
    back = emitter("back", (20, 7), (0, 15, 9.5), (r(118), 0, 0), 4.5, one_sided=True)
    sky = emitter("sky", (30, 16), (0, 16, 11), (r(118), 0, 0), 30, one_sided=True)
    glow = emitter("glow", (7, 13), (math.sin(a) * 6.5, -math.cos(a) * 6.5, 0.01), (0, 0, a), 2.6, one_sided=True)
    # Light linking: the bright card and sky are shown to the polished faces only, so the bar
    # reads as light without washing out the brushed body. The dim ones light everything.
    mirrors = bpy.data.collections.new("mirrors")
    sc.collection.children.link(mirrors)
    # Keep the collection from ever being empty: with nothing in it the linked lights light
    # everything, and a piece with a satin line comes out washed out.
    keep = bpy.data.meshes.new("keep")
    keep.from_pydata([(0, 0, 0), (1e-4, 0, 0), (0, 1e-4, 0)], [], [(0, 1, 2)])
    keep_obj = bpy.data.objects.new("keep", keep)
    keep_obj.location = (0, 60, -5)
    mirrors.objects.link(keep_obj)
    # A dim room for the polished faces, so a facet that looks sideways shows grey, not black.
    room = [emitter("roof", (44, 44), (0, 0, 15), (r(180), 0, 0), 9, one_sided=True),
            emitter("wall-l", (44, 16), (-18, 0, 7), (r(90), 0, r(-90)), 5, one_sided=True),
            emitter("wall-r", (44, 16), (18, 0, 7), (r(90), 0, r(90)), 5, one_sided=True),
            emitter("wall-f", (44, 16), (0, -18, 7), (r(90), 0, 0), 5, one_sided=True)]
    general.append(back)
    GENERAL[:] = [(o.name, o.active_material.node_tree.nodes["Emission"].inputs["Strength"].default_value)
                     for o in general]
    for o in (card, sky, *room):
        o.light_linking.receiver_collection = mirrors
    for o in (back, glow):
        o.light_linking.receiver_collection = pieces
    for o in (card, back, sky, glow, *room):
        o.visible_shadow = False

    cam_data = bpy.data.cameras.new("cam")
    cam_data.lens = 210
    cam_data.sensor_width = 36
    cam = bpy.data.objects.new("cam", cam_data)
    sc.collection.objects.link(cam)
    sc.camera = cam
    return sc, cam


def aim(cam, aim_mm, slope, scale=SCALE):
    from mathutils import Vector
    z = aim_mm * scale
    cam.location = Vector((0, -DISTANCE, DISTANCE * slope + z))
    direction = Vector((0, 0, z)) - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def arm_form(turn_deg, scale):
    """A plain forearm and hand shape, so a bracelet is seen worn and at scale."""
    import bpy
    import cadquery as cq
    import numpy as np
    sections = [(-150, 84, 72), (-70, 70, 58), (-22, 58.5, 46.5), (0, 56.5, 44.5), (22, 59, 43), (60, 82, 34), (110, 90, 28), (150, 84, 24)]
    wp = cq.Workplane("XZ").workplane(offset=-sections[0][0]).ellipse(sections[0][1] / 2, sections[0][2] / 2)
    for (y0, _, _), (y1, a, b) in zip(sections, sections[1:]):
        wp = wp.workplane(offset=-(y1 - y0)).ellipse(a / 2, b / 2)
    solid = wp.loft(combine=True).val()
    v, t = solid.tessellate(0.05, 0.1)
    verts = np.array([p.toTuple() for p in v], float)
    verts[:, 2] += WRIST_HEIGHT
    mesh = bpy.data.meshes.new("arm")
    mesh.from_pydata((verts * scale).tolist(), [], [tuple(x) for x in t])
    for f in mesh.polygons:
        f.use_smooth = True
    m = bpy.data.materials.new("arm")
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.30, 0.235, 0.20, 1)
    bsdf.inputs["Roughness"].default_value = 0.62
    mesh.materials.append(m)
    obj = bpy.data.objects.new("arm", mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.rotation_euler = (0, 0, math.radians(turn_deg))
    return obj


def add_piece(verts, tris, mats, materials, turn_deg, scale=SCALE, worn=False, polished=True):
    """Two objects, brushed and mirror, so the light card can be shown to the mirror faces only."""
    import bpy, bmesh
    v = verts.copy()
    if worn:
        v[:, 2] += WRIST_HEIGHT                   # on the arm form
    else:
        v[:, 2] -= v[:, 2].min()                  # stand it on the floor
        v[:, :2] -= (v[:, :2].min(axis=0) + v[:, :2].max(axis=0)) / 2
    objs = []
    for index, collection in ((0, "pieces"), (1, "mirrors")):
        faces = [t for t, m in zip(tris, mats) if m == index]
        if not faces:
            continue
        mesh = bpy.data.meshes.new("piece")
        mesh.from_pydata((v * scale).tolist(), [], faces)
        mesh.materials.append(materials[index])
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.delete(bm, geom=[x for x in bm.verts if not x.link_faces], context="VERTS")
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4 * scale)
        for f in bm.faces:
            f.smooth = True
        for e in bm.edges:
            if len(e.link_faces) == 2:
                e.smooth = e.calc_face_angle(0.0) < math.radians(20)
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new("piece", mesh)
        bpy.data.collections["pieces"].objects.link(obj)
        if collection == "mirrors" and polished:
            bpy.data.collections["mirrors"].objects.link(obj)
        obj.rotation_euler = (0, 0, math.radians(turn_deg))
        objs.append(obj)
    return objs


def render_all(piece_dir, prefixes):
    import bpy
    model = load_model(piece_dir)
    sc, cam = setup_scene()
    mirror = silver("mirror", 0.035, False)
    finishes = {False: (silver("brushed", 0.30, True), mirror),
                True: (silver("brushed-around", 0.30, True, around=True), mirror)}
    lines = {"mirror": mirror, "satin": silver("satin", 0.5, False), "dark": plain("dark", (0.012, 0.012, 0.014), 0.0, 0.12),
             "gold": plain("gold", (1.0, 0.72, 0.30), 1.0, 0.06)}
    out = piece_dir / "renders"
    out.mkdir(exist_ok=True)
    for name, overrides in model.VARIANTS.items():
        if prefixes and not any(name.startswith(p) for p in prefixes):
            continue
        params = {**model.PARAMS, **overrides}
        shape = to_solid(model.build(**params))
        verts, tris, mats = face_meshes(shape, model.mirror_points(**params))
        wanted = getattr(model, "RENDER_VIEWS", None)
        for view, (turn, slope, aim_mm, level) in VIEWS[params.get("form", "pendant")].items():
            if wanted and view not in wanted:
                continue
            if ONLY_VIEWS and view not in ONLY_VIEWS:
                continue
            for light, base in GENERAL:
                node = bpy.data.objects[light].active_material.node_tree.nodes["Emission"]
                node.inputs["Strength"].default_value = base * level
            form = params.get("form", "pendant")
            materials = finishes[form == "bracelet"]
            line = model.line_finish(**params) if hasattr(model, "line_finish") else "mirror"
            polished = line != "satin"
            materials = (materials[0], lines[line])
            scale = FORM_SCALE.get(form, SCALE) * ZOOM.get(view, 1.0)
            aim(cam, aim_mm, slope, scale)
            obj = add_piece(verts, tris, mats, materials, turn, scale, worn=(view in ("worn", "above")), polished=polished)
            if view in ("worn", "above"):
                obj.append(arm_form(turn, scale))
            sc.render.filepath = str(out / f"{name}-{view}.png")
            bpy.ops.render.render(write_still=True)
            for o in obj:
                bpy.data.objects.remove(o, do_unlink=True)
            print("rendered", name, view, flush=True)


def contact_sheets(piece_dir):
    """Side by side sheets. One cell per study, or per style (pendant and ring together)."""
    from PIL import Image, ImageDraw, ImageFont
    model = load_model(piece_dir)
    out = piece_dir / "renders"

    def font(size, bold=False):
        p = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if bold else ""))
        return ImageFont.truetype(str(p), size) if p.exists() else ImageFont.load_default(size)

    def weight(name):
        return json.loads((piece_dir / f"{name}.weight.json").read_text())["weight_g"]

    rows = model.sheet()
    if any(r[5] == "bracelet" for r in rows):
        cells = [dict(code=code, title=title_, words=words, breaks=breaks,
                      images=[f"{name}-{v}.png" for v in getattr(model, "RENDER_VIEWS", ["worn", "solo"])],
                      weights=[f"{weight(name):.0f} g"])
                 for name, code, title_, words, breaks, form in rows]
        sheets = {"contact-sheet.png": (getattr(model, "SHEET_TITLE", "B10 round 2  ·  bracelets, worn and on their own"), cells)}
    elif any(r[5] == "ring" for r in rows):
        # one cell per style: pendant and ring
        by_code = {}
        for name, code, title, words, breaks, form in rows:
            by_code.setdefault(code, dict(code=code, title=title, words=words, breaks=breaks, images=[], weights=[]))
            by_code[code]["images"].append(f"{name}-front.png")
            by_code[code]["weights"].append(f"{form} {weight(name):.1f} g")
        sheets = {"contact-sheet.png": ("B10 style concepts  ·  each as a pendant and a ring", list(by_code.values()))}
    else:
        sheets = {}
        for view, title in (("front", "front"), ("back", "back")):
            cells = [dict(code=code, title=title_, words=words, breaks=breaks,
                          images=[f"{name}-{view}.png"], weights=[f"{weight(name):.1f} g"])
                     for name, code, title_, words, breaks, form in rows]
            sheets[f"contact-sheet-{view}.png"] = (f"B10 form studies  ·  {title}", cells)

    tw, th, label_h, pad, head = 480, 640, 132, 14, 110
    for filename, (title, cells) in sheets.items():
        per_cell = len(cells[0]["images"])
        cols = max(1, 4 // per_cell)
        cw = per_cell * tw
        n_rows = math.ceil(len(cells) / cols)
        W = cols * cw + (cols + 1) * pad
        H = head + n_rows * (th + label_h + pad) + pad
        img = Image.new("RGB", (W, H), (16, 16, 18))
        d = ImageDraw.Draw(img)
        d.text((pad, 20), title, font=font(40, True), fill=(240, 240, 240))
        lead = getattr(model, "SHEET_LEAD", None) or ("Left: worn on a wrist form. Right: on its own. Brushed body, mirror indentation. "
                if per_cell == 2 and "bracelets" in title else
                "One camera and one scale throughout. Brushed body, mirror bar and chamfers. ")
        d.text((pad, 72), lead + "Orange = deliberate departure from the design language.",
               font=font(20), fill=(170, 170, 175))
        for i, c in enumerate(cells):
            x = pad + (i % cols) * (cw + pad)
            y = head + (i // cols) * (th + label_h + pad)
            for k, f in enumerate(c["images"]):
                tile = Image.open(out / f).convert("RGB").resize((tw, th), Image.LANCZOS)
                img.paste(tile, (x + k * tw, y))
            accent = (255, 150, 60) if c["breaks"] else (240, 240, 240)
            d.rectangle([x, y + th, x + cw, y + th + label_h], fill=(30, 30, 33))
            d.text((x + 12, y + th + 10), f"{c['code']}  {c['title']}", font=font(26, True), fill=accent)
            d.text((x + cw - 12, y + th + 14), "  ·  ".join(c["weights"]), font=font(20), fill=(200, 200, 205), anchor="ra")
            line, lines = "", []
            for w in c["words"].split():
                if d.textlength((line + " " + w).strip(), font=font(18)) > cw - 24:
                    lines.append(line); line = w
                else:
                    line = (line + " " + w).strip()
            lines.append(line)
            for k, ln in enumerate(lines[:2]):
                d.text((x + 12, y + th + 48 + k * 23), ln, font=font(18), fill=(200, 200, 205))
            if c["breaks"]:
                note = "DEPARTURE from: " + c["breaks"]
                size = 15
                while d.textlength(note, font=font(size, True)) > cw - 24 and size > 9:
                    size -= 1
                d.text((x + 12, y + th + label_h - 28), note, font=font(size, True), fill=accent)
                d.rectangle([x, y, x + cw - 1, y + th + label_h - 1], outline=accent, width=3)
        img.save(piece_dir / filename, optimize=True)
        print("wrote", piece_dir.name + "/" + filename)


if __name__ == "__main__":
    args = sys.argv[1:]
    piece_dir = (ROOT / args[0]).resolve() if args and not args[0].startswith("-") else HERE
    prefixes = [a for a in args[1:] if not a.startswith("-")]
    if "--sheets" not in args:
        render_all(piece_dir, prefixes)
    if not prefixes:
        contact_sheets(piece_dir)
