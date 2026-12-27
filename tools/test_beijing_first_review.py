"""First-delivery review tests with miniature offline PNG and JSON fixtures."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image

import beijing_first_review as first


def write(path, obj):
    path.write_text(json.dumps(obj), "utf8")


class FirstReviewTest(unittest.TestCase):
    def test_upward_detail_is_separate_from_missing_ground(self):
        cam = dict(reference="detail", closeup=True, eye=[0,0,2.48], target=[50,0,12.53],
                   hfov=36., frame_wh=[1024,640])
        c={k:{"detail":dict(tested=0,misses=0)} for k in ("core","combined")}
        for v, warn in [(cam,True),(dict(cam,target=[50,0,4]),False),
                        (dict(cam,closeup=False),False),(dict(cam,reference=""),False)]:
            issues,warnings=[],[]
            first.check_coverage(c,"detail",issues,v,warnings)
            self.assertEqual((len(issues),len(warnings)),(int(not warn),int(warn)))
        for layer in c.values():
            layer["detail"].update(tested=3,misses=1)
        issues=[]
        first.check_coverage(c,"detail",issues,cam,[])
        self.assertEqual(len(issues),1)

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        (self.root / "refs").mkdir()
        (self.root / "tools/beijing_assets").mkdir(parents=True)
        template = first.ROOT / "tools/beijing_assets/review.html"
        (self.root / "tools/beijing_assets/review.html").write_bytes(template.read_bytes())
        base = patch.object(first, "ROOT", self.root)
        base.start()
        self.addCleanup(base.stop)
        ref = dict(id="OLY_03_WaterCube", file="refs/pool.png", enu_from_guomao_v6_m=[0, 0],
                   is_closeup=False, capture_datetime="2014-11-24", heading_deg=0, pitch_deg=0,
                   est_hfov_deg=86.)
        self.ticket = dict(id="oly", machine="B", seq=4, cell=[0, 0], topic="测试",
                           reference_views=[ref])
        self.routes = {"B": [self.ticket], "C": [dict(self.ticket, id="art751", machine="C", seq=2)]}
        self.folder = first.review_root(self.root, first.TAGS["B"]) / "oly"
        (self.folder / "core").mkdir(parents=True)
        supplement = self.root / "outputs/beijing_refs/oly/index.html"
        supplement.parent.mkdir(parents=True)
        supplement.touch()
        Image.new("RGB", (40, 30)).save(self.root / ref["file"])
        main = dict(id="Main", eye=[0, 0, 2.5], target=[0, 50, 2.5], hfov=86.)
        self.views = [main, dict(main, id="Offset", eye=[2, 3, 2]),
                      dict(main, id="Ref_OLY_03_WaterCube", reference=ref["id"],
                           frame_wh=[40, 30], closeup=False)]
        self.shots = []
        for v in self.views:
            h = 1440 if v.get("reference") else 1080
            self.shots.append(dict(camera=v, width=1920, height=h, samples=32, version="4", device="CPU"))
            Image.new("L", (1920, h)).save(self.folder / (v["id"]+".png"))
        self.coverage = {k: {v["id"]: dict(tested=32, misses=0) for v in self.views}
                         for k in ("core", "combined")}
        self.coverage["core"]["Main"]["misses"] = 2
        write(self.folder / "assignment.json", self.ticket)
        write(self.folder / "views.json", self.views)
        write(self.folder / "render-all.json", self.shots)
        write(self.folder / "coverage.json", self.coverage)
        write(self.folder / "timing.json", dict(total=1.0))
        write(self.folder / "shop_checks.json", dict(total=0, blocked=0, windows=[]))
        write(self.folder / "core/section.json", dict(materials=[], batches=[]))

    def inspect(self):
        return first.review(self.ticket, first.TAGS["B"])

    def test_first_photo_and_all_optional_views(self):
        packet = first.collect(first.TAGS, self.routes)
        self.assertEqual(packet["counts"], {"missing": 1, "pending": 1, "error": 0})
        job = packet["jobs"]["oly"]
        self.assertEqual(job["href"], "BJ04.html#oly-Ref_OLY_03_WaterCube")
        self.assertEqual(job["tested"], 96)
        self.assertEqual(job["missed"], 0)
        photo, main, offset = packet["rows"]
        self.assertEqual((main["key"], offset["key"]), ("Main", "Offset"))
        self.assertTrue(photo["left"].endswith("/refs/pool.png"))
        self.assertTrue(photo["supplement"].endswith("oly/index.html"))
        self.assertFalse(main["left"])
        self.assertEqual((photo["heading_deg"], photo["pitch_deg"]), (0, 0))
        page = first.html(packet)
        self.assertIn(first.CONFLICT, page)
        self.assertIn("pool.png", page)
        self.assertNotIn("__REVIEWS__", page)
        self.assertNotIn("查看返修前", page)
        self.assertNotIn("已验收", page)

    def test_empty_and_partial_builds(self):
        data = first.collect({"B": "new", "C": "new"}, self.routes)
        self.assertEqual(data["counts"]["missing"], 2)
        self.assertIn("当前还没有", first.html(data))
        (self.folder / "render-all.json").unlink()
        report, rows = self.inspect()
        self.assertEqual(report["status"], "error")
        self.assertFalse(rows)

    def test_stale_camera_and_same_error_in_both_manifests(self):
        self.views[-1]["target"][0] = 3.0
        write(self.folder / "views.json", self.views)
        self.assertIn("清单不符", self.inspect()[0]["issues"][0])
        write(self.folder / "render-all.json", self.shots)
        self.assertIn("登记方向", self.inspect()[0]["issues"][0])

    def test_bad_image_and_mismatched_inventory(self):
        path = self.folder / "Offset.png"
        Image.new("L", (32, 9)).save(path)
        self.assertIn("dimensions", self.inspect()[0]["issues"][0])
        path.unlink()
        self.assertIn("PNG", self.inspect()[0]["issues"][0])
        write(self.folder / "assignment.json", dict(self.ticket, id="other"))
        self.assertIn("工单", self.inspect()[0]["issues"][0])

    def test_geometry_and_shop_flags_do_not_hide_delivered_views(self):
        self.coverage["combined"]["Main"]["misses"] = 1
        write(self.folder / "coverage.json", self.coverage)
        write(self.folder / "shop_checks.json", dict(total=1, blocked=1, windows=[
            dict(hits=6, tested=9, blocked=True)]))
        report, rows = self.inspect()
        self.assertEqual((report["status"], report["missed"], report["blocked"]), ("error", 1, 1))
        self.assertEqual(len(report["issues"]), 2)
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[1]["combined"]["misses"], 1)

    def test_invalid_metrics(self):
        with self.assertRaises(ValueError):
            first.check_shops(dict(total=1, blocked=0, windows=[dict(hits=9, tested=9, blocked=True)]))
        self.coverage["combined"]["Main"]["tested"] = 1
        with self.assertRaises(ValueError):
            first.check_coverage(self.coverage, "Main", [])

    def test_depth_replay_is_supplemental_and_must_match_every_camera(self):
        self.coverage["combined"]["Main"]["misses"] = 2
        coverage_file = self.folder / "coverage.json"
        write(coverage_file, self.coverage)
        os.utime(coverage_file, (1000, 1000))
        replay = {k: dict(**v, within_220m={}, positions=[]) for k, v in self.coverage["combined"].items()}
        replay["Main"].update(within_220m={"road": 1, "open": 1}, positions=[[1, 2, -2.60]])
        path = self.folder / "depth_audit.json"
        write(path, replay)
        report, rows = self.inspect()
        self.assertEqual((report["status"], report["missed"], len(rows)), ("error", 2, 3))
        self.assertEqual((report["depth_audit"]["hits"], report["depth_audit"]["open"]), (1, 1))
        os.utime(path, (1000, 1000))
        self.assertNotIn("depth_audit", self.inspect()[0])
        for key, field, value in (("Offset", "tested", 31), ("Main", "misses", 3),
                                  ("Main", "within_220m", {"road": 1}), ("Main", "positions", [])):
            entry = replay[key]
            prior, entry[field] = entry[field], value
            write(path, replay)
            report, rows = self.inspect()
            self.assertNotIn("depth_audit", report)
            self.assertEqual(len(rows), 3)
            entry[field] = prior


if __name__ == "__main__":
    unittest.main()
