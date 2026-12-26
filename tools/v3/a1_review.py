"""Offline R02 evidence. Uses original image files and does not start UE."""
from pathlib import Path
import hashlib
import json

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / 'outputs/v3/r02'
AFTER = ROOT / 'outputs/a1/r02/after'
REF = ROOT / 'refs/BJ/bj_125656430.jpg'
FULL = ROOT / 'outputs/v3/evidence/commons/bj_125656430.jpg'
ZONES = {
    'window_l': [365, 148, 500, 198], 'window_r': [580, 159, 723, 212],
    'foyer': [380, 321, 620, 395], 'rear': [381, 320, 476, 395],
    'step': [233, 453, 569, 476], 'ground': [40, 574, 411, 690],
    'fins_l': [18, 117, 286, 156], 'fins_r': [781, 126, 936, 160],
}
WIDE = ('A1', 'C-near', 'C', 'A-near', 'A', 'B')
PAIR = ('fit64', 'right2m')


def load(path):
    return json.loads(path.read_text('utf8'))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_capture(folder, baseline=None):
    meta = load(folder / 'camera.json')
    cameras = meta['cameras']
    if baseline is not None and cameras != baseline['cameras']:
        raise ValueError('Changed calibration cameras')
    if set(cameras) != set(PAIR):
        raise ValueError('Wrong views')
    for cam in cameras.values():
        if abs(cam['aspect_ratio'] - 4/3) > 1e-6 or cam['hfov_deg'] != 64:
            raise ValueError('Expected fit64 calibration')
    a, b = [np.array(cameras[key]['position_en_m']) for key in PAIR]
    if not np.isclose(np.linalg.norm(a-b), 2):
        raise ValueError('Wrong lateral camera displacement')
    for name in PAIR + WIDE:
        p = folder / (name + '.png')
        if not p.is_file() and name in WIDE and baseline is not None:
            continue
        if (baseline is None or name in PAIR) and meta['images'][name] != digest(p):
            raise ValueError('Changed file ' + str(p))
        with Image.open(p) as im:
            if im.size != ((960, 720) if name in PAIR else (1920, 1080)):
                raise ValueError('Wrong frame size for ' + name)
            im.verify()
    return meta


def period(region, scale):
    # Dominant horizontal period of the row average, reported at 960 px width.
    # The finite window and oblique surfaces cause a range of periods.
    signal = region.mean(axis=0)
    x = np.arange(len(signal))
    signal = signal - np.polyval(np.polyfit(x, signal, 1), x)
    if signal.std() < 1:
        return None
    n = 32768
    power = abs(np.fft.rfft(signal * np.hanning(len(signal)), n)) ** 2
    freq = np.fft.rfftfreq(n, d=1/scale)
    band = (freq > 1/25) & (freq < 1/3)
    peak = freq[band][power[band].argmax()]
    return round(float(1/peak), 2)


def stats(frame, check_period=False):
    with Image.open(frame) as im:
        scale = im.width / 960
        if im.height != round(720*scale):
            raise ValueError('4:3 required')
        rgb = np.asarray(im.convert('RGB'), dtype=np.float32)
    y = rgb @ np.array([.2126, .7152, .0722], dtype=np.float32)
    results = {}
    for key, rect in ZONES.items():
        if check_period and not key.startswith('fins_'):
            continue
        x0, y0, x1, y1 = [round(i*scale) for i in rect]
        patch = y[y0:y1, x0:x1]
        p10, p50, p90, p99 = np.percentile(patch, (10, 50, 90, 99))
        results[key] = {'p10': round(float(p10), 1), 'median': round(float(p50), 1),
                        'p90': round(float(p90), 1), 'p99': round(float(p99), 1)}
        if key.startswith('fins_'):
            results[key]['period_px'] = period(patch, scale)
    return results


def review():
    start = BASE / 'before'
    head = check_capture(start)
    active = (AFTER / 'camera.json').is_file()
    if active:
        check_capture(AFTER, head)
    data = {'zones': ZONES, 'ref': stats(REF), 'original': stats(FULL, True),
            'before': stats(start / 'fit64.png'), 'after': stats(AFTER / 'fit64.png') if active else None,
            'wide': list(WIDE), 'after_views': [k for k in PAIR + WIDE if active and (AFTER / (k+'.png')).is_file()]}
    if active:
        data['after_hash'] = digest(AFTER / 'fit64.png')
    for i in ('40', '41', '42'):
        with Image.open(BASE / ('commons/bj_922377'+i+'.jpg')) as pic:
            if pic.size != (3264, 2448):
                raise ValueError('Wrong Commons original')
            pic.verify()
    packed = json.dumps(data, ensure_ascii=False, indent=2)
    (BASE / 'metrics.json').write_text(packed+'\n', encoding='utf8')
    template = Path(__file__).with_name('a1_review.html').read_text('utf8')
    (BASE / 'index.html').write_text(template.replace('/*__DATA__*/', packed), encoding='utf8')
    print('R02', 'before + after' if active else 'baseline only', BASE / 'index.html')


if __name__ == '__main__':
    review()
