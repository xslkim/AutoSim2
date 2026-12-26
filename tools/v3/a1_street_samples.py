"""Small A1 sightline sample via the public Mapillary Graph API. No token on disk."""
import csv
import getpass
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from urllib.parse import quote, urlparse
from urllib.request import HTTPRedirectHandler, Request, build_opener, urlopen
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/'outputs/v3/r04/street'
SOURCE = ROOT/'outputs/v3/r02/sightlines.csv'
IDS = ('244774734056932', '293292212271849', '305134237680232', '139174224795261',
       '314241153473163', '1122267394938377', '971335906942632', '3133015940255573',
       '154309696677330', '471086997461901', '912274636263653', '1273187989764753',
       '971184786754513', '742996839725916', '2539668293007778', '371046650882337',
       '900045700538796', '877569849641700')


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def sample(key, image_id, meta):
    req = Request('https://graph.mapillary.com/'+image_id+'?fields=id,creator,thumb_1024_url,is_pano',
                  headers={'Authorization': 'OAuth '+key})
    with build_opener(NoRedirect).open(req, timeout=12) as f:
        desc = json.load(f)
    src = desc['thumb_1024_url']
    author = desc['creator']['username']
    uri = urlparse(src)
    if str(desc['id']) != image_id or uri.scheme != 'https' or not author:
        raise ValueError('unexpected image')
    with urlopen(src, timeout=14) as f:
        raw = f.read(10000000)
    with Image.open(BytesIO(raw)) as im:
        if im.format != 'JPEG':
            raise ValueError('unexpected format')
        im.verify()
    file = OUT / (image_id+'.jpg')
    file.write_bytes(raw)
    credit = dict(file=file.name, creator=author, profile='https://www.mapillary.com/app/user/'+quote(author),
                  url=meta['link'], captured_utc=meta['utc'], pano=desc.get('is_pano'),
                  license='https://creativecommons.org/licenses/by-sa/4.0/', sha256=sha256(raw).hexdigest(),
                  distance_m=float(meta['dist_to_portal_m']))
    file.with_suffix('.json').write_text(json.dumps(credit, ensure_ascii=False, indent=2), encoding='utf8')
    print('Saved',file.name,credit['pano'],flush=True)


if __name__ == '__main__':
    with SOURCE.open(encoding='utf-8-sig') as handle:
        known = {r['link'].split('=')[-1]: r for r in csv.DictReader(handle)}
    missing = [i for i in IDS if not (OUT/(i+'.json')).exists()]
    if not missing:
        sys.exit(0)
    if not sys.stdin.isatty():
        sys.exit('Interactive terminal required')
    token = getpass.getpass('Mapillary token (hidden): ').strip()
    OUT.mkdir(parents=True,exist_ok=True)
    failures = 0
    for i in missing:
        try:
            sample(token, i, known[i])
        except Exception as err:
            failures += 1
            status = getattr(err, 'code', None)
            print(i, type(err).__name__,status,flush=True)
            if failures >= 3 or status in (401, 403, 429):
                break
    sys.exit(1 if failures else 0)
