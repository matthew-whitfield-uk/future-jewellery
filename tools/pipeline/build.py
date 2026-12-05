"""Build one piece: load its model script, then write every review file.

For each variant of a piece in models/<piece>/ this writes:

    <variant>.step         editable solid, for Plasticity and makers
    <variant>.stl          mesh, for printing
    <variant>.glb          mesh, for the browser viewer (glTF: metres, Y up)
    <variant>.weight.json  volume, weight at 925, bounding box, parameters
    renders/<variant>-{front,side,top,three-quarter}.png

A piece with one variant named after its folder gets plain names
(weight.json, sample.step and so on).
"""
from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path

import cadquery as cq
import numpy as np
import trimesh

from .material import (
    HALLMARK_EXEMPT_BELOW_G,
    MATERIAL_NAME,
    STERLING_DENSITY_G_PER_CM3,
    grams_from_mm3,
    hallmark_required,
)
from .render import render_views

ROOT = Path(__file__).resolve().parents[2]

# Mesh accuracy for STL, GLB and renders. The STEP file is exact.
LINEAR_TOLERANCE_MM = 0.005
ANGULAR_TOLERANCE_RAD = 0.1


class ModelError(Exception):
    pass


def load_model(piece_dir: Path):
    script = piece_dir / "model.py"
    if not script.exists():
        raise ModelError(f"{script} not found. Each piece needs a model.py; see tools/README.md.")
    spec = importlib.util.spec_from_file_location(f"model_{piece_dir.name.strip('_')}", script)
    module = importlib.util.module_from_spec(spec)
    sys.dont_write_bytecode = True
    spec.loader.exec_module(module)
    for name in ("NAME", "PARAMS", "build"):
        if not hasattr(module, name):
            raise ModelError(f"{script} must define {name}; see tools/README.md.")
    return module


def to_solid(result) -> cq.Shape:
    """Accept a Workplane, a Shape or a Solid from a model's build()."""
    if isinstance(result, cq.Workplane):
        shapes = result.vals()
        if len(shapes) != 1:
            raise ModelError(f"build() must give exactly one solid, got {len(shapes)} objects")
        result = shapes[0]
    if not isinstance(result, cq.Shape):
        raise ModelError(f"build() returned {type(result).__name__}, expected a CadQuery Workplane or Shape")
    solids = result.Solids()
    if len(solids) != 1:
        raise ModelError(f"the piece must be one solid (one block), got {len(solids)}")
    if not result.isValid():
        raise ModelError("the solid is not valid; check the model's booleans")
    return result


def mesh_of(shape: cq.Shape) -> trimesh.Trimesh:
    verts, tris = shape.tessellate(LINEAR_TOLERANCE_MM, ANGULAR_TOLERANCE_RAD)
    v = np.array([p.toTuple() for p in verts], float)
    mesh = trimesh.Trimesh(vertices=v, faces=np.array(tris, int), process=True)
    mesh.merge_vertices(digits_vertex=6)
    # A rounded corner can tessellate to zero-area triangles; drop them so the mesh stays closed.
    mesh.update_faces(mesh.nondegenerate_faces())
    mesh.remove_unreferenced_vertices()
    mesh.fix_normals()
    return mesh


def measure(shape: cq.Shape, mesh: trimesh.Trimesh) -> dict:
    volume = shape.Volume()                     # exact, from the solid
    weight = grams_from_mm3(volume)
    return {
        "material": MATERIAL_NAME,
        "density_g_per_cm3": STERLING_DENSITY_G_PER_CM3,
        "volume_mm3": round(volume, 3),
        "weight_g": round(weight, 3),
        "hallmark_required": hallmark_required(weight),
        "hallmark_exempt_below_g": HALLMARK_EXEMPT_BELOW_G,
        "bounding_box_mm": dict(zip("xyz", (round(float(v), 3) for v in mesh.extents))),
        "surface_area_mm2": round(shape.Area(), 3),
        "mesh": {
            "triangles": int(len(mesh.faces)),
            "watertight": bool(mesh.is_watertight),
            "volume_mm3": round(float(mesh.volume), 3),
        },
    }


def write_step(shape: cq.Shape, path: Path, name: str):
    cq.exporters.export(shape, str(path), exportType="STEP")
    # Fix the timestamp and author in the STEP header so rebuilding an
    # unchanged model gives an identical file.
    text = path.read_text(encoding="utf-8", errors="replace")
    text = re.sub(r"FILE_NAME\(.*?\);", f"FILE_NAME('{name}','2026-01-01T00:00:00',(''),(''),'future-jewellery pipeline','','');",
                  text, count=1, flags=re.S)
    # Name the part after the piece (Plasticity shows it) instead of a per-run counter.
    text = re.sub(r"'Open CASCADE STEP translator [^']*'", f"'{name}'", text)
    path.write_text(text, encoding="utf-8")


def meshes_by_finish(shape: cq.Shape, model, params: dict) -> dict[str, trimesh.Trimesh]:
    """Split the surface into one mesh per finish, using the model's finish_of(face, **params).

    finish_of returns "bar" for mirror faces (the bar and the primary chamfers)
    and "body" for everything else. A model without finish_of gets one "body" mesh.
    """
    finish_of = getattr(model, "finish_of", None)
    groups: dict[str, list] = {}
    for face in shape.Faces():
        name = finish_of(face, **params) if finish_of else "body"
        verts, tris = face.tessellate(LINEAR_TOLERANCE_MM, ANGULAR_TOLERANCE_RAD)
        if not tris:
            continue
        v = np.array([p.toTuple() for p in verts], float)
        groups.setdefault(name, []).append(trimesh.Trimesh(vertices=v, faces=np.array(tris, int), process=False))
    out = {}
    for name in sorted(groups, key=lambda n: (n != "body", n)):
        m = trimesh.util.concatenate(groups[name])
        m.merge_vertices(digits_vertex=6)
        out[name] = m
    return out


# glTF materials, one per finish. The viewer (B6) looks the meshes up by name.
FINISH_MATERIALS = {
    "body": dict(name="silver-brushed", roughnessFactor=0.35),
    "bar": dict(name="silver-mirror", roughnessFactor=0.05),
    "bar-satin": dict(name="silver-satin", roughnessFactor=0.22),
    "bar-blasted": dict(name="silver-blasted", roughnessFactor=0.62),
    "bar-inlay": dict(name="dark-inlay", roughnessFactor=0.6, metallicFactor=0.0, baseColorFactor=[0.03, 0.03, 0.035, 1.0]),
    "bar-blackened": dict(name="silver-blackened", roughnessFactor=0.55, baseColorFactor=[0.05, 0.05, 0.055, 1.0]),
}


def write_glb(meshes: dict[str, trimesh.Trimesh], path: Path):
    """One named mesh per finish ("body", and "bar" when the model has one)."""
    scene = trimesh.Scene()
    for name, mesh in meshes.items():
        m = mesh.copy()
        # Millimetres, Z up -> glTF metres, Y up.
        m.apply_transform(trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0]))
        m.apply_scale(0.001)
        m.visual = trimesh.visual.TextureVisuals(
            material=trimesh.visual.material.PBRMaterial(
                **{"baseColorFactor": [0.97, 0.96, 0.95, 1.0], "metallicFactor": 1.0,
                   **FINISH_MATERIALS.get(name, FINISH_MATERIALS["body"])},
            )
        )
        scene.add_geometry(m, node_name=name, geom_name=name)
    path.write_bytes(trimesh.exchange.gltf.export_glb(scene))


def build_piece(piece_dir: Path, out_dir: Path | None = None, renders: bool = True) -> list[dict]:
    piece_dir = piece_dir.resolve()
    out_dir = (out_dir or piece_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    model = load_model(piece_dir)
    variants = getattr(model, "VARIANTS", None) or {model.NAME: {}}
    language = getattr(model, "DESIGN_LANGUAGE_VERSION", None)
    if language is None:
        print(f"warning: {piece_dir.name}/model.py does not record DESIGN_LANGUAGE_VERSION", file=sys.stderr)
    try:
        source = str((piece_dir / "model.py").relative_to(ROOT))
    except ValueError:
        source = str(piece_dir / "model.py")

    reports = []
    for variant, overrides in variants.items():
        unknown = set(overrides) - set(model.PARAMS)
        if unknown:
            raise ModelError(f"variant {variant!r} sets unknown parameters: {', '.join(sorted(unknown))}")
        params = {**model.PARAMS, **overrides}
        shape = to_solid(model.build(**params))
        mesh = mesh_of(shape)

        single = len(variants) == 1
        weight_name = "weight.json" if single else f"{variant}.weight.json"
        write_step(shape, out_dir / f"{variant}.step", variant)
        mesh.export(out_dir / f"{variant}.stl")
        write_glb(meshes_by_finish(shape, model, params), out_dir / f"{variant}.glb")

        report = {
            "piece": model.NAME,
            "variant": variant,
            "source": source,
            "design_language_version": language,
            **measure(shape, mesh),
            "params": params,
        }
        note = getattr(model, "VARIANT_NOTES", {}).get(variant)
        if note:
            report["note"] = note
        (out_dir / weight_name).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

        if renders:
            caption = f"{variant}  ·  {report['weight_g']:.2f} g in 925"
            render_views(mesh, out_dir / "renders", variant, caption)
        reports.append(report)
    return reports
