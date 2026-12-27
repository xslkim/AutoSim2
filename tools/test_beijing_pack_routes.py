"""Offline BJ02/BJ03 assembly checks. No Git operations or rendering."""
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

import beijing_pack as pack


def _ticket(pc, job):
    return dict(id=job, machine=pc, stage="route", wave="bj03",
                branch=f"bj/bj03/{pc.lower()}", bounds_xy_m=[0, 0, 1000, 1000],
                local_out=f"outputs/beijing_jobs/{job}", sequence=1)


def _box(ir, root):
    root.box((0, 0, 1), (1, 1, 2), ir.mat("test", "#999999"))


class RouteAssemblyTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(patch.object(pack.dispatch, "ROOT", self.root))
        self.branch = self.enterContext(patch.object(pack, "_current_branch"))
        self.routes = {"A": [_ticket("A", "zgc"), _ticket("A", "south")],
                       "B": [_ticket("B", "zgc-n")], "C": [_ticket("C", "art798")]}
        self.load = Mock(return_value=self.routes)
        self.enterContext(patch.dict(sys.modules, beijing_routes=SimpleNamespace(load_routes=self.load)))
        self.views = [dict(id=name, eye=[x, 0, 1], target=[0, 1, 1], hfov=75)
                      for name, x in (("Main", 0), ("Offset", 5))]

    def build(self, branch, job, wave="bj03", *, origin=(12, 18, 0), part=_box):
        self.branch.return_value = branch
        with redirect_stdout(StringIO()):
            pack.assemble(job, {"test": part}, self.views, origin=origin)
        folder = self.root/"outputs"/"beijing_jobs"/job
        section = pack.dispatch.read(folder/"section.json")
        self.assertEqual(section["section"], wave+"_"+job)
        self.assertEqual(section["batches"][0]["category"], section["section"])
        return pack.dispatch.read(folder/"assignment.json")

    def test_each_worker_and_integration(self):
        # The original order() shape has no explicit wave field.
        self.routes["C"][0].pop("wave")
        for tickets in self.routes.values():
            for t in tickets:
                for branch in (t["branch"], "integrate/bj03"):
                    with self.subTest(branch=branch, job=t["id"]):
                        self.assertEqual(self.build(branch, t["id"]), t)

    def test_reject_other_workers_before_build_or_write(self):
        part = Mock()
        for ticket in (self.routes["B"][0], self.routes["C"][0]):
            with self.assertRaisesRegex(ValueError, "belongs to"):
                self.build("bj/bj03/a", ticket["id"], part=part)
        with self.assertRaisesRegex(ValueError, "assignment"):
            self.build("bj/bj03/b", "unassigned", part=part)
        part.assert_not_called()
        self.assertFalse((self.root/"outputs").exists())

    def test_remapped_assignment_and_duplicates(self):
        original = self.routes["A"][0]
        for field, bad in (("machine", "B"), ("branch", "bj/bj03/c"), ("stage", "pilot"),
                           ("wave", "bj02"), ("local_out", "outputs/beijing_jobs/zgc-n")):
            with self.subTest(field=field), patch.dict(original, {field: bad}):
                with self.assertRaises(ValueError):
                    self.build("bj/bj03/a", "zgc")
        self.routes["B"].append(_ticket("B", "zgc"))
        with self.assertRaisesRegex(ValueError, "assignment"):
            self.build("integrate/bj03", "zgc")
        self.assertFalse((self.root/"outputs").exists())

    def test_main_rollover_and_historical_rebuild(self):
        handoff = self.root/"districts"/"beijing"/"zgc"/"handoff.json"
        handoff.parent.mkdir(parents=True)
        for state in (None, {"id": "zgc"}, {"wave": "bj02"}):
            if state is not None:
                handoff.write_text(json.dumps(state), "utf8")
            old = self.build("main", "zgc", "bj02", origin=(-12500, 7500, 0))
            self.assertEqual(old["branch"], "bj/bj02/zgc")
        self.load.assert_not_called()
        handoff.write_text(json.dumps({"id": "zgc", "wave": "bj03"}), "utf8")
        self.assertEqual(self.build("main", "zgc"), self.routes["A"][0])
        self.assertEqual(self.build("main", "south"), self.routes["A"][1])
        self.assertEqual(self.build("integrate/bj02", "zgc", "bj02",
                                    origin=(-12500, 7500, 0)), old)
        for job in ("south", "wj", "oly"):
            with self.assertRaisesRegex(ValueError, "pilot"):
                self.build("integrate/bj02", job)

    def test_reused_name_uses_route_bounds(self):
        with self.assertRaisesRegex(ValueError, "outside the tile"):
            self.build("bj/bj03/a", "zgc", origin=(-12500, 7500, 0))
        self.assertFalse((self.root/"outputs").exists())

    def test_preview_has_separate_mesh_and_metadata(self):
        ticket = dict(_ticket("A", "sample"), read_margin_m=80,
                      reference_views=[dict(id="east", enu_from_guomao_v6_m=[12, 7],
                                            heading_deg=90, pitch_deg=0, est_hfov_deg=86)])
        def preview(ir, root):
            root.box((0, 24, 2), (2, 2, 4), ir.mat("extra", "#eeeedd"))

        with patch.object(pack, "_assignment", return_value=("bj03", ticket)), \
             patch.object(sys, "argv", ["build.py", "--local-review"]), redirect_stdout(StringIO()):
            pack.assemble("sample", {"road": _box}, self.views, origin=(100, 990, 0), context=preview)
            folder = self.root/"outputs/beijing_local/sample"
            core = pack.dispatch.read(folder/"core/section.json")
            side = pack.dispatch.read(folder/"context/section.json")
            self.assertEqual(len(core["batches"]), 1)
            self.assertEqual(len(core["materials"]), 1)
            self.assertTrue(side["stats"]["preview_only"])
            self.assertEqual(side["batches"][0]["category"], "preview_only")
            self.assertFalse((self.root/"outputs/beijing_jobs").exists())
            camera = pack.dispatch.read(folder/"views.json")[-1]
            self.assertEqual(camera["id"], "Ref_east")
            self.assertAlmostEqual(camera["target"][0], 62.)
            self.assertAlmostEqual(camera["target"][1], 7.)
            with self.assertRaisesRegex(ValueError, "outside the tile"):
                pack.assemble("sample", {"bad": preview}, self.views, origin=(100, 990, 0), context=preview)
            ticket["read_margin_m"] = 5
            with self.assertRaisesRegex(ValueError, "outside the tile"):
                pack.assemble("sample", {"road": _box}, self.views, origin=(100, 990, 0), context=preview)

    def test_matched_closeup_preserves_source_frame_and_true_heading(self):
        from PIL import Image
        photos = self.root / "refs"
        photos.mkdir()
        Image.new("RGB", (1015, 938)).save(photos/"view.png")
        ref = dict(id="test", enu_from_guomao_v6_m=[12, 7], is_closeup=True,
                   heading_deg=0, pitch_deg=0, est_hfov_deg=36, file="refs/view.png")
        ticket = dict(reference_views=[ref])
        self.assertEqual(list(pack.reference_cameras(ticket, 2.32)), [])
        camera, = pack.reference_cameras(ticket, 2.32, match_frame=True)
        self.assertEqual(camera["frame_wh"], [1015, 938])
        self.assertEqual(camera["target"], [12, 57, 2.32])
        self.assertEqual(camera["hfov"], 36)
        self.assertTrue(camera["closeup"])
        ref["file"] = "refs/../bad.png"
        with self.assertRaisesRegex(ValueError, "reference location"):
            list(pack.reference_cameras(ticket, 2.32, match_frame=True))


if __name__ == "__main__":
    unittest.main()
