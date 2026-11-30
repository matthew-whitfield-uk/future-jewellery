"""Monolith ring checks. Run from the repo root:

    python -m unittest discover -s tools/tests -v
"""
import math
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

from pipeline.build import load_model, meshes_by_finish, to_solid  # noqa: E402
from pipeline.material import grams_from_mm3  # noqa: E402

model = load_model(ROOT / "models" / "monolith")


class TestRingSize(unittest.TestCase):
    def test_uk_sizes(self):
        # BS 6820: C is 40 mm round the inside, each letter adds 1.25 mm.
        self.assertAlmostEqual(model.uk_inner_diameter("C") * math.pi, 40.0)
        self.assertAlmostEqual(model.uk_inner_diameter("P") * math.pi, 56.25)
        self.assertAlmostEqual(model.uk_inner_diameter("UK P 1/2") * math.pi, 56.875)
        self.assertAlmostEqual(model.uk_inner_diameter("T"), 19.496, places=3)

    def test_size_changes_the_hole_only(self):
        for size in ("L", "P", "T"):
            solid = to_solid(model.build(**{**model.PARAMS, "ring_size": size}))
            bb = solid.BoundingBox()
            outer = model.uk_inner_diameter(size) + 2 * model.PARAMS["band_thickness"]
            self.assertAlmostEqual(bb.xlen, outer, places=2)
            self.assertAlmostEqual(bb.ylen, model.PARAMS["block_along"], places=2)


class TestV0(unittest.TestCase):
    def test_weight_and_finishes(self):
        solid = to_solid(model.build(**model.PARAMS))
        grams = grams_from_mm3(solid.Volume())
        low, high = 15, 18                       # the card's range at a mid size
        self.assertTrue(low <= grams <= high, grams)
        meshes = meshes_by_finish(solid, model, model.PARAMS)
        self.assertEqual(sorted(meshes), ["bar", "body"])


if __name__ == "__main__":
    unittest.main()
