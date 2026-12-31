"""Discard UE export buffer padding strictly after PNG's terminal chunk in our captures.
No decoding, re-encoding, changes to image bytes or operations on other directories."""
from pathlib import Path
import struct,json,sys
from run import OUT
def clean(path):
 with path.open('rb') as f:
  assert f.read(8)==b'\x89PNG\r\n\x1a\n',path
  while True:
   size,kind=struct.unpack('>I4s',f.read(8))
   if kind==b'IEND':
    assert size==0 and f.read(4)==b'\xaeB\x60\x82',path
    end=f.tell()
    break
   f.seek(size+4,1)
 tail=path.stat().st_size-end
 assert tail>=0
 if tail:
  with path.open('r+b') as f:f.truncate(end)
 return tail
if __name__=='__main__':
 for k in sys.argv[1:]:
  assert k in ['film','ab','hardware','check','replay','mainview','stream','pipe','stop','bench']
  base=OUT/k
  lengths=[clean(p) for p in base.rglob('*.png')]
  print(k,len(lengths),sum(lengths),flush=True)
