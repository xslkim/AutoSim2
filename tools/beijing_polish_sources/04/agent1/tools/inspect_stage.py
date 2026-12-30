from r4 import *
from beijing_bj10_screen import crossings
import beijing_polish_audit as qa
import numpy as np
v=sys.argv[1]
out={}
for c in ['F01','C09','H03']:
    d=paths(c,v)[0];prior=CPU/'premergeTrial'/JOBS[c]/'core'
    ms=read(d/'section.json');changed=[]
    for b in ms['batches']:
        peer=next(q for q in read(prior/'section.json')['batches']if q['name']==b['name'])
        with np.load(d/b['file'])as a,np.load(prior/peer['file'])as old:
            if any(not np.array_equal(a[k],old[k])for k in a.files):changed.append(b['name'])
    x=crossings(d)
    out[c]=dict(changed=changed,crossings=x,traffic=qa.traffic.check(JOBS[c],d.parent),driving=qa.bj13.driving(read(d.parent/'assignment.json'),d.parent))
    print(c,changed,len(x),str(x)[:140],str(out[c]['traffic']['issues'])[:80],flush=True)
save(A/('inspect-'+v+'.json'),out)
