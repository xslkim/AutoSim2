"""Bounded local read-only check of the R02 handoff. No UE or network access."""
import argparse
from datetime import datetime, timedelta
import os
from pathlib import Path
import time

from a1_review import AFTER, BASE, PAIR, REF, WIDE, check_capture, stats

BATCH = AFTER.parent
PHASES = {"01-foyer": "门厅", "02-glass": "玻璃", "03-stone": "石阶", "after": "最新复拍"}


def signature(folder):
    names = ['camera.json'] + [v+'.png' for v in PAIR + WIDE]
    result = []
    for name in names:
        try:
            s = (folder/name).stat()
            result.append((s.st_size, s.st_mtime_ns))
        except FileNotFoundError:
            result.append(None)
    return tuple(result)


def readings(name, path):
    m = stats(path)
    values = [m['window_r']['median'], m['foyer']['median'], m['rear']['p99'],
              m['fins_l']['period_px'], m['fins_r']['period_px']]
    return '| ' + name + ' | ' + ' | '.join('—' if v is None else str(v) for v in values) + ' |'


def inspect(folder, base):
    meta = check_capture(folder, base)
    if meta.get('supersample') != base.get('supersample'):
        raise ValueError('Supersample setting changed')
    if meta['images']['fit64'] == meta['images']['right2m']:
        raise ValueError('Both viewpoints are identical')
    count = sum((folder/(v+'.png')).is_file() for v in WIDE)
    same = all(meta['images'][key] == base['images'][key] for key in PAIR)
    msg = '两张图均与基准完全相同' if same else '相机及两张图的文件校验通过'
    name = PHASES[folder.name]
    return f'{msg}，已有 {count}/6 张宽屏图', readings(name, folder/'fit64.png')


def main(minutes):
    base = check_capture(BASE/'before')
    initial = [readings('实拍', REF), readings('改动前', BASE/'before/fit64.png')]
    end = datetime.now() + timedelta(minutes=minutes)
    previous, accepted = {}, {}
    while True:
        now = datetime.now()
        finished = (BATCH/'READY').is_file()
        states, values = [], list(initial)
        for key, label in PHASES.items():
            folder = BATCH/key
            sig = signature(folder)
            if not any(sig):
                msg = '等待图片'
            elif not all(sig[:3]):
                msg = '等待两张图和相机记录齐备'
            elif previous.get(key) != sig:
                msg = '等待文件写完'
            else:
                try:
                    if key not in accepted or accepted[key][0] != sig:
                        accepted[key] = (sig, *inspect(folder, base))
                    _, msg, row = accepted[key]
                    values.append(row)
                except (ValueError, KeyError, TypeError, OSError, SyntaxError) as exc:
                    msg = f'待核查，{exc}'
            previous[key] = sig
            states.append(f'- **{label}**　{msg}')
        done = finished and len(values) == 6 and all(signature(AFTER)) and (BATCH/'review.md').is_file()
        state = '已读取交付文件，检查结束' if done else '本次检查已到时' if now >= end else '正在检查'
        lines = ['# 荣京东街 A1 · 第二轮出图检查', '',
                 f'{state}　|　最近检查 {now:%m-%d %H:%M:%S}　|　最晚结束 {end:%m-%d %H:%M:%S}（本机时间）','',
                 *states,'', '| 画面 | 上窗灰阶 | 门内灰阶 | 门内左后区 P99 | 左格栅 px | 右格栅 px |',
                 '|---|---:|---:|---:|---:|---:|', *values,'',
                 '灰阶按固定区域取中位数，P99 表示第 99 百分位。格栅数值是图像横向重复周期。自动检查不能判定画质和地点辨识度。','',
                 '[图像对照](index.html)　·　[基准分析](review.md)']
        tmp = BASE/f'status-{os.getpid()}.tmp'
        tmp.write_text('\n'.join(lines)+'\n', encoding='utf8')
        try:
            tmp.replace(BASE/'status.md')
        except PermissionError:
            if done or now >= end:
                raise
        if done or now >= end:
            break
        time.sleep(15)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--minutes', type=int, default=120)
    main(parser.parse_args().minutes)
