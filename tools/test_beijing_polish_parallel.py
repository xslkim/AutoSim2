"""Offline checks for isolated landmark projection and capture handoff."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from types import SimpleNamespace

import numpy as np
from PIL import Image
import beijing_polish_parallel as m


class Workflow(unittest.TestCase):
    def test_role_assignments(self):
        for owner,job in m.ASSIGNMENTS.items():
            m.check_owner(owner,job)
            m.check_owner(1,job)
            self.assertEqual(m.entry_file(job),'model.py' if owner==2 else 'landmark.py')
            for other in range(2,8):
                if other!=owner:
                    with self.assertRaises(ValueError):
                        m.check_owner(other,job)

    @unittest.skipUnless(all((m.VERSION/j).exists() for j in m.ASSIGNMENTS.values()),'BJ13 local packages required')
    def test_replay_for_returning_roles(self):
        import subprocess,sys
        for agent in (2,3,4):
            job=m.ASSIGNMENTS[agent]
            script = f"""import sys
sys.path.insert(0,'tools')
import beijing_polish_parallel as p
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
with TemporaryDirectory(dir=p.TASK/'agent1') as td:
    p.TASK=Path(td)
    job={job!r}
    src=p.ROOT/'districts/bj13'/job/p.entry_file(job)
    dst=p.TASK/'agent{agent}'/job/'overlay'/src.name
    dst.parent.mkdir(parents=True)
    dst.write_bytes(src.read_bytes())
    result=p.probe(SimpleNamespace(job=job,agent={agent},revision='replay',extra=False,baseline=False))
    assert result['models']['before']['sha256']==result['models']['after']['sha256']
    rec=p.read(dst.parent.parent/'probes/replay/checks.json')
    for name in rec['views']:
        assert rec['images']['before-'+name+'.png']==rec['images']['after-'+name+'.png']
"""
            subprocess.run([sys.executable,'-B','-X','utf8','-W','error','-c',script],cwd=m.ROOT,check=True)

    def test_depth_degenerate_and_behind(self):
        xyz=np.array([[-2,4,-2],[2,4,-2],[0,4,2],[-1,2,-1],[1,2,-1],[0,2,1],[0,-4,1]],float)
        idx=np.array([[3,4,5],[0,1,2],[0,0,0],[0,1,6]])
        rgb=np.array([[210,10,20],[0,90,60],[90,80,255],[10,0,0]],'uint8')
        cam=dict(frame_wh=[80,60],hfov=90,eye=[0,0,0],target=[0,5,0])
        for order in (slice(None),slice(None,None,-1)):
            pixels=m.projection((xyz,idx[order],rgb[order]),cam)
            self.assertEqual(pixels[30,40].tolist(),[210,10,20])
            self.assertEqual(pixels[0,0].tolist(),[226,232,235])

    def test_template_and_reuse(self):
        template=m.DOC/'agent6.csv'
        with TemporaryDirectory() as td:
            root=Path(td)
            manifest=root/'manifest.csv'
            manifest.write_bytes(template.read_bytes())
            self.assertEqual(m.capture_check(root,template)['issues'],[])
            self.assertEqual(len(m.capture_check(root,template,True)['issues']),6)
            fields,rows=m.rows(manifest)
            for r in rows:
                r.update(status='missing',note='fixture')
            rows[0].update(status='reuse',source='SD_03_facade')
            import csv
            def write():
                with manifest.open('w',encoding='utf8',newline='') as stream:
                    table=csv.DictWriter(stream,fields)
                    table.writeheader()
                    table.writerows(rows)
            write()
            self.assertEqual(m.capture_check(root,template,True)['issues'],[])
            for i,r in enumerate(rows[:2]):
                r.update(status='ok',source='fixture',file=r['shot']+'.png',locator='test',
                         usage='fixture',direction='N',evidence='test',capture_date='2023-01',
                         group='g',position='v'+str(i),panoid='fixture'+str(i),anchor1='a',anchor2='b')
                Image.new('RGB',(17,19),(i,1,2)).save(root/r['file'])
            write()
            self.assertFalse(m.capture_check(root,template,True)['issues'])
            (root/rows[1]['file']).write_bytes((root/rows[0]['file']).read_bytes())
            rows[1].update(panoid=rows[0]['panoid'],anchor1='x',file='../leak.png')
            write()
            errors=' '.join(m.capture_check(root,template,True)['issues'])
            for token in ('duplicate pixels','repeat station','common anchors','unexpected path'):
                self.assertIn(token,errors)

    @unittest.skipUnless((m.VERSION/'shangdi-five').exists(),'local package required')
    def test_isolated_h02_replay_and_candidate(self):
        job='shangdi-five'
        with TemporaryDirectory(dir=m.TASK/'agent1') as td,patch.object(m,'TASK',Path(td)):
            base=Path(td)/'agent7'/job
            overlay=base/'overlay/landmark.py'
            overlay.parent.mkdir(parents=True)
            # Simulate a candidate in a temporary isolated workspace. No project writes.
            overlay.write_bytes((m.ROOT/'districts/bj13'/job/'landmark.py').read_bytes())
            diagnostic=dict(id='Test_Side',eye=[-13134,14341,2.1],target=[-13126,14371,5.2],
                            hfov=75,frame_wh=[360,240])
            (base/'diagnostic.json').write_text(json.dumps([diagnostic]),'utf8')
            opts=SimpleNamespace(agent=7,job=job,extra=True,baseline=False,revision='trial')
            replay=m.probe(opts)
            self.assertEqual(replay['views'],9)
            self.assertEqual(replay['models']['before']['vertices'],68855)
            rec=json.loads((base/'probes/trial/checks.json').read_bytes())
            self.assertTrue(rec['baseline_unchanged'])
            for name in rec['views']+['Test_Side']:
                self.assertEqual(rec['images']['before-'+name+'.png'],rec['images']['after-'+name+'.png'])
            with self.assertRaises(ValueError):
                m.probe(opts)


if __name__=='__main__':
    unittest.main()
