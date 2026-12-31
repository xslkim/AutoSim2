"""Same machine, same first 180 steps. Compare total throughput and actual output latency."""
from pathlib import Path
from statistics import median
import numpy as np
import json
root=Path(__file__).resolve().parents[3]/'outputs/beijing_sim/01'
lab=root/'lab/car-review'
def read(p):return json.loads(p.read_bytes())
def stat(p):
 delivery=read(p/'delivery.json')
 t=read(p/'timing.json')
 assert t['count']==180 and delivery['published']==list(range(180)) and not delivery['skipped']
 return dict(source=t['tag'],fps=round(t['fps'],2),step_p50_ms=round(median(t['ms']),2),step_p95_ms=round(float(np.percentile(t['ms'],95)),2),
  frame_latency_p95_ms=round(float(np.percentile(delivery['latency'],95)),2),published=t['count'])
report={}
for c in ['H03','F01']:
 p,q=root/'pipe'/c,lab/'benchmark'/c
 assert [json.loads(s) for s in (p/'frames.jsonl').read_bytes().splitlines()]==[json.loads(s) for s in (q/'frames.jsonl').read_bytes().splitlines()]
 a,b=read(p/'camera.json'),read(q/'camera.json')
 for k in ('pp','K','light','cvars','image','warm','capture'):assert a[k]==b[k],k
 report[c]=dict(baseline=stat(p),prototype=stat(q))
print(report)
(lab/'perf.json').write_text(json.dumps(report,indent=2))
