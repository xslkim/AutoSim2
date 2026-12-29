"""No production writes, Blender, GPU locks or role claims."""
import unittest
from unittest.mock import patch

import beijing_bj10_join as joint


class Bj10Join(unittest.TestCase):
    def test_sources(self):
        jobs = [job for group in joint.GROUPS.values() for job in group]
        self.assertEqual(len(set(jobs)),12)
        self.assertNotIn("joy-pilot",jobs)
        for job in jobs:
            expected = ("bj07" if job == "nanyuan-heyi" else
                        "bj09" if job in {"shangdi-info","taiyanggong"} else "bj10")
            self.assertEqual(joint.source(job),joint.SRC/expected/job)
            self.assertEqual(joint.package(job),joint.SRC/(expected+"-final")/job)

    def test_walk_callback_restores_bj09(self):
        old = joint.previous
        original = (old.DEST,old.package,old.check,old.read,old.walk,old.turn_path)
        plan = dict(directions=[],routes=[],special={},walk=[(1,2,3)])
        records = []

        def get(path):
            return plan if path.name=="plan.json" else {}

        def walk(scene, graph):
            self.assertEqual(old.read(None),plan["walk"])
            return graph

        def render(group):
            self.assertEqual(old.DEST,joint.DEST)
            self.assertEqual(old.package("fushi-brt"),joint.package("fushi-brt"))
            old.check(None,"traffic",[])
            self.assertEqual(old.walk(None,"traffic"),"traffic")
            old.check(None,"fixed",[])

        with patch.multiple(old,run=render,walk=walk), patch.multiple(
                joint,read=get,save=lambda p,d:records.append(d),check=lambda *_:[]):
            joint.run("fushi")
        self.assertEqual(records[0]["static_walk"],"fixed")
        self.assertEqual((old.DEST,old.package,old.check,old.read,old.walk,old.turn_path),original)

    def test_local_routes(self):
        if not all((joint.source(j)/"assignment.json").is_file()
                   for jobs in joint.GROUPS.values() for j in jobs):
            self.skipTest("Local handoffs unavailable")
        plans = [joint.plan(g) for g in joint.GROUPS]
        self.assertEqual([sum(len(p[k]) for p in plans)
                          for k in ("directions","routes","special","views")],[19,14,3,8])
        self.assertEqual(len(joint.turn_path()),597)
        routes = joint.special_paths("nanyuan")
        self.assertEqual(routes["ny-e-axis"][-1],[-5174.8,-10000])
        for a,b in zip(routes["ny-e-axis"], routes["ny-e-lane"]):
            self.assertAlmostEqual(a[0]-b[0],1.3)
            self.assertEqual(a[1],b[1])
