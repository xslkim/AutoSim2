"""No real claims or releases. Exercise BJ07 overlay and cover check with a small scene."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import beijing_bj07 as b
from beijing_road_cover import audit


class RevisionTest(unittest.TestCase):
    def test_roster(self):
        work = b.tickets()
        self.assertEqual(len(work), 14)
        self.assertNotIn("chaoyang-joy", work)
        self.assertEqual([sum(t["agent"] == a for t in work.values()) for a in (2,3,4)], [5,4,5])
        self.assertTrue(all(t["code_dir"] == "districts/bj07/"+k for k,t in work.items()))

    def test_claims(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp).resolve()
            with patch.object(b, "CLAIMS", base/"roles"), patch.object(b.claims, "CLAIMS", base/"roles"), \
                 patch.object(b, "BASE", base/"version"):
                token=b.claims.claim(2)
                t=b.tickets()["shangdi-info"]
                b.writable(t,token)
                with self.assertRaises(ValueError):
                    b.writable(b.tickets()["fengke"],token)
                (b.BASE/t["id"]).mkdir(parents=True)
                (b.BASE/t["id"]/"ready.md").write_text("done")
                with self.assertRaises(ValueError):
                    b.writable(t,token)

    def test_occlusion(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"core"
            p.mkdir()
            data=dict(materials=[dict(name="AsphaltMain",kind="asphalt"),dict(name="LotApron",kind="concrete")],
                      batches=[dict(name="test_road",file="a.npz")])
            (p/"section.json").write_text(json.dumps(data))
            for height, expected in ((.145,50),(-.01,0)):
                ground=np.array([[0.,0,0],[10.,0,0],[10.,2,0],[0,2,0]])
                np.savez(p/"a.npz",verts=np.vstack((ground,ground+[5,0,height])),
                         loops=np.arange(8),loop_starts=[0,4],loop_totals=[4,4],mat_indices=[0,1])
                self.assertEqual(audit(p.parent)["percent"],expected)


if __name__=="__main__":
    unittest.main()
