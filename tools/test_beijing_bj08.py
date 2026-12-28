"""BJ08 planning and continuity checks, using only temporary claims and synthetic surfaces."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import shapely as sh

import beijing_bj08 as b


class ExtensionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.work = b.tickets()
        cls.by_code = {t["code"]: t for t in cls.work.values()}

    def test_assignments(self):
        expected = {2: "H02 H06 H04 H01", 3: "C13 C14 C09", 4: "F01 F06 F03 F04"}
        for role, codes in expected.items():
            self.assertEqual([k for k, t in self.by_code.items() if t["agent"] == role], codes.split())
        self.assertEqual({k for k, t in self.by_code.items() if t["new_cell"]}, {"H06", "C14", "F06"})
        prior = b.prev.tickets()
        for job, ticket in self.work.items():
            self.assertEqual(ticket["code_dir"], "districts/bj08/" + job)
            self.assertEqual(len(b.folders(ticket)), 1 if ticket["new_cell"] else 3)
            if ticket["new_cell"]:
                self.assertEqual(ticket["reference_views"], [])
                self.assertEqual([v["id"] for v in ticket["diagnostics"]], ["Main", "Offset", "Route_03"])
            else:
                for key in ("reference_views", "cell", "bounds_xy_m"):
                    self.assertEqual(ticket[key], prior[job][key])
                self.assertTrue(all(v["id"].startswith("Route_") for v in ticket["diagnostics"]))

    def test_edges(self):
        seams = b.read(b.CONFIG)["seams"]
        self.assertEqual(sum(len(s["lanes"]) for s in seams), 11)
        for s in seams:
            a, bside = (self.by_code[s[k]] for k in ("a", "b"))
            self.assertEqual(a["agent"], bside["agent"])
            axis = int(s["axis"] == "y")
            self.assertEqual(a["bounds_xy_m"][2+axis], s["at"])
            self.assertEqual(bside["bounds_xy_m"][axis], s["at"])
            for t in (a, bside):
                square = sh.box(*t["bounds_xy_m"])
                hits = b.probe(t, square, {})
                self.assertFalse(any(r["miss"] for r in hits.values()))
                gap = b.probe(t, square.buffer(-.015), {})
                for lane, *_ in s["lanes"]:
                    self.assertEqual(hits[lane]["tested"], 40)
                    self.assertEqual(gap[lane]["miss"], 5)

    def test_walk(self):
        t = self.by_code["H04"]
        pts = np.linspace([-18082., 1655., .15], [-18055., 1655., 6.69], 40)
        b.check_walk(t, pts.tolist())
        for broken in (pts[:20], pts[::39], pts + [18082, 0, 0], pts + [np.nan, 0, 0]):
            with self.assertRaises(ValueError):
                b.check_walk(t, broken.tolist())

    def test_freeze_and_ownership(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp).resolve()
            with patch.object(b, "CLAIMS", folder/"claims"), patch.object(b.claims, "CLAIMS", folder/"claims"), \
                    patch.object(b, "BASE", folder/"input"):
                token = b.claims.claim(2)
                t = self.by_code["H06"]
                b.writable(t, token)
                with self.assertRaises(ValueError):
                    b.claims.claim(2)
                with self.assertRaises(ValueError):
                    b.writable(self.by_code["F06"], token)
                dest = b.BASE/t["id"]
                dest.mkdir(parents=True)
                (dest/"ready.md").write_text("ready")
                with self.assertRaises(ValueError):
                    b.writable(t, token)


if __name__ == "__main__":
    unittest.main()
