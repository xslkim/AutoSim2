"""Offline triage of the local Mapillary metadata for the A1 entrance."""
import csv
from datetime import datetime, timezone
import json
import math
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "outputs/v3/r02"


def read(path):
    return (ROOT / path).read_text(encoding="utf-8-sig")


def rows():
    data = json.loads(read('outputs/demo/references/mapillary.json'))['yizhuang_ronghua_01']['images']
    org = yaml.safe_load(read('configs/a1_pilot.yaml'))['origin_wgs84']
    plan = yaml.safe_load(read('configs/cities/beijing_yizhuang_ronghua.yaml'))
    station = next(s for s in plan['landmarks'] if s['id'] == 'rongjing_station')
    theta = math.radians(station['axis_bearing_deg'])
    # Existing model uses d=0 at 60.6 m from centre. This is a drawing datum.
    e, n = station['center_en_m']
    door = (e - 60.6 * math.sin(theta), n - 60.6 * math.cos(theta))
    cam = json.loads(read('outputs/v3/r02/before/camera.json'))['cameras']['fit64']['position_en_m'][:2]
    cov = csv.DictReader(read('outputs/v3/coverage.csv').splitlines())
    old = next(v for v in cov if v['lane'] == 'bj' and v['view'] == 'C')['loose_links'].split()
    path = ROOT / 'refs/BJ'
    samples = {x.stem.split('_')[-1] for x in path.glob('yizhuang_*.jpg')}
    for row in sorted(data, key=lambda x:x['captured_at']):
        lon, lat = row['geometry']['coordinates']
        point = ((lon-org['lon'])*111319.488*math.cos(math.radians(org['lat'])),
                 (lat-org['lat'])*111132.954)
        dest = math.degrees(math.atan2(door[0]-point[0], door[1]-point[1])) % 360
        h = row.get('compass_angle')
        link = 'https://www.mapillary.com/app/?pKey=' + str(row['id'])
        yield dict(link=link, utc=datetime.fromtimestamp(row['captured_at']/1000, timezone.utc).isoformat(),
                   east_m=round(point[0], 2), north_m=round(point[1], 2),
                   dist_to_portal_m=round(math.dist(point,door), 2),
                   dist_to_fit64_m=round(math.dist(point,cam), 2),
                   bearing_to_portal=round(dest, 1),
                   recorded_heading=None if h is None else round(h, 1),
                   heading_delta=None if h is None else round(abs((dest-h+180)%360-180), 1),
                   prior_c_candidate=link in old, local_image=str(row['id']) in samples)


if __name__ == '__main__':
    all_rows = sorted(rows(), key=lambda r:r['dist_to_portal_m'])
    with (OUT/'sightlines.csv').open('w', encoding='utf-8-sig', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=list(all_rows[0]))
        writer.writeheader()
        writer.writerows(all_rows)
    nearby = [r for r in all_rows if r['dist_to_portal_m'] <= 50]
    prior = [r for r in all_rows if r['prior_c_candidate']]
    print('records, door min, camera min:', len(all_rows), all_rows[0]['dist_to_portal_m'],
          min(r['dist_to_fit64_m'] for r in all_rows))
    for name, subset in [('50m', nearby), ('old C', prior)]:
        print(name, len(subset), len({(r['east_m'], r['north_m']) for r in subset}),
              'coords, local', sum(r['local_image'] for r in subset),
              'range', min(r['dist_to_portal_m'] for r in subset), max(r['dist_to_portal_m'] for r in subset))
