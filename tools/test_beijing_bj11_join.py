"""BJ11 planning tests use synthetic handoffs and never start a renderer or claim a role."""
from types import SimpleNamespace
import sys
import unittest
from unittest.mock import patch

import beijing_bj11 as b
import beijing_bj11_join as j


class Joint(unittest.TestCase):
    def test_owners(self):
        jobs = [job for cells in j.GROUPS.values() for job in cells]
        self.assertEqual(len(set(jobs)),len(jobs))
        self.assertEqual(set(jobs)-set(j.LEGACY),set(b.tickets())-{"joy-pilot"})
        for job in jobs:
            tag = j.LEGACY.get(job,"bj11")
            self.assertEqual(j.source(job),j.SRC/tag/job)
            self.assertEqual(j.package(job),j.SRC/(tag+"-final")/job)

    def test_inventory(self):
        tasks = b.tickets()
        def handoff(p):
            if p.name=="walk.json":
                return [[0,0,.15],[0,1,.3]]
            if p.name=="section.json":
                return {"materials":[]}
            return tasks.get(p.parent.name,{"paths":[[],[]] if p.parent.name=="nanyuan-north" else []})
        with patch.object(j,"read",handoff), patch.object(j.prior,"read",handoff), \
                patch("beijing_bj10_clearance._paths",return_value={}):
            plans = {g:j.plan(g) for g in j.GROUPS}
        ids = [k for p in plans.values() for k in p["directions"]]
        self.assertEqual((len(ids),len(set(ids))),(29,29))
        self.assertEqual(sum(len(p["routes"]) for p in plans.values()),18)
        self.assertEqual(sum(len(p["views"]) for p in plans.values()),11)
        self.assertEqual(len(plans["waihuan"]["turn"]),597)
        self.assertIn(["info-n-sb",[-13504.829,15000.],156.66,13.6,0],plans["shangdi"]["seams"])
        self.assertIn(["fs-west",[-18000.,1622.84],294.66,16.,0],plans["fushi"]["seams"])

    def test_frozen_probe_callbacks(self):
        old = j.prior.previous
        spec = dict(directions=["xg-nb"], routes=[],special={},seams=[["xg-nb",[-8285.976,-11000.],353.82,13.,0]],
                    wanda_proposal=True)
        def read(p):
            return spec if p.name=="plan.json" else {}
        calls=[]
        renderer = SimpleNamespace(load_section=lambda _,p,*args,**kwargs:calls.append(p))
        def run(group):
            self.assertEqual(old.GROUPS[group],("xingong","xingong-south"))
            self.assertEqual(old.probes(old.GROUPS[group]),spec["seams"])
            self.assertEqual(old.DEST,j.DEST)
            for job in old.GROUPS[group]:
                renderer.load_section(None,old.package(job)/"core",True)
            old.check(None,"traffic",[("xg-nb",None,True)])
            old.check(None,"fixed",[("xg-nb",None,True)])
        original = (old.DEST,old.package,old.probes,old.GROUPS)
        with patch.dict(sys.modules,beijing_pack_preview=renderer), patch.object(old,"run",run), \
                patch.object(j,"read",read), patch.multiple(j.prior,read=read,save=lambda *_:None,check=lambda *_:[]):
            j.run("xingong")
        self.assertEqual(calls,[j.package("xingong")/"core",j.DEST/"xingong/wanda",j.package("xingong-south")/"core"])
        self.assertEqual(original,(old.DEST,old.package,old.probes,old.GROUPS))

    def test_fushi_walk_with_extra_join(self):
        old=j.prior.previous
        seams=j.probes(j.GROUPS["fushi"])
        names=[s[0] for s in seams]
        self.assertEqual(names,["fs-east","fs-west"])
        spec=dict(directions=names, routes=[],special={},seams=seams,walk=[[0,0,.1],[0,1,.3]])
        results=[]
        def read(path):
            return spec if path.name=="plan.json" else {}
        def walk(scene,graph):
            self.assertEqual(old.read(None),spec["walk"])
            return graph
        def render(group):
            self.assertEqual(old.GROUPS[group],("fushi-brt","tiancun"))
            self.assertEqual(old.package("fushi-brt"),j.SRC/"bj10-final"/"fushi-brt")
            lines=[(key,None,True) for key,*_ in old.probes(old.GROUPS[group])]
            old.check(None,"traffic",lines)
            self.assertEqual(old.walk(None,None),"traffic")
            old.check(None,"fixed",lines)
        with patch.object(j,"read",read),patch.multiple(old,run=render,walk=walk), \
                patch.multiple(j.prior,read=read,save=lambda p,d:results.append(d),check=lambda *_:[]):
            j.run("fushi")
        self.assertEqual(results[0]["static_walk"],"fixed")
