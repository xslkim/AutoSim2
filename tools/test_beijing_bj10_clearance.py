"""No Blender, downloads or writes. Actual signed examples are optional."""
import json
import unittest
from unittest.mock import patch

import numpy as np
import beijing_bj10_clearance as c


class Clearance(unittest.TestCase):
    def test_axes(self):
        paths = c._east_routes([-11000., -10000.], [-5154.8, -5174.8])
        np.testing.assert_allclose(paths["axis"], [[-5164.6, -10510.], [-5174.8, -10000.]])
        np.testing.assert_allclose(paths["lane"], paths["axis"] - [1.3, 0])
        with self.assertRaises(ValueError):
            c._east_routes([-11000., -11000., -10000.], [-5154.8, -5154.8, -5174.8])

    def test_bike_side_vehicle_only_is_advisory(self):
        routes = c._east_routes([-11000., -10000.], [-5174.8, -5174.8])
        count = len(c._rays(routes["axis"], "nanyuan-brt")[0])

        def casts(*args):
            # Flat road under every ground ray. Parked car affects only one body ray.
            rays = args[1]
            floor = np.flatnonzero(rays[:, 0, 2] == .3)
            yield "a_road", floor, np.full(len(floor), .5)
            yield "a_traffic", np.array([hit]), np.array([.5])

        with patch.object(c, "_intersections", casts):
            hit = count - 1
            advisory = c._scan("nanyuan-brt", None, routes)
            self.assertEqual(advisory["issues"], [])
            self.assertEqual(advisory["checks"]["axis_traffic"]["hits"], 1)
            hit = 2 * count - 1
            blocked = c._scan("nanyuan-brt", None, routes)
            self.assertEqual(blocked["issues"], ["lane_traffic: ground=0, body=1"])

    def test_local_reproduction(self):
        original = c.ROOT / "outputs/beijing_local/versions/bj09"
        trial = c.ROOT / "outputs/beijing_city/bj09/verification"
        second = trial / "corridor/nanyuan-brt"
        if not all((base / job / "core/section.json").is_file()
                   for base in (original, trial) for job in c.JOBS) or not (second / "axis.json").is_file():
            self.skipTest("No local BJ09 diagnostic models")
        h, f = "shangdi-five", "nanyuan-brt"
        self.assertEqual(c.check(h, original / h)["checks"]["sd4_fixed"]["hits"], 15)
        self.assertFalse(c.check(h, trial / h)["issues"])
        for base, hits in [(original, 42), (trial, 11)]:
            d = c.check(f, base / f)["checks"]["axis_fixed"]
            self.assertEqual((d["bad"], d["hits"]), (921, hits))
        # The trial changed station X values in memory, preserving the old code.
        axis = json.loads((second / "axis.json").read_bytes())
        d = c._scan(f, second / "core", c._east_routes(axis["ys"], axis["axis"]))
        self.assertEqual(len(d["issues"]), 1)
        self.assertTrue(d["issues"][0].startswith("lane_traffic"))
        self.assertEqual(d["checks"]["lane_traffic"]["bad"], 22)
        json.dumps(d)
