"""Break up the pale row in the side-elevation tracking shot."""
from pathlib import Path


def finish_parkfinish(scene: dict, folder: Path) -> None:
    cars = {a['id']: a for a in scene['props'] if a['id'].startswith('R10_Park_')}
    paints = {'R10_Park_02': 'blue', 'R10_Park_03': 'garnet'}
    for key, color in paints.items():
        finish = 'r22_r12_auto_' + color
        spec = scene['materials'][finish]
        assert spec['r25_finish'] == 'enamel' and spec['texture_id'] == 'r35_paint_' + color
        overrides = cars[key]['material_overrides']
        assert 'car_paint_silver' in overrides
        overrides['car_paint_silver'] = finish
    row = [cars[f'R10_Park_{i:02d}']['material_overrides'] for i in range(5)]
    assert len({m['car_paint_silver'] for m in row}) == len(row)
    assert len({m['r12_sample_00'] for m in row}) == len(row)
    scene['r40_parkfinish'] = paints
