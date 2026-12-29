"""Local checks use disposable claims, geometry and a simulated GPU queue."""
from contextlib import redirect_stdout
from io import StringIO
import os
from pathlib import Path
import sys
import tempfile
from time import monotonic
import unittest
from unittest.mock import patch

import beijing_bj11 as b
import beijing_bj11_pages as pages
import beijing_bj11_watch as watch
import beijing_pack as pack


class Dispatch(unittest.TestCase):
    def setUp(self):
        self.tmp=Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.work=b.tickets()
        self.enterContext(patch.object(b,"BASE",self.tmp/"outputs/beijing_local/versions/bj11"))
        self.enterContext(patch.object(b,"OUT",self.tmp/"page"))
        self.enterContext(patch.object(b,"CLAIMS",self.tmp/"claims"))
        self.enterContext(patch.object(b.claims,"CLAIMS",b.CLAIMS))

    def test_tickets_and_defer(self):
        self.assertEqual(len({tuple(t["cell"]) for t in self.work.values()}),15)
        for i,expected in enumerate(("H06 H02 H03 H01 H05","C10 C09 C15 C13 C14","F04 F03 F01 F05 F07"),2):
            group=b.pending(self.work,i)
            self.assertEqual([self.work[j]["code"] for j in group],expected.split())
            p=b.BASE/group[0]
            p.mkdir(parents=True)
            (p/"deferred.md").write_text("try again")
            self.assertEqual(b.pending(self.work,i),group[1:]+group[:1])
        if all((b.before(t)/"views.json").exists() for t in self.work.values() if t["baseline"]):
            self.assertEqual(sum(len(b.expected_views(t)) for t in self.work.values()),86)
        for t in self.work.values():
            self.assertEqual(t["code_dir"],"districts/bj11/"+t["id"])
            if t["code"] in b.NEW:
                self.assertEqual([c["id"] for c in b.expected_views(t)][:2],["Main","Offset"])

    def test_prompts_and_batches(self):
        pages.prompts()
        self.assertEqual((b.OUT/"prompts.html").read_text("utf8").count("<textarea"),5)
        for n in range(1,6):
            body=(b.OUT/f"Agent{n}.txt").read_text("utf-8-sig")
            self.assertIn(f"claim {n}",body)
            self.assertIn(f"finish {n} TOKEN",body)
            for j in b.pending(self.work,n):
                self.assertIn(j,body)
        shots=set()
        for batch in b.BATCHES:
            self.assertIn(batch,body)
            rows=b.prev.photos.table(b.prev.photos.TEMPLATES[batch])
            self.assertEqual(len(rows),16)
            for left,right in zip(rows[::2],rows[1::2]):
                self.assertEqual(left["shot"][:-2]+"-R",right["shot"])
                self.assertEqual(left["job"],right["job"])
                shots.update((left["shot"],right["shot"]))
        self.assertEqual(len(shots),48)

    def test_local_claim_build_release(self):
        tmp=self.tmp
        self.enterContext(patch.object(b,"ROOT",tmp))
        self.enterContext(patch.object(pack.dispatch,"ROOT",tmp))
        self.enterContext(patch.object(pack,"_current_branch",return_value="main"))
        self.enterContext(patch.object(sys,"argv",[]))
        self.enterContext(patch.object(sys,"path",sys.path.copy()))
        self.enterContext(patch.dict(os.environ))
        t=self.work["taiyanggong-north"]
        token=b.claims.claim(3)
        with self.assertRaises(ValueError):
            b.claims.claim(3)
        with self.assertRaises(ValueError):
            b.writable(self.work["shangdi-five"],token)
        source=tmp/t["code_dir"]
        source.mkdir(parents=True)
        (source/"model.py").write_text("""
def build_road(ir, root):
    root.box((-1200,7100,-.1),(400,200,.2),ir.mat('pavement','#555555','asphalt'))
def build_blocks(ir, root):
    root.box((-1300,7205,4),(8,8,8),ir.mat('wall','#aa9988'))
build_context=build_greenery=build_traffic=build_blocks
""","utf8")
        with redirect_stdout(StringIO()):
            b.build(t,token)
            p=b.BASE/t["id"]
            with self.assertRaises(FileNotFoundError):
                b.release(t,token)
            (p/"review.md").write_text("test","utf8")
            b.release(t,token)
            with self.assertRaises(ValueError):
                b.build(t,token)
            with self.assertRaises(ValueError):
                b.finish(self.work,3,token)
            (b.BASE/"agent3-report.md").write_text("test","utf8")
            b.finish({t["id"]:t},3,token)
            self.assertEqual(b.claims.state(3),"done")

    def test_busy_and_independent_retry(self):
        job="jinchan"
        p=b.BASE/job
        p.mkdir(parents=True)
        (p/"ready.md").touch()
        state=dict(jobs={},groups={})
        self.enterContext(patch.object(watch,"STOP",self.tmp/"STOP"))
        self.enterContext(patch.object(watch,"save"))
        self.enterContext(patch.object(watch,"sleep"))
        self.enterContext(patch.object(watch.traceback,"print_exc"))
        self.enterContext(patch.object(watch.join,"GROUPS",{job:(job,)}))
        r=self.enterContext(patch.object(watch,"render",side_effect=[b.QueueBusy(),b.QueueBusy(),ValueError(),[]]))
        j=self.enterContext(patch.object(watch,"joint",side_effect=[ValueError(),[]]))
        watch.dispatch({job:self.work[job]},state,monotonic()+2)
        self.assertEqual((r.call_count,j.call_count),(4,2))
        self.assertFalse(state["errors"])
        self.assertEqual(state["groups"][job],"已出图，待目视")

    def test_lock_and_progress(self):
        b.OUT.mkdir()
        self.enterContext(patch.object(watch,"STATE",b.OUT/"progress.json"))
        self.enterContext(patch.object(watch.pages,"dashboard"))
        with watch.single_observer():
            with self.assertRaises(OSError):
                with watch.single_observer():
                    pass
        watch.save({},dict(),"test")
        self.assertEqual(b.read(watch.STATE)["status"],"test")
