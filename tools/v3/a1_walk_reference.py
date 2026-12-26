"""Resample the R03 camera path by horizontal distance. Writes no UE files."""
from bisect import bisect_left
from hashlib import sha256
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "outputs/a1/r03/after"
OUT = ROOT / "outputs/v3/r04"
SPEED = 1.5
SAMPLES = (0, 12, 24, 36, 96, 168, 240, 287)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def save(name, obj):
    (OUT / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False)
                            + "\n", encoding="utf8")


def distances(route):
    d = [0.]
    for a, b in zip(route, route[1:]):
        length = math.dist(a[1:3], b[1:3])
        if length <= 0:
            raise ValueError("R03 route needs distinct successive XY positions")
        d.append(d[-1] + length)
    return d


def interpolate(route, d, idx, intervals):
    s = d[-1] * idx / intervals
    right = min(len(d) - 1, max(1, bisect_left(d, s)))
    left = right - 1
    a, b = route[left], route[right]
    k = (s - d[left]) / (d[right] - d[left])
    xyz = [round(a[i] + k * (b[i] - a[i]), 6) for i in (1, 2, 3)]
    bearing = a[4] + k * ((b[4] - a[4] + 180) % 360 - 180)
    pitch = a[5] + k * (b[5] - a[5])
    return [idx, *xyz, round(bearing, 6) % 360, round(pitch, 6)]


def main():
    base = SRC / "bike_walk_route.json"
    report = json.loads((SRC / "bike_walk_report.json").read_text(encoding="utf8"))
    source = json.loads(base.read_text(encoding="utf8"))
    fps = report["sequence_fps"]
    if not report["ok"] or fps != 24 or len(source) != report["sequence_frames"] or len(source) != 288:
        raise ValueError("Expected R03 camera report and 288 frames at 24 Hz")
    if any(len(p) != 6 or p[0] != i or p[3] != 1.76 for i, p in enumerate(source)):
        raise ValueError("Unexpected R03 camera sample")
    d = distances(source)
    intervals = round(fps * d[-1] / SPEED)
    route = [interpolate(source, d, i, intervals) for i in range(intervals + 1)]
    arc = distances(route)
    speeds = [(b - a) * fps for a, b in zip(arc, arc[1:])]
    if min(speeds) < 1.49 or max(speeds) > 1.51:
        raise ValueError("Path speed mismatch")
    markers = []
    for i in SAMPLES:
        j = round(intervals * d[i] / d[-1])
        error = math.dist(source[i][1:4], route[j][1:4])
        if error > 0.032:
            raise ValueError("Path deviates by over half a frame")
        markers.append(dict(r03_frame=i, distance_m=round(d[i], 3), r04_frame=j,
                            r04_time_s=round(j/fps, 3), delta_m=round(error, 4)))
    _, e, n, z, heading, _ = source[24]
    bikes = {}
    for name, x, y, *_ in report["transforms"]:
        if name in ("A1_cycle_05", "A1_cycle_06", "A1_cycle_07"):
            de, dn = x / 100 - e, -y / 100 - n
            angle = (math.degrees(math.atan2(de, dn)) - heading + 180) % 360 - 180
            bikes[name] = dict(horizontal_m=round(math.hypot(de, dn), 3),
                               relative_bearing_deg=round(angle, 2))
    if len(bikes) != 3:
        raise ValueError("Incomplete comparison group")
    OUT.mkdir(parents=True, exist_ok=True)
    save("walk_15.json", route)
    manifest = dict(
        source=base.relative_to(ROOT).as_posix(), source_sha256=digest(base),
        route_sha256=digest(OUT / "walk_15.json"),
        columns=["frame_0based", "east_m", "north_m", "eye_z_m", "bearing_deg", "pitch_deg"],
        hfov_deg=72, fps=fps, frames=len(route), distance_m=round(d[-1], 4),
        original_speed_m_s=round(fps*d[-1]/(len(source)-1), 4),
        speed_range_m_s=[round(min(speeds), 5), round(max(speeds), 5)],
        original_frame_24_bikes=bikes, markers=markers)
    save("walk_manifest.json", manifest)
    print(json.dumps(manifest, ensure_ascii=False))


if __name__ == "__main__":
    main()
