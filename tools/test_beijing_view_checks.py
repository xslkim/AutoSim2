"""Synthetic geometry tests. No renderer, imaging library or street imagery required."""
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np

if __package__:
    from .beijing_view_checks import check
else:
    from beijing_view_checks import check


class ViewChecks(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.job = Path(temp.name)
        self.core = self.job / "core"
        self.core.mkdir()
        # Coordinates deliberately far from the origin to exercise float32 storage.
        self.xy = np.array([-12572.3, 7433.9])
        self.refs = [
            dict(id="EX_04_axis", enu_from_guomao_v6_m=self.xy.tolist(), heading_deg=85),
            dict(id="EX_04_shop", enu_from_guomao_v6_m=self.xy.tolist(), heading_deg=0),
            dict(id="EX_detail", enu_from_guomao_v6_m=self.xy.tolist(), is_closeup=True),
            dict(id="EX_04_other", enu_from_guomao_v6_m=(self.xy + [.1, 0]).tolist()),
        ]

    def scene(self, offset=0., *, angle=23., look_delta=0., lines=(-.28, .28),
              name="STREET_AmberLine", start=-30., stop=45., z=.005, triangles=False,
              view="EX_04_axis", split=False):
        theta, alpha = np.radians([angle, angle + look_delta])
        forward = np.array([np.cos(theta), np.sin(theta)])
        right = np.array([forward[1], -forward[0]])
        eye = self.xy
        target = eye + 50*np.array([np.cos(alpha), np.sin(alpha)])
        shots = [dict(id="Ref_"+view, reference=view, eye=[*eye, 2.4], target=[*target, 2.4])]
        (self.job/"assignment.json").write_text(json.dumps(dict(reference_views=self.refs)))
        (self.job/"views.json").write_text(json.dumps(shots))
        section = dict(materials=[dict(name=name)], batches=[])
        sets = [[line] for line in lines] if split else [lines]
        for i, group in enumerate(sets):
            verts, faces = [], []
            for line in group:
                for top in (z-.003, z):
                    index = len(verts)
                    for s, t in ((start, -.06), (stop, -.06), (stop, .06), (start, .06)):
                        xy = self.xy + s*forward + (t+line-offset)*right
                        verts.append([*xy, top])
                    order = np.arange(index, index+4)
                    if top == z:
                        order = order[::-1]
                    if triangles:
                        faces.extend((order[[0, 1, 2]], order[[0, 2, 3]]))
                    else:
                        faces.append(order)
            file = f"batch_{i:04d}.npz"
            section["batches"].append(dict(file=file))
            size = 3 if triangles else 4
            np.savez_compressed(
                self.core/file, verts=np.array(verts, dtype=np.float32).ravel(),
                loops=np.array(faces).ravel(), loop_starts=np.arange(len(faces))*size,
                loop_totals=np.full(len(faces), size), mat_indices=np.zeros(len(faces), dtype=np.int32))
        (self.core/"section.json").write_text(json.dumps(section))
        return check(self.job)

    def test_reference_ids_not_render_names_or_new_points(self):
        data = self.scene(view="EX_04_shop")
        self.assertEqual(data["same_position"], [["EX_04_axis", "EX_04_shop", "EX_detail"]])
        self.assertIn("测深", data["same_position_note"])
        self.assertIsNone(data["lane"])
        self.assertEqual(data["issues"], [])

    def test_center_band_and_direction(self):
        data = self.scene()
        self.assertEqual(len(data["issues"]), 1)
        self.assertIn("Ref_EX_04_axis", data["issues"][0])
        self.assertAlmostEqual(data["lane"]["offset_m"], 0., delta=.001)
        self.assertAlmostEqual(data["lane"]["half_band_m"], .34, delta=.001)
        self.assertAlmostEqual(data["lane"]["stripe_spacing_m"], .56, delta=.001)
        self.assertEqual(data["lane"]["direction"], "双黄线内")

    def test_rotated_lane_offset_at_camera_not_segment_midpoint(self):
        for offset, direction in ((1.7, "右侧"), (-2.4, "左侧")):
            with self.subTest(offset=offset):
                data = self.scene(offset, angle=109., look_delta=5., start=-7., stop=220.)
                self.assertFalse(data["issues"])
                self.assertEqual(data["lane"]["direction"], direction)
                self.assertAlmostEqual(data["lane"]["offset_m"], offset, delta=.001)
                self.assertAlmostEqual(data["lane"]["heading_error_deg"], 5., delta=.001)

    def test_triangles_and_separate_batches(self):
        result = self.scene(.27, triangles=True, split=True, name="lane_YellowLine")
        self.assertTrue(result["issues"])
        self.assertAlmostEqual(result["lane"]["offset_m"], .27, delta=.001)

    def test_other_geometry_and_camera_directions(self):
        for args in [
            dict(lines=(.16,)), dict(lines=(-1.5, 1.5)), dict(name="SIGN_AmberLED"),
            dict(name="STREET_WhiteLine"), dict(z=.155), dict(start=12.),
            dict(stop=-4.), dict(look_delta=89.), dict(view="EX_detail"),
        ]:
            with self.subTest(**args):
                result = self.scene(**args)
                self.assertIsNone(result["lane"])
                self.assertFalse(result["issues"])

    def test_view_must_match_registration_and_not_be_closeup(self):
        self.refs[0]["is_closeup"] = True
        self.assertIsNone(self.scene()["lane"])
        self.refs.clear()
        self.assertIsNone(self.scene()["lane"])

    def test_no_duplicate_positions_with_missing_metadata(self):
        self.refs = [dict(id="EX_04_axis"), dict(id="EX_detail")]
        data = self.scene()
        self.assertEqual(data["same_position"], [])
        self.assertEqual(data["same_position_note"], "")

    def test_no_escape_from_core(self):
        self.scene()
        path = self.core / "section.json"
        data = json.loads(path.read_bytes())
        data["batches"][0]["file"] = "../outside.npz"
        path.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "batch path"):
            check(self.job)


if __name__ == "__main__":
    unittest.main()
