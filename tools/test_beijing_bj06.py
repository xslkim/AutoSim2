"""Offline dispatch checks, no real claims or production outputs."""
import csv
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import beijing_bj06 as b
import beijing_pack as pack


class TestBJ06(unittest.TestCase):
    def test_roster_and_frames(self):
        work=b.tickets()
        self.assertEqual([sum(t["agent"]==role for t in work.values()) for role in (2,3,4)],[5,5,5])
        self.assertEqual([t["code"] for t in work.values() if t.get("survey")],["C10"])
        self.assertEqual(len(set(tuple(t["cell"]) for t in work.values())),15)
        for job,t in work.items():
            self.assertEqual(t["branch"],"main")
            for v,r in zip(pack.reference_cameras(t,2.5,match_frame=True),t["reference_views"]):
                self.assertTrue(b.review.check_camera(v,r,2.5).is_file())

    def test_build_and_claim(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp).resolve()
            target=root/"outputs/beijing_local/versions/bj06"
            ticket=b.tickets()["nanyuan-brt"]
            ref=list(pack.reference_cameras(ticket,2.5,match_frame=True))
            def make(ir,scope):
                scope.box((0,0,-.1),(25.,35.,.2),ir.mat("test","#555753"))
            job=ticket["id"]
            with patch.object(b.claim,"CLAIMS",root/"claims"),patch.object(b,"BASE",target):
                token=b.claim.claim(4)
                with self.assertRaises(ValueError):
                    b.validate_owner(b.tickets()["shangdi-five"],token)
                with self.assertRaises(ValueError):
                    b.validate_owner(b.tickets()["chaoyang-joy"],b.claim.claim(3))
                with patch.dict(os.environ,BJ06_JOB=job,BJ06_TOKEN=token),\
                     patch.object(b.d,"ROOT",root),patch.object(pack,"reference_cameras",return_value=ref),\
                     patch.object(pack,"_current_branch",return_value="main"),\
                     patch.object(sys,"argv",["build.py","--local-review","--review-set","bj06"]):
                    pack.assemble(job,{"road":make},[
                        dict(id="Main",eye=(0,0,2.5),target=(0,20,2.5),hfov=86),
                        dict(id="Offset",eye=(5,0,2.5),target=(0,20,2.5),hfov=86)],
                        origin=(-5164.,-10587.,0.),context=make,match_reference_frame=True)
                src=target/job
                self.assertEqual(b.d.read(src/"assignment.json"),ticket)
                self.assertEqual([],b.checks.check(src)["issues"])
                (src/"ready.md").write_text("sample","utf8")
                self.assertTrue(b.q.digest(src,b.q.files(src)))
                with self.assertRaises(ValueError):
                    b.validate_owner(ticket,token)
                with self.assertRaises(ValueError):
                    b.finish(b.tickets(),4,token)

    def test_bd004_depends_on_previous_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            parent=Path(tmp)
            for i in range(1,5):
                folder=parent/f"BD_{i:03d}"
                folder.mkdir()
                rows=b.captures.table(b.captures.NEXT_TEMPLATE if i==4 else b.captures.TEMPLATE)
                if i<4:
                    for row in rows:
                        row.update(status="missing",note="test")
                with (folder/"manifest.csv").open("w",encoding="utf8",newline="") as f:
                    writer=csv.DictWriter(f,fieldnames=b.captures.FIELDS)
                    writer.writeheader()
                    writer.writerows(rows)
            self.assertEqual(0,b.captures.check(folder,partial=True)["ready"])
            with self.assertRaises(ValueError):
                b.captures.check(folder)
            (parent/"BD_003"/"manifest.csv").write_bytes(b.captures.TEMPLATE.read_bytes())
            with self.assertRaises(ValueError):
                b.captures.check(folder,partial=True)


if __name__=="__main__":
    unittest.main()
