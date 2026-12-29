"""Exercise BJ10 without touching real claims, renders or models."""
from contextlib import redirect_stdout
from io import StringIO
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import beijing_bj10 as b
import beijing_pack as pack


class Handoff(unittest.TestCase):
    def test_jobs(self):
        work, original = b.tickets(), b.prev.tickets()
        self.assertEqual([sum(t["agent"]==x for t in work.values()) for x in (2,3,4)],[3,3,4])
        self.assertEqual(len({tuple(t["cell"]) for t in work.values()}),len(work))
        for job,t in work.items():
            self.assertEqual(t["code_dir"],"districts/bj10/"+job)
            if job == b.PILOT:
                self.assertFalse(t["reference_views"])
                self.assertEqual(t["cell"],[4,1])
                self.assertEqual(len(b.folders(t)),1)
                self.assertIn("chaoyang-joy",b.prev.ref_jobs(t))
            else:
                self.assertEqual(b.folders(t)[1:],b.prev.folders(original[job]))
                self.assertEqual(t["reference_views"],original[job]["reference_views"])
                self.assertEqual(t["seams"],original[job]["seams"])
                if t["new_cell"]:
                    cams = original[job]["diagnostics"]
                    self.assertEqual(t["diagnostics"][:len(cams)],cams)

    def test_prompts_and_template(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(b,"OUT",Path(tmp)):
            b.prompts()
            self.assertEqual((b.OUT/"prompts.html").read_text("utf8").count("<textarea"),5)
            for i in range(1,6):
                body=(b.OUT/f"Agent{i}.txt").read_text("utf-8-sig")
                self.assertIn(f"claim {i}",body)
                self.assertIn(f"finish {i} TOKEN",body)
                for j,t in b.tickets().items():
                    if t["agent"]==i:
                        self.assertIn(j,body)
        rows=b.photos.table(b.photos.TEMPLATES[b.BATCH.name])
        self.assertEqual(len(set(r["shot"] for r in rows)),16)
        for a,z in zip(rows[::2],rows[1::2]):
            self.assertEqual(a["shot"][:-2]+"-R",z["shot"])
            self.assertEqual(a["job"],z["job"])

    def test_local_claim_assembly_and_freeze(self):
        tmp=Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.enterContext(patch.object(b,"ROOT",tmp))
        self.enterContext(patch.object(b,"BASE",tmp/"outputs/beijing_local/versions/bj10"))
        self.enterContext(patch.object(b,"CLAIMS",tmp/"claims"))
        self.enterContext(patch.object(b.claims,"CLAIMS",b.CLAIMS))
        self.enterContext(patch.object(pack.dispatch,"ROOT",tmp))
        self.enterContext(patch.object(pack,"_current_branch",return_value="main"))
        self.enterContext(patch.object(sys,"argv",[]))
        self.enterContext(patch.object(sys,"path",sys.path.copy()))
        self.enterContext(patch.dict(os.environ))
        work=b.tickets()
        t=work[b.PILOT]
        token=b.claims.claim(3)
        with self.assertRaises(ValueError):
            b.claims.claim(3)
        with self.assertRaises(ValueError):
            b.writable(work["shangdi-five"],token)
        source=tmp/t["code_dir"]
        source.mkdir(parents=True)
        (source/"model.py").write_text("""
def build_road(ir, root):
    root.box((4700,1280,-.1),(90,12,.2),ir.mat('pavement','#555555','asphalt'))
def build_blocks(ir, root):
    root.box((4750,1320,4),(8,8,8),ir.mat('wall','#aa9988'))
build_context=build_greenery=build_traffic=build_blocks
""","utf8")
        with redirect_stdout(StringIO()):
            b.build(t,token)
            p=b.BASE/b.PILOT
            (p/"review.md").write_text("test","utf8")
            with self.assertRaises(FileNotFoundError):
                b.release(t,token)
            (p/"survey.md").write_text("test","utf8")
            b.release(t,token)
            with self.assertRaises(ValueError):
                b.build(t,token)
            b.finish({b.PILOT:t},3,token)
            self.assertEqual(b.claims.state(3),"done")
