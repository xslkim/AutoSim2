from r5 import *
from beijing_bj10_screen import crossings
def run():
    out={}
    for c in JOBS:
        record=out[c]={}
        for stage in ('before','after'):
            record[stage]=crossings(paths(c,stage)[0])
        known=set(tuple(x)for a in record['before'] for x in a)
        new=[x for a in record['after'] for x in a if tuple(x) not in known]
        record['added']=new
        print(c,len(record['before']),len(record['after']),len(new),new[:1],flush=True)
    save(A/'mobile-crossings.json',out)
if __name__=='__main__':run()
