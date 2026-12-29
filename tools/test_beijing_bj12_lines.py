"""Offline checks for the Huaifang West Rd solid line gate. No job writes."""
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import numpy as np
import shapely as sh

import beijing_bj12_lines as lines


def ribbons(job):
    # Simulate a model made of .15 m four-corner ribbons, with opening breaks.
    paint, asphalt = [], []
    for direction, (ys, xs) in lines.AXES[job].items():
        asphalt.append(sh.LineString(list(zip(xs, ys))).buffer(6.5, join_style="mitre"))
        for low, high in lines.SPANS[job]:
            points = [low] + [y for y in ys if low < y < high] + [high]
            for y0, y1 in zip(points, points[1:]):
                for offset in (2.25, 6.25):
                    x0, x1 = np.interp([y0,y1], ys, xs) + (offset if direction == "nb" else -offset)
                    paint.append(sh.Polygon([(x0-.075,y0),(x0+.075,y0),(x1+.075,y1),(x1-.075,y1)]))
    return sh.union_all(paint), sh.union_all(asphalt)


def examine(job, paint, road):
    with patch.object(lines, "_faces", return_value=(paint, road)):
        return lines.check(job, Path("unused"))


class Lines(unittest.TestCase):
    def test_two_sides_match_with_junction_gaps(self):
        for job in lines.AXES:
            report = examine(job, *ribbons(job))
            self.assertEqual(report["issues"], [])
            self.assertEqual(report["warnings"], [])
            self.assertEqual(len(report["stripes"]), 4)
            for result in report["stripes"].values():
                self.assertAlmostEqual(result["target_x"], result["seam_x"], delta=.003)
                self.assertEqual(result["missing_m"], 0.)
            json.dumps(report, allow_nan=False)

    def test_small_gap_axis_shift_and_missing_pavement(self):
        job = "xingong"
        paint, road = ribbons(job)
        hole = sh.box(-9000, -10963.051, -8000, -10962.933)
        issue = examine(job, paint.difference(hole), road)
        self.assertEqual(len(issue["issues"]), 4)
        self.assertAlmostEqual(issue["stripes"]["sb-inner"]["missing_m"], .112, delta=.004)
        drift = sh.box(-8312., -10990., -8311.8, -10988.)
        shifted = examine(job, paint.union(drift), road)
        self.assertIn("off_axis_m2", str(shifted["issues"]))
        gap = examine(job, paint, road.difference(sh.box(-9000,-10963.,-8000,-10960.)))
        self.assertIn("off_road_m2", str(gap["issues"]))

    def test_seam_inset_fails_without_interior_gap(self):
        paint, road = ribbons("xingong-south")
        paint = paint.intersection(sh.box(-9000., -12000., -8000., -11000.03))
        report = examine("xingong-south", paint, road)
        self.assertEqual(len(report["issues"]), 4)
        self.assertTrue(all("seam" in issue for issue in report["issues"]))

    def test_visible_road_faces_only(self):
        scene = dict(materials=[dict(name="XG_S_BikeOrangeStripe"), dict(name="XG_S_AsphaltMain")],
                     batches=[dict(name="xingong_road",file="dummy.npz")])
        xyz = [[(0.,0.,z), (2.,0.,z), (2.,1.,z), (0.,1.,z)] for z in (.0034, -.04, 0.)]
        mesh = dict(loop_starts=np.arange(0,12,4), loop_totals=np.array([4,4,4]),
                    mat_indices=np.array([0,0,1]), verts=np.array(xyz), loops=np.arange(12))
        with patch.object(Path, "read_bytes", return_value=json.dumps(scene).encode()), \
                patch.object(np, "load") as loader:
            loader.return_value.__enter__.return_value = mesh
            paint, road = lines._faces(Path("dummy"))
        self.assertEqual(paint.area, 2.)
        self.assertEqual(road.area, 2.)
        self.assertEqual(lines.check("tiancun", Path("unused"))["issues"], [])
        self.assertTrue(examine("xingong", sh.Polygon(), road)["issues"])

    def test_bj11_baked_stripes_fail_and_corrected_ones_fit_original_road(self):
        root = Path(__file__).resolve().parents[1]/"outputs/beijing_local/versions/bj11"
        for job in lines.AXES:
            if not (root/job/"core/section.json").is_file():
                self.skipTest("Private BJ11 meshes unavailable")
            report = lines.check(job, root/job)
            json.dumps(report, allow_nan=False)
            self.assertEqual(len(report["issues"]), 4)
            for key, row in report["stripes"].items():
                self.assertIsNone(row["seam_x"])
                self.assertGreater(row["missing_m"], 300.)
                if key.endswith("outer"):
                    self.assertGreater(row["off_road_m2"], 10.)
            _, road = lines._faces(root/job/"core")
            self.assertEqual(examine(job, ribbons(job)[0], road)["issues"], [])


if __name__ == "__main__":
    unittest.main()
