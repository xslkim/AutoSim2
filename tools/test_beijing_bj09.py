"""BJ09 handoff tests without production role claims or writes to the model tree."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import shapely as sh

import beijing_bj09 as b


class Handoff(unittest.TestCase):
    def test_frozen_cameras_and_jobs(self):
        older=b.old.tickets()
        tasks=b.tickets()
        self.assertEqual(set(tasks),set(older))
        self.assertEqual([sum(t["agent"]==x for t in tasks.values()) for x in (2,3,4)],[4,3,4])
        self.assertEqual(sum(len(t["audit_views"]) for t in tasks.values()),8)
        for j,t in tasks.items():
            self.assertEqual(b.folders(t)[1:],b.old.folders(older[j]))
            self.assertEqual(t["diagnostics"],older[j]["diagnostics"]+t["audit_views"])
            self.assertEqual(t["reference_views"],older[j]["reference_views"])
            self.assertEqual(t["code_dir"],"districts/bj09/"+j)

    def test_two_strips(self):
        road=sh.union_all([sh.box(x,13999,z,14001) for x,z in
                           [(-13064.487,-13049.571),(-13041.195,-13026.372)]])
        for t in ({"code":"H01"},{"code":"H02"}):
            self.assertEqual(len(b.profile(t,road)),2)
            with self.assertRaises(ValueError):
                b.profile(t,road.envelope)

    def test_claims_and_prompts(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp).resolve()
            with patch.object(b,"CLAIMS",base/"roles"), patch.object(b.claims,"CLAIMS",base/"roles"), \
                    patch.object(b,"BASE",base/"models"), patch.object(b,"OUT",base/"cards"):
                b.prompts()
                self.assertEqual((b.OUT/"prompts.html").read_text("utf8").count("<textarea"),5)
                token=b.claims.claim(4)
                work=b.tickets()
                b.writable(work["fengke"],token)
                with self.assertRaises(ValueError):
                    b.writable(work["jinchan"],token)
                (b.BASE/"fengke").mkdir(parents=True)
                (b.BASE/"fengke/ready.md").write_text("done")
                with self.assertRaises(ValueError):
                    b.writable(work["fengke"],token)


if __name__=="__main__":
    unittest.main()
