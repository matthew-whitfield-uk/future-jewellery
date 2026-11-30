"""Split a solid's surface into brushed body and mirror-polished bar.

A model may define

    def mirror_region(**params):
        return lambda points: ...   # (n, 3) array of mm -> (n,) bool

saying which part of space is mirror polished (the bar and its chamfered
lips). Each face of the solid goes to "bar" when most of its area lies in
that region, and to "body" otherwise. The GLB then carries two meshes named
"body" and "bar", which the review viewer shows as two finishes.

The solid itself is never split: STEP, STL and weight still come from the
one block.
"""
from __future__ import annotations

import numpy as np
import trimesh
from OCP.BRep import BRep_Tool
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopAbs import TopAbs_REVERSED
from OCP.TopLoc import TopLoc_Location


def face_meshes(shape, linear_tolerance: float, angular_tolerance: float):
    """One (vertices, triangles) pair per face of the solid, outward facing."""
    BRepMesh_IncrementalMesh(shape.wrapped, linear_tolerance, False, angular_tolerance, True)
    out = []
    for face in shape.Faces():
        loc = TopLoc_Location()
        tri = BRep_Tool.Triangulation_s(face.wrapped, loc)
        if tri is None:
            continue
        trsf = loc.Transformation()
        verts = np.array(
            [tri.Node(i).Transformed(trsf).Coord() for i in range(1, tri.NbNodes() + 1)], float
        )
        faces = np.array(
            [tri.Triangle(i).Get() for i in range(1, tri.NbTriangles() + 1)], int
        ) - 1
        if face.wrapped.Orientation() == TopAbs_REVERSED:
            faces = faces[:, ::-1]
        out.append((verts, faces))
    return out


def split_by_finish(shape, in_mirror, linear_tolerance: float, angular_tolerance: float):
    """Return (body_mesh, bar_mesh). bar_mesh is None when no face is mirror."""
    groups = {"body": [], "bar": []}
    for verts, faces in face_meshes(shape, linear_tolerance, angular_tolerance):
        tri = verts[faces]
        centres = tri.mean(axis=1)
        areas = 0.5 * np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1)
        total = areas.sum()
        if total <= 0:
            continue
        share = float((areas * np.asarray(in_mirror(centres), bool)).sum() / total)
        groups["bar" if share > 0.5 else "body"].append((verts, faces))

    def join(parts):
        if not parts:
            return None
        vs, fs, offset = [], [], 0
        for v, f in parts:
            vs.append(v)
            fs.append(f + offset)
            offset += len(v)
        mesh = trimesh.Trimesh(vertices=np.vstack(vs), faces=np.vstack(fs), process=True)
        mesh.merge_vertices(digits_vertex=6)
        return mesh

    return join(groups["body"]), join(groups["bar"])
