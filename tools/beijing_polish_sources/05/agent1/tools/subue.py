from r5 import *
import engine
op,ver,*codes=sys.argv[1:]
assert codes and set(codes)<=set(JOBS)
p.JOBS={c:JOBS[c] for c in codes}
if op=='export':engine.export(ver)
else:engine.ue(op,ver)

