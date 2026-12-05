#!/usr/bin/env python3
"""Photoreal stills of a built piece, ray traced with Blender's Cycles.

    python tools/build.py models/monolith      # first: writes the GLB files
    python tools/hero.py models/monolith       # then: writes renders/hero/*.jpg

For every <variant>.glb in the piece folder this writes three views to
renders/hero/: <variant>-hero.jpg (three-quarter), -face.jpg (looking down on
the bar face) and -profile.jpg (through the ring). `--views close` adds a close-up of the face and `--views worn` adds
<variant>-worn.jpg, the ring on a plain mannequin hand. The mesh named "bar" is
mirror polished and "body" is brushed, matching the design language.

Needs Blender's Python module, which is not in tools/requirements.txt because
it is a 400 MB download and only this script uses it:

    python -m pip install bpy

Runs on the CPU. About a minute per image on four cores.
Each view also gets one small panel placed where the flat mirror floor of the bar reflects it,
so the bar shows as light whenever the camera can see into it.
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

SILVER = (0.962, 0.949, 0.922, 1.0)
SCALE = 100.0          # GLB metres -> scene units, so 1 unit = 10 mm
SIZE = 1200
SAMPLES = 64

# name: (camera position relative to the piece, in units of its size; lens mm)
VIEWS = {
    "hero": ((1.5, -2.0, 1.9), 85),
    "face": ((0.35, -0.9, 2.6), 85),
    "profile": ((0.0, -3.0, 0.35), 100),
    "worn": ((1.25, -2.3, 2.35), 70),      # on a plain mannequin hand, for scale
    "close": ((1.5, -2.0, 1.9), 150),      # the hero angle, zoomed in on the face and the line
}


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = SAMPLES
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.render.resolution_x = scene.render.resolution_y = SIZE
    scene.render.image_settings.file_format = "JPEG"
    scene.render.image_settings.quality = 92
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.world = bpy.data.worlds.new("studio")
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.012, 0.012, 0.014, 1)
    bg.inputs["Strength"].default_value = 1.0
    return scene


def metal(name: str, roughness: float, brushed: bool, color=None, metallic: float = 1.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = color or SILVER
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if brushed:
        # Fine one-direction brushing: noise stretched along the piece's long axis.
        coord = nt.nodes.new("ShaderNodeTexCoord")
        mapping = nt.nodes.new("ShaderNodeMapping")
        mapping.inputs["Scale"].default_value = (1.5, 420.0, 420.0)
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 6.0
        noise.inputs["Detail"].default_value = 6.0
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.06
        bump.inputs["Distance"].default_value = 0.002
        ramp = nt.nodes.new("ShaderNodeMapRange")
        ramp.inputs["To Min"].default_value = roughness - 0.06
        ramp.inputs["To Max"].default_value = roughness + 0.08
        nt.links.new(coord.outputs["Object"], mapping.inputs["Vector"])
        nt.links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        nt.links.new(noise.outputs["Fac"], ramp.inputs["Value"])
        nt.links.new(ramp.outputs["Result"], bsdf.inputs["Roughness"])
        bsdf.inputs["Anisotropic"].default_value = 0.55
    return mat


def emitter(name, location, rotation, size, strength, colour=(1, 1, 1)):
    light = bpy.data.lights.new(name, "AREA")
    light.shape = "RECTANGLE"
    light.size, light.size_y = size
    light.energy = strength
    light.color = colour
    obj = bpy.data.objects.new(name, light)
    obj.location = location
    obj.rotation_euler = rotation
    bpy.context.scene.collection.objects.link(obj)
    return obj


def look_at(obj, target):
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def studio(floor_z: float, reach: float):
    """Dark seamless floor, one long overhead strip light, two side panels."""
    bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, floor_z))
    floor = bpy.context.object
    mat = bpy.data.materials.new("floor")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.035, 0.036, 0.04, 1)
    bsdf.inputs["Roughness"].default_value = 0.42
    floor.data.materials.append(mat)

    r = reach
    for name, loc, size, power in [
        ("strip", (-0.3 * r, 0.2 * r, 4.2 * r), (7 * r, 1.1 * r), 300),      # the long bar of light overhead
        ("key", (-4.5 * r, -3.0 * r, 3.0 * r), (4 * r, 4 * r), 1500),
        ("fill", (5.0 * r, -1.0 * r, 1.6 * r), (3 * r, 5 * r), 600),
        ("rim", (2.5 * r, 5.5 * r, 2.0 * r), (6 * r, 2 * r), 900),
        ("front", (0.5 * r, -6.0 * r, 1.0 * r), (5 * r, 2.5 * r), 420),
    ]:
        e = emitter(name, loc, (0, 0, 0), size, power * r * r / 4)
        look_at(e, (0, 0, 0))


def mannequin(half: Vector, band_mm: float = 2.3):
    """A plain clay hand: the ring finger through the ring, its neighbours and the back of the hand.

    It is there for scale and for how the ring sits, not as a likeness. The finger is sized
    from the ring itself (outer width less a typical band), so it fills the hole.
    """
    mat = bpy.data.materials.new("clay")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.17, 0.145, 0.13, 1)
    bsdf.inputs["Roughness"].default_value = 0.72
    rf = half.x - band_mm * 0.001 * SCALE - 0.01        # finger radius, just inside the hole
    axis_z = -half.z + half.x                            # the hole's centre line
    parts = []

    def finger(x, tip_y, knuckle_y, radius, drop=0.0):
        length = knuckle_y - tip_y
        bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=radius, depth=length,
                                            location=(x, (tip_y + knuckle_y) / 2, axis_z - drop),
                                            rotation=(math.pi / 2, 0, 0))
        parts.append(bpy.context.object)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=radius,
                                             location=(x, tip_y, axis_z - drop), scale=(1, 1.25, 1))
        parts.append(bpy.context.object)

    gap = 2 * rf + 0.42
    finger(0.0, -6.6, 2.2, rf)
    finger(-gap, -7.4, 2.2, rf * 1.04, 0.05)
    finger(gap, -5.0, 2.0, rf * 0.9, 0.12)
    finger(-2 * gap, -6.2, 2.0, rf * 1.0, 0.2)
    # Back of the hand: a rounded slab behind the knuckles.
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-gap / 2, 6.2, axis_z + 0.02),
                                    scale=(4 * gap + 0.3, 9.0, 2 * rf * 1.12))
    slab = bpy.context.object
    bevel = slab.modifiers.new("round", "BEVEL")
    bevel.width = rf * 1.05
    bevel.segments = 16
    parts.append(slab)
    for o in parts:
        o.data.materials.append(mat)
        for poly in o.data.polygons:
            poly.use_smooth = True
        o.hide_render = True
    return parts


def load(glb: Path):
    bpy.ops.import_scene.gltf(filepath=str(glb))
    objs = [o for o in bpy.context.scene.objects if o.type == "MESH" and o.name != "Plane"]
    mats = {"bar": metal("silver-mirror", 0.035, False), "body": metal("silver-brushed", 0.40, True),
            "bar-satin": metal("silver-satin", 0.22, False), "bar-blasted": metal("silver-blasted", 0.62, False),
            # oxidised (liver of sulphur) silver: near black, matt
            # the flush dark inlay: black glass enamel stoned level and left matte, not a metal
            "bar-inlay": metal("dark-inlay", 0.6, False, (0.012, 0.012, 0.015, 1.0), 0.0),
            "bar-blackened": metal("silver-blackened", 0.55, False, (0.012, 0.012, 0.014, 1.0))}
    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for o in objs:
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        o.scale = (SCALE,) * 3
        bpy.ops.object.transform_apply(scale=True)
        o.data.materials.clear()
        o.data.materials.append(mats.get(o.name.split(".")[0], mats["bar" if o.name.startswith("bar") else "body"]))
        # Curved faces shade smooth; real edges stay crisp.
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.mesh.remove_doubles(threshold=1e-5)
        bpy.ops.object.mode_set(mode="OBJECT")
        bpy.ops.object.shade_auto_smooth(angle=math.radians(28))
        o.select_set(False)
        for corner in o.bound_box:
            w = o.matrix_world @ Vector(corner)
            lo = Vector(map(min, lo, w))
            hi = Vector(map(max, hi, w))
    return objs, lo, hi


def render_piece(glb: Path, out_dir: Path, views, samples=SAMPLES):
    reset().cycles.samples = samples
    objs, lo, hi = load(glb)
    centre = (lo + hi) / 2
    for o in objs:
        o.location -= Vector((centre.x, centre.y, centre.z))
    half = (hi - lo) / 2
    reach = max(half)                       # about 1.2 units for a ring
    studio(-half.z, reach)

    cam_data = bpy.data.cameras.new("cam")
    cam = bpy.data.objects.new("cam", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    hand = mannequin(half)
    glint = emitter("bar-light", (0, 0, 10), (0, 0, 0), (1.8 * reach, 1.8 * reach), 0)
    paths = []
    for view in views:
        position, lens = VIEWS[view]
        for part in hand:
            part.hide_render = view != "worn"
        floor = bpy.data.objects.get("Plane")
        if floor:      # the hand hangs in the air, so drop the floor away under it
            floor.location.z = -half.z - (6 * reach if view == "worn" else 0)
        cam_data.lens = lens
        cam_data.sensor_width = 36
        cam.location = Vector(position) * reach * 2.9
        look_at(cam, (0, 0, 0.62 * half.z if view == "close" else 0.05 * reach))
        cam_data.dof.use_dof = True
        cam_data.dof.focus_distance = cam.location.length - 0.3 * reach
        cam_data.dof.aperture_fstop = 16
        # The bar light: a panel on the mirror-reflection line of this camera off a level face.
        mirror = Vector((-position[0], -position[1], position[2])).normalized()
        if mirror.z > 0.3:
            glint.location = mirror * reach * 7.0 + Vector((0, 0, half.z))
            look_at(glint, (0, 0, half.z))
            glint.data.energy = 300 * reach * reach / 4
        else:
            glint.data.energy = 0
        path = out_dir / f"{glb.stem}-{view}.jpg"
        bpy.context.scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        paths.append(path)
    return paths


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("piece", type=Path, help="piece folder, e.g. models/monolith")
    parser.add_argument("--only", nargs="*", help="variant names to render (default: all)")
    parser.add_argument("--views", nargs="*", default=["hero", "face", "profile"], choices=list(VIEWS))
    parser.add_argument("--samples", type=int, default=SAMPLES)
    parser.add_argument("--out", type=Path, help="output folder (default: <piece>/renders/hero)")
    args = parser.parse_args(argv)
    out_dir = args.out or args.piece / "renders" / "hero"
    out_dir.mkdir(parents=True, exist_ok=True)
    for glb in sorted(args.piece.glob("*.glb")):
        if args.only and glb.stem not in args.only:
            continue
        for path in render_piece(glb.resolve(), out_dir.resolve(), args.views, args.samples):
            print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
