"""Small offline checks for allocation and handoff rules. Does not run UE."""
import copy
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

import beijing_dispatch as d


class DispatchTest(unittest.TestCase):
    def setUp(self):
        self.cfg = d.read(d.CONFIG)
        self.cells, self.ids, self.cbd = d.inventory(self.cfg, False)
        self.owners = d.jobs(self.cfg, self.ids)

    def test_reference_bounds(self):
        self.assertEqual((len(self.ids), self.cbd, len(self.cells)), (96, 35, 48))
        self.assertEqual(sum(d.inside(c, self.cfg) for c in self.cells), 47)
        self.assertEqual(d.tile(39.79245, 116.50573, self.cfg)[0], (4, -14))
        self.assertFalse(d.inside((-14, 15), self.cfg))
        self.assertEqual(d.stations(self.cells[-13, 7]), 3)
        self.assertEqual(d.stations(self.cells[-13, 8]), 2)
        self.assertEqual(d.stations(self.cells[3, 0]), 1)

    def test_no_double_assign(self):
        self.cfg["jobs"].append(dict(self.cfg["jobs"][0], id="intruder"))
        with self.assertRaises(ValueError):
            d.jobs(self.cfg, self.ids)

    def test_seam(self):
        one = dict(cell=[-13, 7], id="zgc", base="a"*40,
                   boundary=[dict(edge="north", id="way1", enu_m=[-12100, 8000, 0])])
        two = dict(cell=[-13, 8], id="zgc-n", base="a"*40,
                   boundary=[dict(edge="south", id="way1", enu_m=[-12100, 8000, .01])])
        with redirect_stdout(StringIO()):
            d.check_seam(one, two, self.owners)
            d.check_seam(two, one, self.owners)
        for bad in (dict(enu_m=[-12100, 8000, .04]), dict(id="way2"), dict(enu_m=[-12100.1, 8000, 0])):
            other = copy.deepcopy(two)
            other["boundary"][0].update(bad)
            with self.assertRaises(ValueError):
                d.check_seam(one, other, self.owners)

    def test_handoff(self):
        t = d.order(self.owners[-13, 7], self.cfg, self.ids)
        with tempfile.TemporaryDirectory() as tmp, patch.object(d, "ROOT", Path(tmp)):
            def git(*args):
                return subprocess.check_output(["git", "-c", "user.name=Test", "-c",
                    "user.email=test@example.invalid", "-c", "commit.gpgsign=false", *args],
                    cwd=tmp, stderr=subprocess.STDOUT).decode().strip()

            git("init", "-q", "-b", t["branch"])
            git("commit", "--allow-empty", "-qm", "base")
            base = git("rev-parse", "HEAD")
            p = Path(tmp)/t["code_dir"]
            p.mkdir(parents=True)
            for f in ("build.py", "report.md"):
                (p/f).write_text("# Fixture\n", "utf8")
            packet = dict(t, base=base, status="preview", minutes=12, references=[t["focus"]], boundary=[])
            (p/"handoff.json").write_text(d.json.dumps(packet), "utf8")
            git("add", ".")
            git("commit", "-qm", "packet")
            with redirect_stdout(StringIO()):
                d.verify_handoff(t, base)
            (Path(tmp)/"global.py").write_text("# wrong scope", "utf8")
            git("add", "global.py")
            git("commit", "-qm", "global change")
            with self.assertRaises(ValueError):
                d.verify_handoff(t, base)


if __name__ == "__main__":
    unittest.main()
