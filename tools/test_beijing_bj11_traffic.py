"""No writes to the workspace. Private BJ09/BJ10 examples are optional."""
from pathlib import Path
import json
import unittest
from unittest.mock import patch

import numpy as np
import shapely as sh

import beijing_bj11_traffic as safety


class TrafficTest(unittest.TestCase):
    def test_unrelated_job_does_not_read_files(self):
        self.assertEqual(safety.check("joy-pilot", Path("not-a-directory"))["issues"], [])

    def test_cycle_seat_and_walker_not_car_cabins(self):
        # A bike seat can use the cabin palette. It has no saloon floor.
        data = dict(materials=[dict(name="H_T_cabin"), dict(name="H_T_ink")],
                    batches=[dict(file="test.npz", name="x_traffic")])
        mesh = dict(loop_starts=np.array([0, 4]), loop_totals=np.array([4, 4]),
                    verts=np.array([[0, 0, .4], [0, .3, .4], [.3, .3, .4], [.3, 0, .4]] * 2),
                    loops=np.arange(8), mat_indices=np.array([0, 1]))
        with patch.object(Path, "read_bytes", return_value=json.dumps(data).encode()), \
                patch.object(np, "load") as loader:
            loader.return_value.__enter__.return_value = mesh
            report = safety.check("fengke", Path("not-a-directory"))
        self.assertEqual(report["vehicles"], 0)
        self.assertTrue(report["warnings"])
        self.assertEqual(report["issues"], [])

    def test_markings_edges_and_glass(self):
        def prepare(line_x, name, glass=False):
            def slices(core, z):
                yield False, np.array([sh.LineString([(line_x,-8),(line_x,8)])]), np.array([name])
                if glass and z > 1:
                    yield True, np.array([sh.LineString([(-1,0),(1,0)])]), np.array(["ABP_T_windshield"])

            motor = [(np.array([0., 0.]), 0., sh.box(-.9, -2.27, .9, 2.27))]
            with patch.object(safety, "_vehicles", return_value=motor), \
                    patch.object(safety, "sections", side_effect=slices):
                return safety.check("shangdi-hub", Path("not-a-directory"))

        self.assertFalse(prepare(0, "Road_WhiteLine")["examples"])
        self.assertFalse(prepare(1.01, "MedianFenceBlack")["examples"])
        self.assertTrue(prepare(0, "WinterShrub")["warnings"])
        self.assertFalse(prepare(.80, "MedianFenceBlack")["issues"])
        self.assertIn("MedianFenceBlack", prepare(.80, "MedianFenceBlack", True)["issues"][0])
        self.assertTrue(prepare(0, "LobbyWall")["issues"])

    def test_signed_local_releases(self):
        versions = Path(__file__).resolve().parents[1]/"outputs/beijing_local/versions"
        targets = {"shangdi-hub": (12, 2, "GuardrailWhite"), "fengke": (15, 1, "MedianFenceBlack"),
                   "fengtai-abp": (25, 6, "Lobby")}
        if not all((versions/v/j/"core/section.json").exists()
                   for v in ("bj09", "bj10") for j in targets):
            self.skipTest("Local BJ09/BJ10 releases unavailable")
        for job, (count, bad, material) in targets.items():
            with self.subTest(job=job):
                report = safety.check(job, versions/"bj10"/job)
                json.dumps(report, allow_nan=False)
                self.assertEqual(report["vehicles"], count)
                self.assertEqual(len(report["issues"]), bad)
                self.assertIn(material, str(report["issues"]))
                self.assertTrue(any(e["required"] for e in report["examples"]))
                prior = safety.check(job, versions/"bj09"/job)
                self.assertEqual(len(prior["issues"]), int(job=="fengke"))


if __name__ == "__main__":
    unittest.main()
