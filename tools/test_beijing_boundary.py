"""Offline tests for the Beijing planning footprint. No output files are written."""

import json
import unittest

from shapely.geometry import LineString, box, shape

import beijing_boundary as b
import beijing_dispatch as dispatch


def ring(lo, hi):
    return LineString(box(lo, lo, hi, hi).exterior.coords)


class BoundaryTest(unittest.TestCase):
    def test_projection_matches_existing_tile_coordinates(self):
        cfg = dispatch.read(dispatch.CONFIG)
        for lat, lon in (b.ORIGIN, (39.998358, 116.36506), (40.401, 116.132), (39.1, 117.8)):
            _, xy = dispatch.tile(lat, lon, cfg)
            self.assertEqual(b.enu(lon, lat), xy)

    def test_reversed_open_ways_form_ring_missing_reference_stays_visible(self):
        ways = {1: LineString([(0, 0), (2, 0), (2, 2)]),
                2: LineString([(0, 0), (0, 2), (2, 2)])}
        g, a = b.boundary(dict(name="test", outer=[2, 99, 1], inner=[]), ways)
        self.assertTrue(g.equals(box(0, 0, 2, 2)))
        self.assertEqual(a["outer"]["missing_way_ids"], [99])
        self.assertEqual(a["outer"]["ring_count"], 1)

    def test_hole_and_nested_island_both_survive(self):
        ways = {1: ring(0, 10), 2: ring(2, 8), 3: ring(4, 6), 4: ring(12, 14)}
        g, a = b.boundary(dict(name="test", outer=[4, 1, 3], inner=[2]), ways)
        self.assertEqual(g.area, 100 - 36 + 4 + 4)
        self.assertEqual((a["parts"], a["holes"]), (3, 1))
        self.assertFalse(g.intersects(box(2.5, 2.5, 3, 3)))
        self.assertTrue(g.covers(box(4, 4, 6, 6)))

    def test_missing_hole_or_open_lines_do_not_get_repaired(self):
        ways = {1: ring(0, 10), 2: LineString([(4, 4), (9, 8)]), 3: ring(13, 15)}
        for outer, inner in (([1, 2], []), ([1], [2]), ([1], [3]), ([1], [999]), ([999], [])):
            with self.subTest(outer=outer, inner=inner), self.assertRaises(ValueError):
                b.boundary(dict(name="test", outer=outer, inner=inner), ways)

    def test_sum_of_areas_can_mask_overlap_and_gaps(self):
        districts = {"a": box(0, 0, 2, 2), "b": box(1, 0, 3, 2)}
        audit = b.compare(box(0, 0, 4, 2), districts)
        self.assertEqual(audit["pairwise_overlap_m2"], 2.)
        self.assertEqual(audit["uncovered_city_m2"], 2.)
        self.assertEqual(audit["symmetric_difference_m2"], 2.)
        self.assertEqual(audit["outside_city_m2"], 0.)


@unittest.skipUnless(b.PBF.is_file(), "Private Beijing PBF is optional")
class ExtractTest(unittest.TestCase):
    def test_extract_roundtrip(self):
        packet = json.loads(json.dumps(b.build()))
        result = b.verify(packet)
        self.assertEqual(result["district_pairs_checked"], 120)
        self.assertEqual(result["symmetric_difference_m2"], 0.)
        self.assertEqual(result["pairwise_overlap_m2"], 0.)
        self.assertTrue(packet["audit"]["incomplete_source"])
        missing = packet["audit"]["missing_way_ids"]
        self.assertEqual(missing, [243127286, 1128397105, 1175822938, 1175822939,
                                   1175822940, 1175822941, 1177921824, 1212093904, 1212093908])
        rels = packet["audit"]["relations"]
        affected = {k: r["outer"]["missing_way_ids"] for k, r in rels.items()
                    if r["outer"]["missing_way_ids"]}
        self.assertEqual(affected, {"北京市": missing, "西城区": missing})
        self.assertEqual(rels["顺义区"]["holes"], 1)
        self.assertEqual(rels["朝阳区"]["parts"], 2)
        shunyi = shape(packet["districts"]["顺义区"])
        chaoyang = shape(packet["districts"]["朝阳区"])
        enclave = min(chaoyang.geoms, key=lambda part: part.area)
        self.assertTrue(enclave.exterior.equals(shunyi.interiors[0]))
        self.assertTrue(shape(packet["city"]).covers(enclave))


if __name__ == "__main__":
    unittest.main()
