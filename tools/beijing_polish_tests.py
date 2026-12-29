"""Local integration tests after 'gallery'. No browser network or user profile required."""
import json
from pathlib import Path
import re
import subprocess
import tempfile
import unittest
import beijing_polish as p
import beijing_polish_audit as a

class Polish(unittest.TestCase):
    def test_destinations(self):
        for folder in (p.OLD,p.JOIN,p.SHOW.with_name('BJ13'),p.CPU/'../bj13'):
            with self.assertRaises(ValueError):p.local(folder/'test.json')
        self.assertEqual(p.local(p.CPU/'after'),p.CPU/'after')

    def test_poses(self):
        for code,job in p.JOBS.items():
            views=p.cameras(code)
            self.assertNotIn(p.holdout()[code]['eye'],[v['eye'] for v in views+p.sequence(code)])
            for version in a.VERSIONS:
                self.assertEqual(p.read(p.CPU/version/job/'views.json'),p.read(p.OLD/job/'views.json'))
            self.assertEqual(len(views),5 if code=='H01' else 9)
        self.assertEqual(len([v for c in p.JOBS for v in p.sequence(c)]),32)

    def test_controls(self):
        d=p.read(p.QA/'checks.json')
        self.assertEqual(a.validates(d),[])
        self.assertTrue(any('SDI_E_Galv' in row['materials'] for row in d['before']['H01']['strip_hits']))
        self.assertEqual(d['after']['H01']['strip_hits'],[])
        self.assertAlmostEqual(d['before']['H03']['paint']['crosswalk_m2'],1.852,places=3)
        d['after']['H03']['paint']['straight_faces']=2
        self.assertIn('arrows',a.validates(d))

    def test_images(self):
        result=p.read(p.QA/'renders.json')
        self.assertEqual(len(result['final']),20)
        self.assertEqual(len({r['sha256'] for r in result['final']}),20)
        for row in result['final']:
            self.assertEqual(row['sha256'],p.sha(p.QA/row['path']))
            self.assertEqual(row['meta']['camera']['traffic_s'],0.)
        self.assertTrue(all(r['completed'] for r in result['ue'] if r['run'] in {i['meta'].get('run') for i in result['final']}))

    def test_local_ui(self):
        chrome=Path('C:/Program Files/Google/Chrome/Application/chrome.exe')
        if not chrome.exists():self.skipTest('Local Chrome unavailable')
        scripts={
          'index.html':"""check(document.querySelectorAll('#list button').length===14);
            check(document.querySelectorAll('#list button.dual').length===5);
            check(document.querySelectorAll('.frames img').length===3);
            document.querySelectorAll('#engine button')[1].click();
            check(document.getElementById('after').textContent.includes('UE'));
            document.querySelector('#list button:nth-child(3)').click();
            check(document.getElementById('after').textContent.includes('预览'));
            document.querySelector('#list button').click();
            document.querySelector('.enlarge').click();
            check(document.getElementById('large').open);""",
          'index.html#blind':"""check(!document.getElementById('compare'));
            check(document.title==='街景留验' && !document.body.innerText.includes('上地'));
            check(!document.getElementById('blind').hidden && !document.getElementById('start').disabled);
            check(document.getElementById('progress').textContent.includes('02'));""",
          'roads.html':"""check(document.querySelectorAll('#routes button').length===4);
            check(document.getElementById('joint').options.length===10);
            document.getElementById('next').click();
            check(document.getElementById('shot').src.includes('north-01'));"""}
        with tempfile.TemporaryDirectory() as folder:
            for link,test in scripts.items():
                name,sep,hashkey=link.partition('#')
                html=(p.QA/name).read_text('utf8')
                script="""<script>window.addEventListener('load',()=>{
                try{const check=t=>{if(!t)throw new Error('assertion failed')};
                for(const im of document.images)if(im.getAttribute('src'))check(im.naturalWidth>0);
                """+test+"""
                document.body.dataset.polish='passed';
                }catch(err){document.body.dataset.polish=err.toString()}
                });</script>"""
                f=Path(folder)/'check.html'
                f.write_text(html.replace('<meta charset="utf-8">','<meta charset="utf-8"><base href="'+p.QA.as_uri()+'/">')+script,'utf8')
                proc=subprocess.run([chrome,'--headless','--disable-gpu','--no-first-run','--disable-background-networking',
                    '--user-data-dir='+str(Path(folder)/'testprofile'),'--dump-dom','--virtual-time-budget=4000',
                    f.as_uri()+sep+hashkey],capture_output=True,timeout=45,creationflags=subprocess.CREATE_NO_WINDOW)
                status=re.search('data-polish="([^"]+)"',proc.stdout.decode('utf8',errors='replace'))
                self.assertEqual(status.group(1) if status else 'no DOM','passed',link)

if __name__=='__main__':
    unittest.main(verbosity=2)
