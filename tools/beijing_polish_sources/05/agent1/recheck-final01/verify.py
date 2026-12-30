from check import r,D,P
from urllib.parse import unquote
a=r.read(D/'manifest.json')
assert r.sha(P/'verified.json')==a['derivedFrom']
for k,h in a['sha256'].items():
    f=(D/unquote(k)).resolve()
    assert r.sha(f)==h,f
print('Verified',a['pairs'],'pairs',a['pairedWithStreetView'],'with photos',len(a['sha256']),'files')
