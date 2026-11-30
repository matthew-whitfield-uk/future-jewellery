"""Pipeline tests. Run from the repo root:

    python -m unittest discover -s tools/tests -v
"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))

import cadquery as cq  # noqa: E402

from pipeline.build import build_piece, measure, mesh_of, to_solid  # noqa: E402
from pipeline.material import STERLING_DENSITY_G_PER_CM3, grams_from_mm3, hallmark_required  # noqa: E402

CUBE_MODEL = '''
import cadquery as cq
NAME = "cube"
DESIGN_LANGUAGE_VERSION = "test"
PARAMS = {"side": 10.0}
def build(side):
    return cq.Workplane("XY").box(side, side, side)
'''


class TestWeight(unittest.TestCase):
    def test_density_is_sterling(self):
        self.assertEqual(STERLING_DENSITY_G_PER_CM3, 10.36)

    def test_ten_mm_cube_weighs_10_36_g(self):
        cube = to_solid(cq.Workplane("XY").box(10, 10, 10))
        report = measure(cube, mesh_of(cube))
        self.assertAlmostEqual(report["volume_mm3"], 1000.0, places=3)
        self.assertAlmostEqual(report["weight_g"], 10.36, places=3)
        self.assertTrue(report["mesh"]["watertight"])
        self.assertAlmostEqual(report["mesh"]["volume_mm3"], 1000.0, places=1)

    def test_hallmark_threshold(self):
        self.assertFalse(hallmark_required(7.77))
        self.assertTrue(hallmark_required(7.78))
        self.assertAlmostEqual(grams_from_mm3(1000), 10.36)


class TestBuild(unittest.TestCase):
    def test_cube_piece_writes_every_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            piece = Path(tmp) / "cube"
            piece.mkdir()
            (piece / "model.py").write_text(CUBE_MODEL)
            build_piece(piece)
            for name in ["cube.step", "cube.stl", "cube.glb", "weight.json"]:
                self.assertTrue((piece / name).stat().st_size > 0, name)
            for view in ["front", "side", "top", "three-quarter"]:
                self.assertTrue((piece / "renders" / f"cube-{view}.png").exists(), view)
            report = json.loads((piece / "weight.json").read_text())
            self.assertEqual(report["weight_g"], 10.36)
            self.assertEqual(report["bounding_box_mm"], {"x": 10.0, "y": 10.0, "z": 10.0})

    def test_rebuild_is_identical(self):
        with tempfile.TemporaryDirectory() as tmp:
            piece = Path(tmp) / "cube"
            piece.mkdir()
            (piece / "model.py").write_text(CUBE_MODEL)
            build_piece(piece, renders=False)
            first = {p.name: p.read_bytes() for p in piece.iterdir() if p.is_file()}
            build_piece(piece, renders=False)
            second = {p.name: p.read_bytes() for p in piece.iterdir() if p.is_file()}
            self.assertEqual(first, second)

    def test_mirror_region_gives_a_bar_mesh(self):
        import trimesh
        model = CUBE_MODEL + '''
def mirror_region(side):
    return lambda p: p[:, 2] > side / 2 - 0.01      # the top face is the bar
'''
        with tempfile.TemporaryDirectory() as tmp:
            piece = Path(tmp) / "cube"
            piece.mkdir()
            (piece / "model.py").write_text(model)
            build_piece(piece, renders=False)
            scene = trimesh.load(piece / "cube.glb")
            self.assertEqual(sorted(scene.geometry), ["bar", "body"])
            # glTF is in metres: one 10 mm face is the bar, the other five are the body.
            self.assertAlmostEqual(scene.geometry["bar"].area * 1e6, 100.0, places=3)
            self.assertAlmostEqual(scene.geometry["body"].area * 1e6, 500.0, places=3)
            self.assertEqual(json.loads((piece / "weight.json").read_text())["weight_g"], 10.36)


if __name__ == "__main__":
    unittest.main()
