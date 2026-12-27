"""Geometry regression tests. No source photos, native rendering or Git required."""
from pathlib import Path
import math
from random import Random
import tempfile
import unittest

import beijing_pack as pack
from beijing_assets.shop_check import inspect
from beijing_assets.foliage import winter_street_tree
from beijing_assets.storefront import display
from beijing_review_paths import review_root


class WindowTest(unittest.TestCase):
    def window(self, rotation=0., clear_depth=None):
        ir = pack.DistrictIR("test")
        wall = ir.mat("Solid", "#222222")
        glass = ir.mat("Window", "#224455", kind="clear_glass")
        origin = (-10247., 7529., .17)
        bay = ir.batch("shop").child(origin, rotation)
        bay.box((0., -.05, 1.40), (3., .05, 2.8), glass)
        display(bay, 3., 1, wall, wall, wall, [wall], clear_depth=clear_depth)
        return ir, ir.batch("building").child(origin, rotation), wall

    def test_empty(self):
        self.assertEqual(inspect(pack.DistrictIR("empty"))["total"], 0)

    def test_limewash_uses_bent_stem(self):
        ir = pack.DistrictIR("winter")
        bark = ir.mat("Bark", "#554433")
        lime = ir.mat("Lime", "#eeeeee")
        tree = ir.batch("winter")
        winter_street_tree(tree, Random(63), bark, bark, 1.1, trunk_sides=16, lime=lime)
        pack._validate(ir, [-50, -50, 50, 50])
        self.assertIn(lime, tree.buf.mat_indices)
        # The upper paint edge and next bark segment must share actual indices.
        buf = tree.buf
        painted, brown = set(), set()
        for i, m in enumerate(buf.mat_indices):
            start = buf.loop_starts[i]
            (painted if m == lime else brown).update(buf.loops[start:start+buf.loop_totals[i]])
        self.assertEqual(len(painted & brown), 16)
        self.assertTrue(all(abs(buf.verts[i*3+2]-1.07) < 1e-5 for i in painted & brown))

    def test_short_depth(self):
        for depth in (1.2, math.nan, -1):
            with self.assertRaises(ValueError):
                self.window(clear_depth=depth)

    def test_glass_and_shelves_are_exempt(self):
        ir, bay, wall = self.window(clear_depth=1.40)
        bay.box((0, 2.1, 1.55), (5., 1.4, 3.1), wall)
        self.assertEqual(inspect(ir)["windows"][0]["hits"], 0)

    def test_thin_post_not_a_blocking_wall(self):
        ir, bay, wall = self.window()
        bay.box((.065*3*.78, 0., 1.4), (.06, .15, 2.8), wall)
        data = inspect(ir)["windows"][0]
        self.assertEqual(data["hits"], 3)
        self.assertFalse(data["blocked"])

    def test_actual_obstruction_in_rotated_shop(self):
        for yaw in (0., .06946, math.pi, -2.3):
            ir, bay, wall = self.window(yaw)
            bay.box((0., .63, 1.4), (3., 1., 2.8), wall)
            row = inspect(ir)["windows"][0]
            self.assertEqual(row["materials"], {"Solid": 9})
            self.assertTrue(row["blocked"])
            self.assertAlmostEqual(row["nearest_m"], .13, places=2)

    def test_isolation(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp).resolve()
            self.assertEqual(review_root(p), p/"outputs/beijing_local")
            self.assertEqual(review_root(p, "P0_final"), p/"outputs/beijing_local/versions/P0_final")
            for tag in ("..", ".", "C:/", "name/else", "a\\b"):
                with self.assertRaises(ValueError):
                    review_root(p, tag)


if __name__ == "__main__":
    unittest.main()
