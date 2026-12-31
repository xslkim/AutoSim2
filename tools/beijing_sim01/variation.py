"""Host sweep. Only use scenarios after checking geometry for the chosen seed."""
from test_sim import *
if __name__=='__main__':
 rows=[]
 for seed,reverse in [(5902,False),(5090,False),(5901,True)]:
  for c in CODES:
   if reverse and c=='H02':continue
   data=sample(c,seed=seed,reverse=reverse)
   r=check(c,data)
   x={k:r[k] for k in ('collision','low','unmapped','offroad','maxJump')}
   x.update(code=c,seed=seed,reverse=reverse)
   rows.append(x)
   print(x,flush=True)
 (OUT/'variation.json').write_text(json.dumps(rows,indent=1),'utf8')
