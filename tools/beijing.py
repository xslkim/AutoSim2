"""Single project launcher for Beijing Exit A1 (R01-R74).
Supports isolated R74 batch archiving, read-only calibration replay, and street-level tracking shots.
"""
import argparse
import ctypes
from contextlib import contextmanager, ExitStack
from tempfile import TemporaryDirectory
from ctypes import wintypes as w
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys

from PIL import Image
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from autosim2.citygen import builder, ue_runner
from autosim2.citygen.ue_runner import UE_EDITOR_CMD
from autosim2.citygen.builder import UE_PROJECT_PATH

PLAN = ROOT / "configs/a1_pilot.yaml"
SOURCE = ROOT / "configs/cities/beijing_yizhuang_ronghua.yaml"
OUTPUT = ROOT / "outputs/a1"
BATCH_ROOT = OUTPUT / "r74"
BATCH_JOBS = BATCH_ROOT / "_jobs"
TILE = Path("beijing/yizhuang_ronghua_01")
BASELINE = ROOT / "outputs/baseline/bj/city_ir" / TILE / "scene.json"
WALK15_JSON = ROOT / "outputs/v3/r04/walk_15.json"
R03_ROUTE_FALLBACK = OUTPUT / "r03/after/bike_walk_route.json"
LEVEL = "Beijing_Rongjing_A1"
FINAL = "/Game/CityGen/A1/Maps/" + LEVEL
UMAP_FILE = ROOT / "ue/AutoSim2City/Content/CityGen/A1/Maps/Beijing_Rongjing_A1.umap"

READONLY_ARCHIVES = (
    (ROOT / "outputs/baseline").resolve(),
    (OUTPUT / "r01").resolve(),
    (OUTPUT / "r02").resolve(),
    (OUTPUT / "r03").resolve(),
    (OUTPUT / "r04").resolve(),
    (OUTPUT / "r05").resolve(),
    (OUTPUT / "r06").resolve(),
    (OUTPUT / "r07").resolve(),
    (OUTPUT / "r08").resolve(),
    (OUTPUT / "r09").resolve(),
    (OUTPUT / "r10").resolve(),
    (OUTPUT / "r11").resolve(),
    (OUTPUT / "r12").resolve(),
    (OUTPUT / "r13").resolve(),
    (OUTPUT / "r14").resolve(),
    (OUTPUT / "r15").resolve(),
    (OUTPUT / "r16").resolve(),
    (OUTPUT / "r17").resolve(),
    (OUTPUT / "r18").resolve(),
    (OUTPUT / "r19").resolve(),
    (OUTPUT / "r20").resolve(),
    (OUTPUT / "r21").resolve(),
    (OUTPUT / "r22").resolve(),
    (OUTPUT / "r23").resolve(),
    (OUTPUT / "r24").resolve(),
    (OUTPUT / "r25").resolve(),
    (OUTPUT / "r26").resolve(),
    (OUTPUT / "r27").resolve(),
    (OUTPUT / "r28").resolve(),
    (OUTPUT / "r29").resolve(),
    (OUTPUT / "r30").resolve(),
    (OUTPUT / "r31").resolve(),
    (OUTPUT / "r32").resolve(),
    (OUTPUT / "r33").resolve(),
    (OUTPUT / "r34").resolve(),
    (OUTPUT / "r35").resolve(),
    (OUTPUT / "r36").resolve(),
    (OUTPUT / "r37").resolve(),
    (OUTPUT / "r38").resolve(),
    (OUTPUT / "r39").resolve(),
    (OUTPUT / "r40").resolve(),
    (OUTPUT / "r41").resolve(),
    (OUTPUT / "r42").resolve(),
    (OUTPUT / "r43").resolve(),
    (OUTPUT / "r44").resolve(),
    (OUTPUT / "r45").resolve(),
    (OUTPUT / "r46").resolve(),
    (OUTPUT / "r47").resolve(),
    (OUTPUT / "r48").resolve(),
    (OUTPUT / "r49").resolve(),
    (OUTPUT / "r50").resolve(),
    (OUTPUT / "r51").resolve(),
    (OUTPUT / "r52").resolve(),
    (OUTPUT / "r53").resolve(),
    (OUTPUT / "r54").resolve(),
    (OUTPUT / "r55").resolve(),
    (OUTPUT / "r56").resolve(),
    (OUTPUT / "r57").resolve(),
    (OUTPUT / "r58").resolve(),
    (OUTPUT / "r59").resolve(),
    (OUTPUT / "r60").resolve(),
    (OUTPUT / "r61").resolve(),
    (OUTPUT / "r62").resolve(),
    (OUTPUT / "r63").resolve(),
    (OUTPUT / "r64").resolve(),
    (OUTPUT / "r65").resolve(),
    (OUTPUT / "r66").resolve(),
    (OUTPUT / "r67").resolve(),
    (OUTPUT / "r68").resolve(),
    (OUTPUT / "r69").resolve(),
    (OUTPUT / "r70").resolve(),
    (OUTPUT / "r71").resolve(),
    (OUTPUT / "r72").resolve(),
    (OUTPUT / "r73").resolve(),
)
STANDARD_WIDE_VIEWS = ("A1", "C-near", "C", "A-near", "A", "B", "Bike-near", "Bike-row")
CALIBRATION_VIEWS = ("fit64", "right2m")
EXTRA_DIAG_VIEWS = ("SideEntrance","Return","TwinCrown","Service","Worker","HongdaName","Refuge","Workday","Inbound","SignalDetail","Dispatch","Deliveries","Overlook","Platform","RailLine","Trackside","Rider","Crosswalk","Repaired","Pair","Shuttle","Companions","Vista","Arcade","Lockers","CornerSun","BusStop", "HeadStudy", "RoadDetail", "SideWide", "Flyover", "SideWalk", "SideLong", "Signal", "Avenue", "MallReverse", "BridgeBack", "Island", "GlassStair", "NorthRoad", "ShopFront", "ShopEntry", "Hall", "Canopy", "WalkDetail", "Axle", "StepsNear", "BridgeEast", "BridgeSpan", "MallFront", "BridgeUnder", "StationLink", "PierGate", "StreetFront", "EastGate", "WestRail", "Crossing", "PlazaTower", "StepOut", "Corner", "Reverse", "Tree", "Tree-right2m", "Tree-5m")
WALK15_KEY_FRAMES = tuple(sorted(set(
    [0, 43, 234, 310, 390, 467, 672, 783] + list(range(20, 69)) + list(range(648, 697))
)))


def read(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def save(p, data):
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    Path(p).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def digest(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def assert_writable_dest(dest: Path) -> Path:
    resolved = dest.resolve()
    for ro in READONLY_ARCHIVES:
        if resolved == ro or resolved.is_relative_to(ro):
            raise ValueError(f"Refusing to write into read-only historical archive: {resolved}")
    return resolved


def encode_sequence(sequence, video, count=768, start_index=0):
    # UE sometimes pads exports up to the largest preceding frame. Send one
    # complete PNG per frame through IEND, excluding any residual buffer bytes.
    end = bytes.fromhex("0000000049454e44ae426082")
    video = assert_writable_dest(Path(video))
    tmp = video.with_suffix(".tmp.mp4")
    video.parent.mkdir(parents=True, exist_ok=True)
    args = ["ffmpeg", "-v", "error", "-xerror", "-y", "-f", "image2pipe",
            "-framerate", "24", "-c:v", "png", "-i", "-", "-an", "-c:v", "libx264",
            "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(tmp)]
    with subprocess.Popen(args, stdin=subprocess.PIPE) as enc:
        with enc.stdin as pipe:
            for i in range(start_index, start_index + count):
                data = (Path(sequence) / f"{i:04d}.png").read_bytes()
                pipe.write(data[:data.index(end) + len(end)])
        if enc.wait() != 0:
            raise RuntimeError("Incomplete walk preview")
    tmp.replace(video)


def encode_walk(sequence, video):
    encode_sequence(sequence, video, 768, 0)


@contextmanager
def lock():
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateMutexW.argtypes = [ctypes.c_void_p, w.BOOL, w.LPCWSTR]
    kernel.CreateMutexW.restype = w.HANDLE
    kernel.WaitForSingleObject.argtypes = [w.HANDLE, w.DWORD]
    kernel.WaitForSingleObject.restype = w.DWORD
    kernel.ReleaseMutex.argtypes = kernel.CloseHandle.argtypes = [w.HANDLE]
    handle = kernel.CreateMutexW(None, False, r"Local\AutoSim2_UE_Render")
    if not handle:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        if kernel.WaitForSingleObject(handle, 0) not in (0, 128):
            raise RuntimeError("Another AutoSim2 job is writing the project")
        try:
            yield
        finally:
            kernel.ReleaseMutex(handle)
    finally:
        kernel.CloseHandle(handle)


def prepare(cfg):
    plan = yaml.safe_load(PLAN.read_text("utf-8"))
    cams = {c["id"]: c for c in cfg["cameras"]}
    for seed in plan["calibration"]["seeds"]:
        cams[seed["id"]] = dict(seed, kind="detail", focus_id="rongjing_station")
    chosen = cams["fit64"]
    e, n, z = chosen["position_en_m"]
    theta = math.radians(chosen["bearing_deg"])
    dx = plan["route"]["lateral_m"]
    cams["right2m"] = dict(chosen, id="right2m",
                            position_en_m=[e + dx * math.cos(theta), n - dx * math.sin(theta), z])
    cams["A1"] = dict(chosen, id="A1", position_en_m=[e - 2.1 * math.sin(theta), n - 2.1 * math.cos(theta), z],
                      pitch_deg=4.2, hfov_deg=66.0)
    # R03 locked station-front shared-bike & sidewalk inspection cameras
    cams["Bike-near"] = dict(
        id="Bike-near",
        kind="detail",
        position_en_m=[101.2023, -19.1532, 0.16],
        height_above_surface_m=1.6,
        bearing_deg=106.2,
        pitch_deg=-18.5,
        roll_deg=0.0,
        hfov_deg=64.0,
        focus_id="rongjing_station",
        description="Sidewalk 1.6m eye-height close-up of lead Group A bicycle, basket, spokes, tire ground contact and 0.81m wheel stopper",
    )
    cams["Bike-row"] = dict(
        id="Bike-row",
        kind="street",
        position_en_m=[107.8241, -30.7007, 0.16],
        height_above_surface_m=1.6,
        bearing_deg=359.445,
        pitch_deg=1.389,
        roll_deg=0.0,
        hfov_deg=74.0,
        focus_id="rongjing_station",
        description="Oblique view along Group A sidewalk bike parking zone toward Exit A1 portal, red grilles, viaduct and office towers",
    )
    # R04 U1 diagnostic cameras: Corner (bike row end + red station corner + viaduct + curb trees + towers) & Reverse (from outside A1 step end back across plaza/curb/skyline)
    cams["Corner"] = dict(
        id="Corner",
        kind="street",
        position_en_m=[103.2885, -24.8119, 0.16],
        height_above_surface_m=1.6,
        bearing_deg=4.0,
        pitch_deg=5.2,
        roll_deg=0.0,
        hfov_deg=78.0,
        focus_id="rongjing_station",
        description="R04 diagnostic Corner view framing bike row NW end, brick-red station corner, viaduct girder, curb trees and distant office towers",
    )
    cams["Reverse"] = dict(
        id="Reverse",
        kind="street",
        position_en_m=[119.2106, 12.3954, 0.16],
        height_above_surface_m=1.6,
        bearing_deg=278.0,
        pitch_deg=1.8,
        roll_deg=0.0,
        hfov_deg=80.0,
        focus_id="rongjing_station",
        description="R04 diagnostic Reverse view from safe landing outside Exit A1 steps looking back across step toe, plaza, tree pits, street curbs and across-street skyline",
    )
    # R04 U4 single-tree (sw_01) trial cameras from assets/street/A1-tree-v01/README.md
    cams["Tree"] = dict(
        id="Tree",
        kind="detail",
        position_en_m=[99.134443, -50.117675, 0.16],
        height_above_surface_m=1.6,
        bearing_deg=92.79,
        pitch_deg=13.0,
        roll_deg=0.0,
        hfov_deg=80.0,
        focus_id="street_trees_rongjing",
        description="R04 U4 12.2m full-crown view of forecourt tree sw_01",
    )
    cams["Tree-right2m"] = dict(
        id="Tree-right2m",
        kind="detail",
        position_en_m=[99.037092, -52.115304, 0.16],
        height_above_surface_m=1.6,
        bearing_deg=88.109,
        pitch_deg=12.958,
        roll_deg=0.0,
        hfov_deg=80.0,
        focus_id="street_trees_rongjing",
        description="R04 U4 2m lateral-shifted and 1m target-reframed view of forecourt tree sw_01",
    )
    cams["Tree-5m"] = dict(
        id="Tree-5m",
        kind="detail",
        position_en_m=[106.182614, -50.461586, 0.16],
        height_above_surface_m=1.6,
        bearing_deg=92.79,
        pitch_deg=15.5,
        roll_deg=0.0,
        hfov_deg=80.0,
        focus_id="street_trees_rongjing",
        description="R04 U4 ~5.1m under-canopy trunk grounding and two-sided frond close-up of sw_01",
    )
    # R05: approximate observation points. s and r are road-local metres, not GPS.
    from autosim2.citygen.districts.beijing_assets.roads_streetscape import RJ_ORIGIN, RJ_BRG, _line_point
    for name, s, r, eye, azimuth, pitch, fov in (
        # R05_001 S07..S11. Approximate LiDAR-free observation points.
        ("BusStop", 43.1, 12.9, 1.66, 117., .5, 75.),
        ("HeadStudy", 110.6, 20.25, 1.75, 203., -4., 32.),
        ("RoadDetail", 120.8, 7.22, 1.47, 75., -12., 80.),
        ("SideWide", 180.05, 99., 2.45, 252.0, 7., 96.),
        ("Flyover", 163.9, -109., 2.32, 148.29, 0., 83.),
        ("SideWalk", 174.45, 97.55, 2.35, 258.78, 5.8, 86.),
        ("SideLong", 172., 74., 2.30, 199., 6., 77.),
        ("Signal", 177.45, 1.55, 2.35, 238.3, 1., 75.),
        ("Avenue", 3., -5.4, 2.20, 64., .7, 70.),
        ("MallReverse", 3., -3.9, 2.20, 82., 1.3, 82.),
        ("BridgeBack", 20., -6.21, 2.20, 67., .7, 76.),
        ("Island", 198., 1.4, 2.25, 238.3, .7, 84.),
        ("GlassStair", 168., 97., 2.22, 257., 2.9, 85.),
        ("NorthRoad", 171., -109., 2.26, 148., .3, 73.),
        ("ShopFront", 53., 33., 1.60, 120., 4., 68.),
        ("ShopEntry", 68.5, 30., 1.60, 135., 5., 74.),
        ("Hall", 149.0, 57.6, 1.60, 149., 4., 74.),
        ("Canopy", 65.8, 14.1, 1.60, 104., 16., 73.),
        ("WalkDetail", 111.5, 18.5, 1.60, 190., -8.0, 55.),
        ("StepsNear", 143.8, 54., 1.60, 109., -6., 64.),
        ("Axle", 110.4, 12.7, 1.14, 279., -3., 66.),
        ("BridgeEast", 68.5, 7.6, 2.25, 87., 5.8, 78.),
        ("BridgeSpan", 53.0, 6.2, 2.20, 54.0, 4., 73.),
        ("BridgeUnder", 92.0, 7.5, 2.20, 72., 5., 94.),
        ("MallFront", 43., -10., 2.16, 130., 8., 84.),
        ("StationLink", 139.0, -8.66, 2.31, 166., 6., 80.),
        ("PierGate", 144.0, 1., 2.30, 142., 3.0, 75.),
        ("StreetFront", 160.2, -6.2, 2.35, 162.0, 3.4, 69.0),
        ("EastGate", 179.4, 42.0, 2.30, 204.0, 6.0, 80.0),
        ("WestRail", 122.0, 12.7, 2.25, 118.0, 5.5, 76.0),
        ("Crossing", 111.0, -13.0, 2.35, 122.0, 5.0, 77.0),
        ("Shuttle", 18.88, 13.46, 1.68, 270., -1., 61.),
        ("SideEntrance", 169.2, 54., 1.87, 247.6, 5.8, 74.),
        ("Return", 156.2, 36.3, 1.75, 277.2, 2.3, 74.),
        ("TwinCrown", 184., -8., 2.35, 192.2, 7., 70.),
        ("Service", 161.7, 21.6, 1.73, 190.6, -.4, 60.),
        ("Worker", 166.7, 30.3, 1.68, 218.5, -8., 56.),
        ("HongdaName", 170.15, 25.4, 2.25, 220., 1., 75.),
        ("Refuge", 151.6, -4.62, 2.32, 171.2, .8, 83.),
        ("Workday", 177.2, 40., 2.35, 204.7, 4.4, 94.),
        ("Inbound", 125.4, 31.3, 13.35, 27.4, -7., 52.),
        ("SignalDetail", 167.1, 8.03, 3.60, 61.5, 6.77, 40.),
        ("Dispatch", 75.8, 13.68, 1.74, 268., -.5, 65.),
        ("Deliveries", 116.6, 10.55, 1.67, 268., -2., 62.),
        ("Overlook", 105.7, -15.55, 10.28, 111.3, -1.75, 72.),
        ("Platform", 133.2, 37.4, 12.1, 5.4, -6.1, 53.),
        ("RailLine", 108.5, -23.8, 17.6, 112., -6.8, 84.),
        ("Trackside", 128.0, 25.5, 10.6, 121.0, 1.2, 62.),
        ("Rider", 107.8, 14.68, 1.46, 267.8, -8.4, 55.),
        ("Crosswalk", 115.3, -11.8, 1.68, 117.4, 1.7, 70.),
        ("Repaired", 115.68, -8.82, 1.29, 245.4, -16.5, 70.),
        ("Pair", 140.6, 40.9, 1.60, 355., -6., 52.),
        ("Companions", 139.24, 43.7, 1.60, 26.7, -4.6, 64.),
        ("Vista", 116.25, -11.6, 2.24, 130., 6.2, 76.),
        ("Lockers", 126.2, 20.5, 1.60, 204., -16., 74.),
        ("CornerSun", 121.3, -8.2, 2.26, 137., 3.5, 86.),
        ("Arcade", 36.6, -7.65, 2.16, 136., 13.8, 79.),
        ("PlazaTower", 139.5, 12.9, 2.22, 203.0, 8.5, 82.0),
        ("StepOut", 148.5, 56.0, 1.60, 293.0, 3.2, 88.0),
    ):
        cams[name] = dict(id=name, kind="detail", position_en_m=[*_line_point(RJ_ORIGIN, RJ_BRG, s, r), 0.16 if eye==1.60 else 0.0],
                          height_above_surface_m=eye, bearing_deg=azimuth, pitch_deg=pitch,
                          hfov_deg=fov, focus_id="rongjing_station", description="R05 " + name)
    cfg["cameras"] = list(cams.values())
    return cfg


def street_route(traffic=False, bridge=False, commuter=False, hongda=False, scene=None, drive=False, junction=False, on_foot=False, plaza=False, approach=False, portrait=False, retail=False, stop=False, turn=False, forecourt=False, queue=False, rail=False, sweep=False, refuge=False, signwalk=False, stopline=False, shopwalk=False, axis=False, foredrive=False, westwalk=False) -> tuple[Path, list[list[float]], str]:
    """Read-only R05 tracking shot from the cycle lane, between the rail and the curb."""
    from autosim2.citygen.districts.beijing_assets.roads_streetscape import RJ_ORIGIN, RJ_BRG, _line_point
    rows = []
    count = 504
    if westwalk:
        from autosim2.citygen.districts.beijing_assets.a1_r72_westeye import westwalk_rows
        rows=westwalk_rows()
        path=BATCH_ROOT / "westwalk_route.json"
        save(path,rows)
        return path,rows,digest(path)
    if foredrive:
        from autosim2.citygen.districts.beijing_assets.a1_r72_foredrive import foredrive_rows
        rows=foredrive_rows(scene)
        path=BATCH_ROOT / "foredrive_route.json"
        save(path,rows)
        return path,rows,digest(path)
    if axis:
        from autosim2.citygen.districts.beijing_assets.a1_r70_westmast import axis_rows
        rows=axis_rows()
        path=BATCH_ROOT / "axis_route.json"
        save(path,rows)
        return path,rows,digest(path)
    if shopwalk:
        from autosim2.citygen.districts.beijing_assets.a1_r69_shopwalk import shopwalk_rows
        rows=shopwalk_rows()
        path=BATCH_ROOT / "shopwalk_route.json"
        save(path,rows)
        return path,rows,digest(path)
    if stopline:
        from autosim2.citygen.districts.beijing_assets.a1_r66_stopline import stopline_rows
        rows=stopline_rows()
        path=BATCH_ROOT / "stopline_route.json"
        save(path,rows)
        return path,rows,digest(path)
    if signwalk:
        from autosim2.citygen.districts.beijing_assets.a1_r65_signwalk import signwalk_rows
        rows=signwalk_rows()
        path=BATCH_ROOT / "signwalk_route.json"
        save(path,rows)
        return path,rows,digest(path)
    if refuge:
        from autosim2.citygen.districts.beijing_assets.a1_r64_refugerows import refuge_rows
        rows=refuge_rows()
        path=BATCH_ROOT / "refuge_route.json"
        save(path,rows)
        return path,rows,digest(path)
    if sweep:
        from autosim2.citygen.districts.beijing_assets.a1_r63_crosspan import sweep_rows
        rows=sweep_rows()
        path=BATCH_ROOT / "sweep_route.json"
        save(path,rows)
        return path,rows,digest(path)
    if rail:
        from autosim2.citygen.districts.beijing_assets.a1_r62_coping import train_rows
        rows=train_rows(scene)
        path=BATCH_ROOT / "rail_route.json"
        save(path,rows)
        return path,rows,digest(path)
    if queue:
        from autosim2.citygen.districts.beijing_assets.a1_r41_queue import queue_rows
        rows=queue_rows(scene)
        path=BATCH_ROOT / "queue_route.json"
        save(path,rows)
        return path,rows,digest(path)
    if forecourt:
        from autosim2.citygen.districts.beijing_assets.a1_r40_forecourt import forecourt_rows
        rows=forecourt_rows()
        path=BATCH_ROOT / "forecourt_route.json"
        save(path,rows)
        return path,rows,digest(path)
    if turn:
        from autosim2.citygen.districts.beijing_assets.a1_r36_turn import turn_rows
        rows=turn_rows(scene)
        path=BATCH_ROOT / "turn_route.json"
        save(path,rows)
        return path,rows,digest(path)
    if stop:
        from autosim2.citygen.districts.beijing_assets.a1_r32_stop import stop_rows
        rows=stop_rows(scene)
        path=BATCH_ROOT / "stop_route.json"
        save(path,rows)
        return path,rows,digest(path)
    if retail:
        from autosim2.citygen.districts.beijing_assets.a1_r31_retail import retail_rows
        rows=retail_rows(scene)
        path=BATCH_ROOT / "retail_route.json"
        save(path,rows)
        return path,rows,digest(path)
    if portrait:
        from autosim2.citygen.districts.beijing_assets.a1_r29_portrait_route import portrait_rows
        rows=portrait_rows(scene)
        path=BATCH_ROOT / "portrait_route.json"
        save(path,rows)
        return path,rows,digest(path)
    if approach:
        from autosim2.citygen.districts.beijing_assets.a1_r28_approach import approach_rows
        rows=approach_rows(scene)
        path=BATCH_ROOT / "approach_route.json"
        save(path,rows)
        return path,rows,digest(path)
    if plaza:
        from autosim2.citygen.districts.beijing_assets.a1_r26_plaza import plaza_rows
        rows=plaza_rows()
        path=BATCH_ROOT / "plaza_route.json"
        save(path,rows)
        return path,rows,digest(path)
    if on_foot:
        from autosim2.citygen.districts.beijing_assets.a1_r23_walk import crossing_rows
        if not scene.get("r21_pairs"):
            raise ValueError("Build crossing pedestrians first")
        rows=crossing_rows()
        path=BATCH_ROOT / "pedestrian_route.json"
        save(path,rows)
        return path,rows,digest(path)
    if junction:
        if not scene.get("r18_flow"):
            raise RuntimeError("Rebuild the coordinated crossing before capture")
        # Observe both approaches and the station. Track toward the west-facing
        # head while the countdown expires, then follow the cross traffic.
        for i in range(1152):
            t=i/24.
            q=.5-.5*math.cos(2.*math.pi*t/48.)
            def shift(start,end):
                u=max(0.,min(1.,(t-start)/(end-start)))
                return u*u*(3.-2.*u)
            attention=shift(8.,13.5)-shift(17.8,22.75)
            az=184.7+19.8*attention+7.7*shift(33.,41.)-7.7*shift(41.,48.)
            if scene.get("r19_crown"):
                # Stand inside the line of the near-side signal backs.
                x,y=_line_point(RJ_ORIGIN,RJ_BRG,182.26-2.66*q,-13.32-.44*q)
                az-=2.2
            else:
                x,y=_line_point(RJ_ORIGIN,RJ_BRG,189.8-3.1*q,-17.99-.52*q)
            rows.append([i,round(x,6),round(y,6),3.12,round(az,6),3.0+1.6*attention])
        path=BATCH_ROOT / "junction_route.json"
        save(path,rows)
        return path,rows,digest(path)
    if drive:
        # A forward roof mount follows one of the actual cars. A gradual pan
        # looks across at the entrance, through the bridge and at the mall.
        vehicle = next(a for a in scene["r06_traffic"] if a["id"]=="R06_Traffic_02")
        body = next(a for a in scene["props"] if a["id"]==vehicle["id"])
        origin = _line_point(body["position_en_m"],body["bearing_deg"],1.40,-.31)
        ve,vn=vehicle["velocity_en_mps"]
        if vehicle.get("wrap_s",math.inf) < count/24:
            raise ValueError("Drive camera must stay with the same vehicle throughout")
        def ease(t, start, duration):
            u=max(0.,min(1.,(t-start)/duration))
            return u*u*(3.-2.*u)
        if scene.get("r16_grain"):
            from autosim2.citygen.districts.beijing_assets.roads_streetscape import ST_CENTER,ST_BRG
            shift=scene.get("r20_station",{}).get("offset_u_m",0.)
            entrance=_line_point(ST_CENTER,ST_BRG,-61.+shift,0.)
        for i in range(count):
            t=i/24.
            az=218.-39.*ease(t,.2,4.25)+56.*ease(t,4.55,6.56)-74.*ease(t,13.42,7.56)
            if scene.get("r15_drive"):
                az=207.-49.*ease(t,.05,3.74)+77.*ease(t,4.06,7.10)-74.*ease(t,13.42,7.56)
            if scene.get("r16_grain"):
                focus=math.degrees(math.atan2(entrance[0]-origin[0]-ve*t,
                                             entrance[1]-origin[1]-vn*t))
                az=208.+(focus-208.)*ease(t,.18,3.7)
                az+=(235.-az)*ease(t,6.2,6.8)-74.*ease(t,13.75,7.25)
            pitch=2.8+2.1*ease(t,0.,3.43)-3.7*ease(t,5.1,4.1)+9.8*ease(t,14.,6.8)
            rows.append([i, round(origin[0]+ve*t,6), round(origin[1]+vn*t,6), 1.99,
                         round(az,6),round(pitch,6)])
        path=BATCH_ROOT / "drive_route.json"
        save(path,rows)
        return path,rows,digest(path)
    for i in range(count):
        if hongda:
            from autosim2.citygen.districts.beijing_assets.a1_r10_hongda import ORIGIN,HD_BRG,cross
            t=67.+2.85*i/24.
            center,half=cross(t)
            e,n=_line_point(ORIGIN,HD_BRG,t,center+1.56)
            u=min(1.,i/(count-1))
            q=u*u*(3.-2.*u)
            rows.append([i,round(e,6),round(n,6),1.81,round(194.+68.*q,6),round(8.+3.*math.sin(u*math.pi),6)])
            continue
        if commuter:
            # Follow the first commuter from in front, on the clear path behind the bike racks.
            from autosim2.citygen.districts.beijing_assets.a1_r08_people import walkers
            from autosim2.citygen.ue_scripts import a1_motion
            walker = scene["r08_walkers"][0] if scene and scene.get("r08_walkers") else next(walkers())
            te,tn,*_ = a1_motion.sample(walker,i/24.)['torso']
            e,n = _line_point((te,tn),RJ_BRG,3.20,-.5)
            rows.append([i,round(e,6),round(n,6),1.786,229.42,-10.5])
            continue
        if bridge:
            # Cycle lane, staying outside the support island, bollards and stair planters.
            s=32.+4.0*i/24
            e,n=_line_point(RJ_ORIGIN,RJ_BRG,s,12.36)
            def ease(lo,hi):
                a=max(0.,min(1.,(s-lo)/(hi-lo)))
                return a*a*(3.-2.*a)
            bearing=125.-54.*ease(35.,67.)+38.*ease(89.,114.)
            pitch=7.2-3.9*ease(39.,71.)+2.*ease(98.,115.)
            rows.append([i,round(e,6),round(n,6),1.7,round(bearing,6),round(pitch,6)])
            continue
        if traffic:
            e, n = _line_point(RJ_ORIGIN, RJ_BRG, 103.5 + i * 1.5 / 24, -12.25)
            rows.append([i,round(e,6),round(n,6),1.72,round(116 + 21 * i/(count-1),6),5.4])
            continue
        e, n = _line_point(RJ_ORIGIN, RJ_BRG, 142.5 - i * 1.5 / 24, 13.41 if scene and scene.get("r36_divider") else 11.85)
        v = min(1.0, max(0.0, (i / (count - 1) - .12) / .72))
        pan = v * v * (3 - 2 * v)
        rows.append([i, round(e, 6), round(n, 6), 1.65, round(206 - 94 * pan, 6), round(7 - 4 * pan, 6)])
    path = BATCH_ROOT / ("hongda_route.json" if hongda else "commuter_route.json" if commuter else "bridge_route.json" if bridge else "traffic_route.json" if traffic else "street_route.json")
    save(path, rows)
    return path, rows, digest(path)


def ensure_walk15_route() -> tuple[Path, list[list[float]], str]:
    """Load coordinator walk_15.json (784 frames @ 1.5 m/s), or interpolate fallback in the active batch if absent."""
    if WALK15_JSON.is_file():
        rows = read(WALK15_JSON)
        return WALK15_JSON, rows, digest(WALK15_JSON)
    # Fallback equal-horizontal-arc-length resampling from R03 actual route without changing older batches
    raw = read(R03_ROUTE_FALLBACK)
    pts = [[float(r[1]), float(r[2]), float(r[3]), float(r[4]), float(r[5])] for r in raw]
    cum = [0.0]
    for a, b in zip(pts, pts[1:]):
        cum.append(cum[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    total = cum[-1]
    out_rows = []
    j = 0
    for idx in range(784):
        s_target = total * idx / 783.0
        while j < len(cum) - 2 and cum[j + 1] < s_target:
            j += 1
        span = max(1e-9, cum[j + 1] - cum[j])
        t = max(0.0, min(1.0, (s_target - cum[j]) / span))
        a, b = pts[j], pts[j + 1]
        da = ((b[3] - a[3] + 180.0) % 360.0) - 180.0
        brg = (a[3] + da * t) % 360.0
        out_rows.append([
            idx,
            round(a[0] + (b[0] - a[0]) * t, 6),
            round(a[1] + (b[1] - a[1]) * t, 6),
            round(a[2] + (b[2] - a[2]) * t, 4),
            round(brg, 6),
            round(a[4] + (b[4] - a[4]) * t, 6),
        ])
    fallback_path = BATCH_ROOT / "_fallback_walk_15.json"
    save(fallback_path, out_rows)
    return fallback_path, out_rows, digest(fallback_path)


def make_job_dir(prefix: str) -> tuple[str, Path]:
    job_id = f"{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}_{prefix}"
    job_dir = assert_writable_dest(BATCH_JOBS / job_id)
    job_dir.mkdir(parents=True, exist_ok=True)
    return job_id, job_dir


def verify_and_collect_report_images(
    report_path: Path,
    job_dir: Path,
    requested_views: list[str],
    expected_size: tuple[int, int],
    expected_map_path: str,
) -> tuple[dict, dict[str, dict]]:
    """Strictly validate render_report.json and harvest ONLY frames belonging to this exact job."""
    if not Path(report_path).is_file():
        raise FileNotFoundError(f"Missing render_report.json: {report_path}")
    rep = read(report_path)
    if not rep.get("ok") or not rep.get("reloaded_ok"):
        raise RuntimeError(f"UE render report not ok/reloaded_ok: {report_path}")
    if rep.get("ue_map_path") != expected_map_path:
        raise RuntimeError(f"Map mismatch: {rep.get('ue_map_path')} != {expected_map_path}")
    if rep.get("duplicate_actor_labels"):
        raise RuntimeError(f"Duplicate actor labels detected: {rep.get('duplicate_actor_labels')}")
    rep_views = list(rep.get("views", []))
    final_outputs = rep.get("final_outputs") or {}
    if rep_views != list(requested_views) or set(final_outputs.keys()) != set(requested_views):
        raise ValueError(
            f"Requested views {requested_views} do not match report views {rep_views} / final_outputs {list(final_outputs.keys())}"
        )
    job_resolved = Path(job_dir).resolve()
    collected: dict[str, dict] = {}
    for v in requested_views:
        entry = final_outputs[v]
        img_path = Path(entry["path"]).resolve()
        if not img_path.is_file():
            raise FileNotFoundError(f"Missing output image for view {v}: {img_path}")
        if not img_path.is_relative_to(job_resolved):
            raise ValueError(f"Stale/external image rejected for view {v}: {img_path} is outside {job_resolved}")
        with Image.open(img_path) as im:
            sz = im.size
        if sz != tuple(expected_size):
            raise ValueError(f"Wrong image size for view {v}: {sz} != {expected_size}")
        collected[v] = dict(
            source_path=img_path.relative_to(ROOT).as_posix(),
            abs_path=str(img_path),
            sha256=digest(img_path),
            width=sz[0],
            height=sz[1],
        )
    return rep, collected


def current_switches(
    cycle_preview: bool = True,
    grille_mode: str = "g1_antimoire",
    paving_mode: str = "p3_a1_brick_and_band",
    cycle_lod_mode: str = "b2_screensize_lod",
    tree_preview: str = "off",
) -> dict:
    return dict(
        a1_finish=True,
        a1_cycle_preview=bool(cycle_preview),
        a1_grille_mode=str(grille_mode),
        a1_paving_mode=str(paving_mode),
        a1_cycle_lod_mode=str(cycle_lod_mode),
        a1_tree_preview=None if tree_preview in (None, "", "off", "none") else str(tree_preview),
    )


def build(
    mode: str,
    cycle_preview: bool = True,
    grille_mode: str = "g1_antimoire",
    paving_mode: str = "p3_a1_brick_and_band",
    cycle_lod_mode: str = "b2_screensize_lod",
    tree_preview: str = "off",
    street_r05: bool = True,
    street_r06: bool = True,
    street_r07: bool = True,
    street_r08: bool = True,
    street_r09: bool = True,
    street_r10: bool = True,
    street_r11: bool = True,
    street_r12: bool = True,
    street_r13: bool = True,
    street_r14: bool = True,
    street_r15: bool = True,
    street_r16: bool = True,
    street_r17: bool = True,
    street_r18: bool = True,
    street_r19: bool = True,
    street_r20: bool = True,
    street_r21: bool = True,
    street_r22: bool = True,
    street_r23: bool = True,
    street_r24: bool = True,
    street_r25: bool = True,
    street_r26: bool = True,
    street_r27: bool = True,
    street_r28: bool = True,
    street_r29: bool = True,
    street_r30: bool = True,
    street_r31: bool = True,
    street_r32: bool = True,
    street_r33: bool = True,
    street_r34: bool = True,
    street_r35: bool = True,
    street_r36: bool = True,
    street_r37: bool = True,
    street_r38: bool = True,
    street_r39: bool = True,
    street_r40: bool = True,
    street_r41: bool = True,
    street_r42: bool = True,
    street_r43: bool = True,
    street_r44: bool = True,
    street_r45: bool = True,
    street_r46: bool = True,
    street_r47: bool = True,
    street_r48: bool = True,
    street_r49: bool = True,
    street_r50: bool = True,
    street_r51: bool = True,
    street_r52: bool = True,
    street_r53: bool = True,
    street_r54: bool = True,
    street_r55: bool = True,
    street_r56: bool = True,
    street_r57: bool = True,
    street_r58: bool = True,
    street_r59: bool = True,
    street_r60: bool = True,
    street_r61: bool = True,
    street_r62: bool = True,
    street_r63: bool = True,
    street_r64: bool = True,
    street_r65: bool = True,
    street_r66: bool = True,
    street_r67: bool = True,
    street_r68: bool = True,
    street_r69: bool = True,
    street_r70: bool = True,
    street_r71: bool = True,
    street_r72: bool = True,
    street_r73: bool = True,
    street_r74: bool = True,
    winter: bool = True,
    out_override: Path | None = None,
):
    base = mode == "baseline"
    study = mode in ("gray", "fit")
    lane = "BJ" if base else "Fit" if study else "A1"
    if out_override is not None:
        out = assert_writable_dest(out_override)
    elif mode in ("bike-walk", "walk-15", "capture"):
        _, out = make_job_dir(mode.replace("-", "_"))
    else:
        out = assert_writable_dest(OUTPUT / mode)
    out.mkdir(exist_ok=True, parents=True)
    ue_runner.OUTPUTS_DIR = out
    ue_runner.UE_SCRIPT_PATH = ROOT / "tools/ue_beijing.py"

    if base or mode in ("replay", "walk", "bike-walk", "walk-15", "capture"):
        ir = BASELINE if base else OUTPUT / "day/city_ir" / TILE / "scene.json"
        scene = read(ir)
        # Ensure newly added locked R04 diagnostic cameras are available during read-only replay of R03 day IR
        if not base:
            cam_cfg = prepare(builder.load_config(SOURCE))
            existing_ids = {c["id"] for c in scene["cameras"]}
            added = False
            for c in cam_cfg["cameras"]:
                if c["id"] not in existing_ids:
                    scene["cameras"].append(c)
                    added = True
            study_name=os.getenv("AS2_LIGHT_STUDY")
            if mode=="replay" and study_name:
                from autosim2.citygen.ue_scripts.a1_atmosphere import PROFILES
                scene["lighting"].update(PROFILES[study_name],study=study_name)
                added=True
            if added:
                ir_aug = out / "replay_scene.json"
                # Resolve relative mesh/texture paths if replay_scene.json lives outside day/city_ir
                orig_dir = (OUTPUT / "day/city_ir" / TILE).resolve()
                sc_copy = json.loads(json.dumps(scene))
                for t in sc_copy.get("textures", []):
                    tp = Path(t["path"])
                    if not tp.is_absolute():
                        t["path"] = str((orig_dir / tp).resolve())
                for m in sc_copy.get("custom_meshes", []):
                    mp = Path(m["obj_path"])
                    if not mp.is_absolute():
                        m["obj_path"] = str((orig_dir / mp).resolve())
                save(ir_aug, sc_copy)
                ir = ir_aug
                scene = sc_copy
    else:
        sw = current_switches(cycle_preview, grille_mode, paving_mode, cycle_lod_mode, tree_preview)
        cfg = prepare(builder.load_config(SOURCE))
        cfg["level_name"] = "A1_Study" if study else LEVEL
        cfg["a1_refine"] = mode != "fit"
        cfg["a1_finish"] = not study
        if not study:
            cfg.update(sw)
            cfg["a1_street_r05"] = street_r05
            cfg["a1_street_r06"] = street_r05 and street_r06
            cfg["a1_street_r07"] = street_r05 and street_r06 and street_r07
            cfg['a1_street_r08'] = cfg['a1_street_r07'] and street_r08
            cfg['a1_street_r09'] = cfg['a1_street_r08'] and street_r09
            cfg['a1_street_r10'] = cfg['a1_street_r09'] and street_r10
            cfg['a1_street_r11'] = cfg['a1_street_r10'] and street_r11
            cfg['a1_street_r12'] = cfg['a1_street_r11'] and street_r12
            cfg['a1_street_r13'] = cfg['a1_street_r12'] and street_r13
            cfg['a1_street_r14'] = cfg['a1_street_r13'] and street_r14
            cfg['a1_street_r15'] = cfg['a1_street_r14'] and street_r15
            cfg['a1_street_r16'] = cfg['a1_street_r15'] and street_r16
            cfg['a1_street_r17'] = cfg['a1_street_r16'] and street_r17
            cfg['a1_street_r18'] = cfg['a1_street_r17'] and street_r18
            cfg['a1_street_r19'] = cfg['a1_street_r18'] and street_r19
            cfg['a1_street_r20'] = cfg['a1_street_r19'] and street_r20
            cfg['a1_street_r21'] = cfg['a1_street_r20'] and street_r21
            cfg['a1_street_r22'] = cfg['a1_street_r21'] and street_r22
            cfg['a1_street_r23'] = cfg['a1_street_r22'] and street_r23
            cfg['a1_street_r24'] = cfg['a1_street_r23'] and street_r24
            cfg['a1_street_r25'] = cfg['a1_street_r24'] and street_r25
            cfg['a1_street_r26'] = cfg['a1_street_r25'] and street_r26
            cfg['a1_street_r27'] = cfg['a1_street_r26'] and street_r27
            cfg['a1_street_r28'] = cfg['a1_street_r27'] and street_r28
            cfg['a1_street_r29'] = cfg['a1_street_r28'] and street_r29
            cfg['a1_street_r30'] = cfg['a1_street_r29'] and street_r30
            cfg['a1_street_r31'] = cfg['a1_street_r30'] and street_r31
            cfg['a1_street_r32'] = cfg['a1_street_r31'] and street_r32
            cfg['a1_street_r33'] = cfg['a1_street_r32'] and street_r33
            cfg['a1_street_r34'] = cfg['a1_street_r33'] and street_r34
            cfg['a1_street_r35'] = cfg['a1_street_r34'] and street_r35
            cfg['a1_street_r36'] = cfg['a1_street_r35'] and street_r36
            cfg['a1_street_r37'] = cfg['a1_street_r36'] and street_r37
            cfg['a1_street_r38'] = cfg['a1_street_r37'] and street_r38
            cfg['a1_street_r39'] = cfg['a1_street_r38'] and street_r39
            cfg['a1_street_r40'] = cfg['a1_street_r39'] and street_r40
            cfg['a1_street_r41'] = cfg['a1_street_r40'] and street_r41
            cfg['a1_street_r42'] = cfg['a1_street_r41'] and street_r42
            cfg['a1_street_r43'] = cfg['a1_street_r42'] and street_r43
            cfg['a1_street_r44'] = cfg['a1_street_r43'] and street_r44
            cfg['a1_street_r45'] = cfg['a1_street_r44'] and street_r45
            cfg['a1_street_r46'] = cfg['a1_street_r45'] and street_r46
            cfg['a1_street_r47'] = cfg['a1_street_r46'] and street_r47
            cfg['a1_street_r48'] = cfg['a1_street_r47'] and street_r48
            cfg['a1_street_r49'] = cfg['a1_street_r48'] and street_r49
            cfg['a1_street_r50'] = cfg['a1_street_r49'] and street_r50
            cfg['a1_street_r51'] = cfg['a1_street_r50'] and street_r51
            cfg['a1_street_r52'] = cfg['a1_street_r51'] and street_r52
            cfg['a1_street_r53'] = cfg['a1_street_r52'] and street_r53
            cfg['a1_street_r54'] = cfg['a1_street_r53'] and street_r54
            cfg['a1_street_r55'] = cfg['a1_street_r54'] and street_r55
            cfg['a1_street_r56'] = cfg['a1_street_r55'] and street_r56
            cfg['a1_street_r57'] = cfg['a1_street_r56'] and street_r57
            cfg['a1_street_r58'] = cfg['a1_street_r57'] and street_r58
            cfg['a1_street_r59'] = cfg['a1_street_r58'] and street_r59
            cfg['a1_street_r60'] = cfg['a1_street_r59'] and street_r60
            cfg['a1_street_r61'] = cfg['a1_street_r60'] and street_r61
            cfg['a1_street_r62'] = cfg['a1_street_r61'] and street_r62
            cfg['a1_street_r63'] = cfg['a1_street_r62'] and street_r63
            cfg['a1_street_r64'] = cfg['a1_street_r63'] and street_r64
            cfg['a1_street_r65'] = cfg['a1_street_r64'] and street_r65
            cfg['a1_street_r66'] = cfg['a1_street_r65'] and street_r66
            cfg['a1_street_r67'] = cfg['a1_street_r66'] and street_r67
            cfg['a1_street_r68'] = cfg['a1_street_r67'] and street_r68
            cfg['a1_street_r69'] = cfg['a1_street_r68'] and street_r69
            cfg['a1_street_r70'] = cfg['a1_street_r69'] and street_r70
            cfg['a1_street_r71'] = cfg['a1_street_r70'] and street_r71
            cfg['a1_street_r72'] = cfg['a1_street_r71'] and street_r72
            cfg['a1_street_r73'] = cfg['a1_street_r72'] and street_r73
            cfg['a1_street_r74'] = cfg['a1_street_r73'] and street_r74
            if cfg.get("a1_street_r20"):
                from autosim2.citygen.districts.beijing_assets.a1_r20_station import OFFSET_M
                cfg["a1_station_offset_m"]=OFFSET_M
            cfg['a1_winter'] = cfg['a1_street_r10'] and winter
        if mode=="day" and not study and (BATCH_ROOT/"prepared.json").is_file():
            from v3.a1_prebuilt import restore
            prepared=restore(BATCH_ROOT,out,cfg)
            if prepared:
                return lane,out,*prepared
        src = out / "resolved.yaml"
        src.write_text(yaml.safe_dump(cfg, allow_unicode=True, sort_keys=False), encoding="utf-8")
        builder.OUTPUTS_DIR = out
        _, ir, manifest = builder.build_city_ir(src)
        scene = read(ir)
        scene["opening_camera"] = "fit64" if study else "A1"
        if not study:
            if paving_mode in ("p1_m1_tone", "p2_a1_brick_lift", "p3_a1_brick_and_band"):
                scene["materials"]["plaza_granite_light"]["texture_tint_linear"] = [1.72, 1.78, 1.86]
                scene["materials"]["sidewalk_brick_herringbone"]["texture_tint_linear"] = [1.08, 1.30, 1.56]
            else:
                scene["materials"]["plaza_granite_light"]["texture_tint_linear"] = [1.85, 1.90, 1.98]
                scene["materials"]["sidewalk_brick_herringbone"]["texture_tint_linear"] = [0.96, 1.18, 1.43]
        for cam in scene["cameras"]:
            if cam["id"] in ("fit64", "fit72", "right2m"):
                cam["aspect_ratio"] = 4 / 3
        if cfg.get("a1_street_r06"):
            from autosim2.citygen.districts.beijing_assets.a1_r06_surfaces import finish_scene
            r09=cfg.get("a1_street_r09",False)
            if r09:
                from autosim2.citygen.districts.beijing_assets.a1_r09_curtain import finish_upper
                from autosim2.citygen.districts.beijing_assets.a1_r09_trees import finish_trees
                from autosim2.citygen.districts.beijing_assets.a1_r09_environment import finish_environment, select_normals
                if cfg.get("a1_winter"):
                    from autosim2.citygen.districts.beijing_assets.a1_r10_winter import finish_trees
                finish_trees(scene,ir.parent)
                finish_upper(scene,ir.parent)
            if cfg.get("a1_street_r11"):
                from autosim2.citygen.districts.beijing_assets.a1_r11_pavement import finish_pavement
                from autosim2.citygen.districts.beijing_assets.a1_r11_shelter import finish_shelter
                from autosim2.citygen.districts.beijing_assets.a1_r11_faces import finish_faces
                finish_pavement(scene,ir.parent, r13=cfg.get("a1_street_r13",False))
                finish_shelter(scene,ir.parent)
                finish_faces(scene,ir.parent)
                if cfg.get("a1_street_r12"):
                    from autosim2.citygen.districts.beijing_assets.a1_r12_traffic import LOOP_SECONDS
                    from autosim2.citygen.districts.beijing_assets.a1_r12_clothing import finish_clothing
                    scene["r12_loop_s"]=LOOP_SECONDS
                    finish_clothing(scene,ir.parent)
            if cfg.get("a1_street_r15") and cfg.get("a1_winter"):
                mats=scene["materials"]
                mats["r15_bare"]=dict(mats["bj_leaf_masked_dark"],texture_tint_linear=[1.,1.,1.])
            finish_scene(scene, ir.parent, r08=cfg.get('a1_street_r08',False),r09=r09)
            if r09:
                finish_environment(scene,ir.parent,cfg)
                select_normals(scene)
                if cfg.get('a1_street_r10'):
                    scene['r10_meshes']=['beijing_trees','beijing_roads','beijing_etown_buildings',
                                         'beijing_street_furniture','beijing_guardrails','rongjing_station',
                                         'r06_glazing_station','r06_glazing_mall']
            if cfg.get("a1_street_r11"):
                from autosim2.citygen.districts.beijing_assets.a1_r11_showroom import add_parked
                from autosim2.citygen.ue_scripts.a1_atmosphere import PROFILES
                add_parked(scene)
                mats=scene["materials"]
                mats["station_louver_red_clean"].update(base_color=[.48,.254,.186],metallic=.26,roughness=.44)
                mats["station_louver_red_baffle"].update(base_color=[.435,.235,.184],metallic=.19,roughness=.54)
                scene["lighting"].update(PROFILES["haze"])
                scene["lighting"].update(fog_density=.021,fill_intensity=1.29,sun_azimuth_deg=229.)
                scene["r11_meshes"]=scene["r10_meshes"]+[m["id"] for m in scene["custom_meshes"] if m["id"].startswith("R08_Figure_")]
            if cfg.get("a1_street_r12"):
                from autosim2.citygen.districts.beijing_assets.a1_r12_traffic import add_queue
                from autosim2.citygen.districts.beijing_assets.a1_r12_trim import finish_cars
                add_queue(scene)
                finish_cars(scene,ir.parent)
                scene["r12_meshes"]=[m["id"] for m in scene["custom_meshes"] if m["id"].startswith(("R08_Figure_","R08_Car_"))]
            if cfg.get("a1_street_r13"):
                from autosim2.citygen.districts.beijing_assets.a1_r13_mall import upgrade_mall
                from autosim2.citygen.districts.beijing_assets.a1_r13_skyline import finish_skyline
                from autosim2.citygen.districts.beijing_assets.a1_r13_cycles import upgrade_cycles
                from autosim2.citygen.districts.beijing_assets.a1_r13_median import upgrade_median
                scene["r13_meshes"]=["beijing_street_life","beijing_roads","beijing_trees"]
                upgrade_mall(scene,ir.parent,partition=cfg.get("a1_street_r14",False))
                finish_skyline(scene,ir.parent)
                upgrade_cycles(scene,ir.parent)
                upgrade_median(scene,ir.parent)
                scene["lighting"].update(PROFILES["winter"])
            if cfg.get("a1_street_r14"):
                from autosim2.citygen.districts.beijing_assets.a1_r14_bodywork import finish_bodywork
                from autosim2.citygen.districts.beijing_assets.a1_r14_bus import finish_bus
                from autosim2.citygen.districts.beijing_assets.a1_r14_commuters import finish_commuters
                from autosim2.citygen.districts.beijing_assets.a1_r14_promenade import add_promenade
                scene.setdefault("r14_meshes",[]).append("beijing_street_life")
                scene["r14_static_commuters"]=True
                finish_bodywork(scene,ir.parent)
                finish_bus(scene,ir.parent)
                finish_commuters(scene,ir.parent,neck_fit=cfg.get("a1_street_r15",False))
                add_promenade(scene)
            if cfg.get("a1_street_r15"):
                from autosim2.citygen.districts.beijing_assets.a1_r15_rail import finish_rail
                from autosim2.citygen.districts.beijing_assets.a1_r15_stone import finish_stone
                from autosim2.citygen.districts.beijing_assets.a1_r15_station import finish_station
                from autosim2.citygen.districts.beijing_assets.a1_r15_district import finish_district
                scene["r15_meshes"]=["beijing_etown_buildings","beijing_trees"]
                scene["r15_meshes"].extend(m["id"] for m in scene["custom_meshes"]
                                         if m["id"].startswith("R14_WaitModel_") or m["id"].endswith("_torso"))
                finish_rail(scene,ir.parent)
                finish_station(scene,ir.parent,r20=bool(cfg.get("a1_street_r20")))
                finish_stone(scene,ir.parent)
                finish_district(scene,ir.parent,cfg.get("a1_winter"))
                if "r14_teal" in scene["materials"]:
                    scene["materials"]["r14_teal"]["base_color"]=[.085,.32,.49]
            if cfg.get("a1_street_r16"):
                from autosim2.citygen.districts.beijing_assets.a1_r16_sections import finish_sections
                from autosim2.citygen.districts.beijing_assets.a1_r16_frontage import finish_frontage
                from autosim2.citygen.districts.beijing_assets.a1_r16_ped import finish_people
                from autosim2.citygen.districts.beijing_assets.a1_r16_rider import finish_rider
                from autosim2.citygen.districts.beijing_assets.a1_r16_lane import add_riders
                from autosim2.citygen.districts.beijing_assets.a1_r16_grain import finish_grain
                finish_sections(scene,ir.parent)
                finish_frontage(scene,ir.parent)
                finish_people(scene,ir.parent)
                finish_rider(scene,ir.parent)
                add_riders(scene)
                finish_grain(scene,ir.parent)
                scene['lighting'].update(PROFILES['clear'])
                scene["dolly_delta"]=[16.8,13.1]
            if cfg.get("a1_street_r17"):
                from autosim2.citygen.districts.beijing_assets.a1_r17_portal import finish_portal
                from autosim2.citygen.districts.beijing_assets.a1_r17_evergreen import finish_evergreen
                from autosim2.citygen.districts.beijing_assets.a1_r17_metro import finish_metro
                from autosim2.citygen.districts.beijing_assets.a1_r17_arrival import add_arrival
                finish_portal(scene,ir.parent)
                finish_evergreen(scene,ir.parent)
                finish_metro(scene,ir.parent)
                add_arrival(scene)
                from autosim2.citygen.districts.beijing_assets.a1_r17_wheels import finish_wheels
                from autosim2.citygen.districts.beijing_assets.a1_r17_curbs import finish_curbs
                finish_wheels(scene,ir.parent)
                finish_curbs(scene,ir.parent)
            if cfg.get("a1_street_r18"):
                from autosim2.citygen.districts.beijing_assets.a1_r18_skyline import finish_skyline
                from autosim2.citygen.districts.beijing_assets.a1_r18_coats import finish_coats
                from autosim2.citygen.districts.beijing_assets.a1_r18_van import finish_van
                from autosim2.citygen.districts.beijing_assets.a1_r18_flow import finish_flow
                from autosim2.citygen.districts.beijing_assets.a1_r18_signals import finish_signals
                finish_skyline(scene,ir.parent)
                finish_coats(scene,ir.parent)
                finish_van(scene,ir.parent)
                finish_flow(scene)
                finish_signals(scene,ir.parent,refuge=bool(cfg.get("a1_street_r19")))
                if "R17_WinterGardens" in scene.get("r17_meshes",[]):
                    scene["nanite_meshes"].append("R17_WinterGardens")
                    scene["r18_meshes"].append("R17_WinterGardens")
                if cfg.get("a1_street_r19"):
                    from autosim2.citygen.districts.beijing_assets.a1_r19_crown import finish_crown
                    from autosim2.citygen.districts.beijing_assets.a1_r19_service import finish_service
                    from autosim2.citygen.districts.beijing_assets.a1_r19_sweeper import finish_sweeper
                    from autosim2.citygen.districts.beijing_assets.a1_r19_frontage import finish_frontage
                    from autosim2.citygen.districts.beijing_assets.a1_r19_cleaner import finish_cleaner
                    finish_crown(scene,ir.parent)
                    finish_service(scene,ir.parent)
                    finish_sweeper(scene,ir.parent)
                    finish_frontage(scene,ir.parent)
                    finish_cleaner(scene,ir.parent)
                if cfg.get("a1_street_r20"):
                    from autosim2.citygen.districts.beijing_assets.a1_r20_station import finish_station_move
                    from autosim2.citygen.districts.beijing_assets.a1_r20_alignment import finish_alignment
                    from autosim2.citygen.districts.beijing_assets.a1_r20_shuttle import finish_shuttle
                    from autosim2.citygen.districts.beijing_assets.a1_r20_delivery import finish_delivery
                    finish_station_move(scene)
                    finish_alignment(scene,ir.parent,cfg["a1_station_offset_m"])
                    scene["r20_meshes"].extend(["rongjing_station","r06_glazing_station"])
                    finish_shuttle(scene,ir.parent)
                    finish_delivery(scene,ir.parent)
                if cfg.get("a1_street_r21"):
                    from autosim2.citygen.districts.beijing_assets.a1_r21_horizon import finish_horizon
                    from autosim2.citygen.districts.beijing_assets.a1_r21_street_trees import finish_street_trees
                    from autosim2.citygen.districts.beijing_assets.a1_r21_walkers import register_walkers
                    finish_horizon(scene,ir.parent)
                    finish_street_trees(scene,ir.parent)
                    register_walkers(scene)
                if cfg.get("a1_street_r22"):
                    from autosim2.citygen.districts.beijing_assets.a1_r22_road import finish_road
                    from autosim2.citygen.districts.beijing_assets.a1_r22_plants import finish_gardens
                    from autosim2.citygen.districts.beijing_assets.a1_r22_parking import finish_parking
                    from autosim2.citygen.districts.beijing_assets.a1_r22_mall import finish_mall
                    from autosim2.citygen.districts.beijing_assets.a1_r22_traffic import finish_traffic
                    from autosim2.citygen.districts.beijing_assets.a1_r22_twigs import finish_twigs
                    finish_road(scene,ir.parent)
                    finish_gardens(scene,ir.parent)
                    finish_twigs(scene,ir.parent)
                    finish_mall(scene,ir.parent)
                    finish_traffic(scene,ir.parent)
                    finish_parking(scene,ir.parent)
                if cfg.get("a1_street_r23"):
                    from autosim2.citygen.districts.beijing_assets.a1_r23_campus import finish_campus
                    from autosim2.citygen.districts.beijing_assets.a1_r23_visitors import finish_visitors
                    from autosim2.citygen.districts.beijing_assets.a1_r23_overpass import finish_overpass
                    from autosim2.citygen.districts.beijing_assets.a1_r23_gaze import finish_gaze
                    finish_campus(scene,ir.parent)
                    finish_overpass(scene,ir.parent)
                    finish_visitors(scene,ir.parent)
                    finish_gaze(scene,ir.parent)
                    from autosim2.citygen.districts.beijing_assets.a1_r23_walk import register_detail_views
                    register_detail_views(scene)
                if cfg.get("a1_street_r24"):
                    from autosim2.citygen.districts.beijing_assets.a1_r24_racks import finish_racks
                    from autosim2.citygen.districts.beijing_assets.a1_r24_girder import finish_girder
                    from autosim2.citygen.districts.beijing_assets.a1_r24_slats import finish_slats
                    from autosim2.citygen.districts.beijing_assets.a1_r24_angles import finish_angles
                    finish_racks(scene,ir.parent)
                    finish_girder(scene,ir.parent)
                    finish_slats(scene,ir.parent)
                    finish_angles(scene,ir.parent)
                if cfg.get("a1_street_r25"):
                    from autosim2.citygen.districts.beijing_assets.a1_r25_citywall import finish_citywall
                    from autosim2.citygen.districts.beijing_assets.a1_r25_evergreen import finish_evergreen
                    from autosim2.citygen.districts.beijing_assets.a1_r25_surfaces import finish_surfaces
                    from autosim2.citygen.districts.beijing_assets.a1_r25_verge import finish_verge
                    from autosim2.citygen.districts.beijing_assets.a1_r25_fleet import finish_fleet
                    finish_citywall(scene,ir.parent)
                    finish_evergreen(scene,ir.parent)
                    finish_fleet(scene,ir.parent)
                    finish_surfaces(scene,ir.parent)
                    finish_verge(scene,ir.parent)
                if cfg.get("a1_street_r26"):
                    from autosim2.citygen.districts.beijing_assets.a1_r26_autoglass import finish_autoglass
                    from autosim2.citygen.districts.beijing_assets.a1_r26_streetkit import finish_streetkit
                    from autosim2.citygen.districts.beijing_assets.a1_r26_concourse import finish_concourse
                    finish_autoglass(scene,ir.parent)
                    finish_streetkit(scene,ir.parent)
                    finish_concourse(scene,ir.parent)
                    from autosim2.citygen.districts.beijing_assets.a1_r26_plaza import register_plaza_views
                    # Keep tyre animation and alpha foliage unmodified. Cluster only
                    # the rigid, opaque parking banks and large street assemblies.
                    for mid in [m["id"] for m in scene["custom_meshes"] if m["id"].startswith("R13_Bay_") or m["id"] in ("R24_Racks","R24_GirderDrain","R26_StreetKit")]:
                        if mid not in scene["nanite_meshes"]:
                            scene["nanite_meshes"].append(mid)
                        if mid not in scene["r26_meshes"]:
                            scene["r26_meshes"].append(mid)
                    register_plaza_views(scene)
                if cfg.get("a1_street_r27"):
                    from autosim2.citygen.districts.beijing_assets.a1_r27_stride import finish_stride
                    from autosim2.citygen.districts.beijing_assets.a1_r27_costume import finish_costume
                    from autosim2.citygen.districts.beijing_assets.a1_r27_coach import finish_coach
                    from autosim2.citygen.districts.beijing_assets.a1_r27_traffic import extend_corridor
                    finish_stride(scene,ir.parent)
                    finish_costume(scene,ir.parent)
                    finish_coach(scene,ir.parent)
                    from autosim2.citygen.districts.beijing_assets.a1_r27_grove import partition
                    partition(scene,ir.parent)
                    extend_corridor(scene,ir.parent)
                if cfg.get("a1_street_r28"):
                    from autosim2.citygen.districts.beijing_assets.a1_r28_return import finish_return
                    from autosim2.citygen.districts.beijing_assets.a1_r28_industrial import finish_industrial
                    from autosim2.citygen.districts.beijing_assets.a1_r28_notice import finish_notice
                    from autosim2.citygen.districts.beijing_assets.a1_r28_hongda import finish_hongda
                    from autosim2.citygen.districts.beijing_assets.a1_r28_angles import register_angles
                    finish_return(scene,ir.parent)
                    finish_industrial(scene,ir.parent)
                    finish_notice(scene,ir.parent)
                    finish_hongda(scene,ir.parent)
                    register_angles(scene)
                if cfg.get("a1_street_r29"):
                    from autosim2.citygen.districts.beijing_assets.a1_r29_portrait import finish_portrait
                    from autosim2.citygen.districts.beijing_assets.a1_r29_blink import finish_blink
                    from autosim2.citygen.districts.beijing_assets.a1_r29_auto import finish_auto
                    from autosim2.citygen.districts.beijing_assets.a1_r29_canopy import finish_canopy
                    finish_portrait(scene,ir.parent)
                    finish_blink(scene,ir.parent)
                    finish_auto(scene,ir.parent)
                    finish_canopy(scene,ir.parent)
                if cfg.get("a1_street_r30"):
                    from autosim2.citygen.districts.beijing_assets.a1_r30_directory import finish_directory
                    from autosim2.citygen.districts.beijing_assets.a1_r30_waiters import finish_waiters
                    from autosim2.citygen.districts.beijing_assets.a1_r30_bikes import finish_bikes
                    from autosim2.citygen.districts.beijing_assets.a1_r30_covers import finish_covers
                    finish_directory(scene,ir.parent)
                    finish_waiters(scene,ir.parent)
                    finish_bikes(scene,ir.parent)
                    finish_covers(scene,ir.parent)
                if cfg.get("a1_street_r31"):
                    from autosim2.citygen.districts.beijing_assets.a1_r31_paving import finish_paving
                    from autosim2.citygen.districts.beijing_assets.a1_r31_rails import finish_rails
                    from autosim2.citygen.districts.beijing_assets.a1_r31_podium import finish_podium
                    from autosim2.citygen.districts.beijing_assets.a1_r31_gallery import finish_gallery
                    finish_paving(scene,ir.parent)
                    finish_rails(scene,ir.parent)
                    finish_podium(scene,ir.parent)
                    finish_gallery(scene,ir.parent)
                if cfg.get("a1_street_r32"):
                    from autosim2.citygen.districts.beijing_assets.a1_r32_haunch import finish_haunch
                    from autosim2.citygen.districts.beijing_assets.a1_r32_roots import finish_roots
                    from autosim2.citygen.districts.beijing_assets.a1_r32_gait import finish_gait
                    from autosim2.citygen.districts.beijing_assets.a1_r32_tactile import finish_tactile
                    finish_haunch(scene,ir.parent)
                    finish_roots(scene,ir.parent)
                    finish_gait(scene,ir.parent)
                    from autosim2.citygen.districts.beijing_assets.a1_r32_treecells import finish_treecells
                    finish_treecells(scene,ir.parent)
                    finish_tactile(scene,ir.parent)
                if cfg.get("a1_street_r33"):
                    from autosim2.citygen.districts.beijing_assets.a1_r33_letters import finish_letters
                    from autosim2.citygen.districts.beijing_assets.a1_r33_scooters import finish_scooters
                    from autosim2.citygen.districts.beijing_assets.a1_r33_fabric import finish_fabric
                    from autosim2.citygen.districts.beijing_assets.a1_r33_plaza import finish_plaza
                    from autosim2.citygen.districts.beijing_assets.a1_r33_angles import finish_angles
                    finish_letters(scene,ir.parent)
                    finish_scooters(scene,ir.parent)
                    finish_fabric(scene,ir.parent)
                    finish_plaza(scene,ir.parent)
                    finish_angles(scene,ir.parent)
                if cfg.get("a1_street_r34"):
                    from autosim2.citygen.districts.beijing_assets.a1_r34_skylight import finish_skylight
                    from autosim2.citygen.districts.beijing_assets.a1_r34_side import finish_side
                    from autosim2.citygen.districts.beijing_assets.a1_r34_wear import finish_wear
                    from autosim2.citygen.districts.beijing_assets.a1_r34_bark import finish_bark
                    finish_skylight(scene,ir.parent)
                    finish_side(scene,ir.parent)
                    finish_wear(scene,ir.parent)
                    finish_bark(scene,ir.parent)
                if cfg.get("a1_street_r35"):
                    from autosim2.citygen.districts.beijing_assets.a1_r35_optics import finish_optics
                    from autosim2.citygen.districts.beijing_assets.a1_r35_enamel import finish_enamel
                    from autosim2.citygen.districts.beijing_assets.a1_r35_hands import finish_hands
                    from autosim2.citygen.districts.beijing_assets.a1_r35_portraits import finish_portraits
                    finish_optics(scene,ir.parent)
                    finish_enamel(scene,ir.parent)
                    finish_hands(scene,ir.parent)
                    finish_portraits(scene,ir.parent)
                if cfg.get("a1_street_r36"):
                    from autosim2.citygen.districts.beijing_assets.a1_r36_gaze import finish_gaze
                    from autosim2.citygen.districts.beijing_assets.a1_r36_fins import finish_fins
                    from autosim2.citygen.districts.beijing_assets.a1_r36_towers import finish_towers
                    from autosim2.citygen.districts.beijing_assets.a1_r36_meeting import finish_meeting
                    from autosim2.citygen.districts.beijing_assets.a1_r36_divider import finish_divider
                    finish_gaze(scene,ir.parent)
                    finish_fins(scene,ir.parent)
                    finish_towers(scene,ir.parent)
                    finish_meeting(scene,ir.parent)
                    finish_divider(scene,ir.parent)
                if cfg.get("a1_street_r37"):
                    from autosim2.citygen.districts.beijing_assets.a1_r37_interior import finish_interior
                    from autosim2.citygen.districts.beijing_assets.a1_r37_bays import finish_bays
                    from autosim2.citygen.districts.beijing_assets.a1_r37_arcade import finish_arcade
                    from autosim2.citygen.districts.beijing_assets.a1_r37_busglass import finish_busglass
                    from autosim2.citygen.districts.beijing_assets.a1_r37_fare import finish_fare
                    from autosim2.citygen.districts.beijing_assets.a1_r37_shadow import finish_shadow
                    finish_interior(scene,ir.parent)
                    finish_bays(scene,ir.parent)
                    finish_arcade(scene,ir.parent)
                    finish_busglass(scene,ir.parent)
                    finish_fare(scene,ir.parent)
                    finish_shadow(scene,ir.parent)
                if cfg.get("a1_street_r38"):
                    from autosim2.citygen.districts.beijing_assets.a1_r38_crossers import finish_crossers
                    from autosim2.citygen.districts.beijing_assets.a1_r38_pier import finish_pier
                    from autosim2.citygen.districts.beijing_assets.a1_r38_curbcars import finish_curbcars
                    finish_crossers(scene,ir.parent)
                    finish_pier(scene,ir.parent)
                    finish_curbcars(scene,ir.parent)
                if cfg.get("a1_street_r39"):
                    from autosim2.citygen.districts.beijing_assets.a1_r39_stride import finish_stride
                    from autosim2.citygen.districts.beijing_assets.a1_r39_north import finish_north
                    from autosim2.citygen.districts.beijing_assets.a1_r39_sightlines import finish_sightlines
                    from autosim2.citygen.districts.beijing_assets.a1_r39_backdrop import finish_backdrop
                    finish_stride(scene,ir.parent)
                    finish_north(scene,ir.parent)
                    finish_sightlines(scene,ir.parent)
                    finish_backdrop(scene,ir.parent)
                if cfg.get("a1_street_r40"):
                    from autosim2.citygen.districts.beijing_assets.a1_r40_faces import finish_faces
                    from autosim2.citygen.districts.beijing_assets.a1_r40_barriers import finish_barriers
                    from autosim2.citygen.districts.beijing_assets.a1_r40_forecourt import finish_forecourt
                    from autosim2.citygen.districts.beijing_assets.a1_r40_parkfinish import finish_parkfinish
                    finish_faces(scene,ir.parent)
                    finish_barriers(scene,ir.parent)
                    finish_forecourt(scene,ir.parent)
                    finish_parkfinish(scene,ir.parent)
                if cfg.get("a1_street_r41"):
                    from autosim2.citygen.districts.beijing_assets.a1_r41_galleria import finish_galleria
                    from autosim2.citygen.districts.beijing_assets.a1_r41_needles import finish_needles
                    from autosim2.citygen.districts.beijing_assets.a1_r41_tailoring import finish_tailoring
                    from autosim2.citygen.districts.beijing_assets.a1_r41_brakes import finish_brakes
                    finish_galleria(scene,ir.parent)
                    finish_needles(scene,ir.parent)
                    finish_tailoring(scene,ir.parent)
                    finish_brakes(scene,ir.parent)
                if cfg.get("a1_street_r42"):
                    from autosim2.citygen.districts.beijing_assets.a1_r42_podium import finish_podium
                    from autosim2.citygen.districts.beijing_assets.a1_r42_sidewalk import finish_sidewalk
                    from autosim2.citygen.districts.beijing_assets.a1_r42_cornerblock import finish_cornerblock
                    from autosim2.citygen.districts.beijing_assets.a1_r42_trike import finish_trike
                    finish_podium(scene,ir.parent)
                    finish_sidewalk(scene,ir.parent)
                    finish_cornerblock(scene,ir.parent)
                    finish_trike(scene,ir.parent)
                if cfg.get("a1_street_r43"):
                    from autosim2.citygen.districts.beijing_assets.a1_r43_median import finish_median
                    from autosim2.citygen.districts.beijing_assets.a1_r43_horizon import finish_horizon
                    from autosim2.citygen.districts.beijing_assets.a1_r43_outerwear import finish_outerwear
                    from autosim2.citygen.districts.beijing_assets.a1_r43_frontcourt import finish_frontcourt
                    finish_median(scene,ir.parent)
                    finish_horizon(scene,ir.parent)
                    finish_outerwear(scene,ir.parent)
                    finish_frontcourt(scene,ir.parent)
                if cfg.get("a1_street_r44"):
                    from autosim2.citygen.districts.beijing_assets.a1_r44_docks import finish_docks
                    from autosim2.citygen.districts.beijing_assets.a1_r44_sweeper import finish_sweeper as finish_sweeper_r44
                    from autosim2.citygen.districts.beijing_assets.a1_r44_expression import finish_expression
                    from autosim2.citygen.districts.beijing_assets.a1_r44_shadow import finish_shadow as finish_shadow_r44
                    from autosim2.citygen.districts.beijing_assets.a1_r44_daylight import finish_daylight
                    finish_docks(scene,ir.parent)
                    finish_sweeper_r44(scene,ir.parent)
                    finish_expression(scene,ir.parent)
                    finish_shadow_r44(scene,ir.parent)
                    finish_daylight(scene,ir.parent)
                if cfg.get("a1_street_r45"):
                    from autosim2.citygen.districts.beijing_assets.a1_r45_stationfinish import finish_stationfinish
                    from autosim2.citygen.districts.beijing_assets.a1_r45_crosswear import finish_crosswear
                    from autosim2.citygen.districts.beijing_assets.a1_r45_waiting import finish_waiting
                    from autosim2.citygen.districts.beijing_assets.a1_r45_bays import finish_bays as finish_bays_r45
                    finish_stationfinish(scene,ir.parent)
                    finish_crosswear(scene,ir.parent)
                    finish_waiting(scene,ir.parent)
                    finish_bays_r45(scene,ir.parent)
                if cfg.get("a1_street_r46"):
                    from autosim2.citygen.districts.beijing_assets.a1_r46_asphalt import finish_asphalt
                    from autosim2.citygen.districts.beijing_assets.a1_r46_walkbridge import finish_walkbridge
                    from autosim2.citygen.districts.beijing_assets.a1_r46_eyewear import finish_eyewear
                    finish_asphalt(scene,ir.parent)
                    finish_walkbridge(scene,ir.parent)
                    finish_eyewear(scene,ir.parent)
                if cfg.get("a1_street_r47"):
                    from autosim2.citygen.districts.beijing_assets.a1_r47_avenue import finish_avenue
                    from autosim2.citygen.districts.beijing_assets.a1_r47_flank import finish_flank
                    from autosim2.citygen.districts.beijing_assets.a1_r47_cabins import finish_cabins
                    from autosim2.citygen.districts.beijing_assets.a1_r47_features import finish_features
                    finish_avenue(scene,ir.parent)
                    finish_flank(scene,ir.parent)
                    finish_cabins(scene,ir.parent)
                    finish_features(scene,ir.parent)
                if cfg.get("a1_street_r48"):
                    from autosim2.citygen.districts.beijing_assets.a1_r48_viaduct import finish_viaduct
                    from autosim2.citygen.districts.beijing_assets.a1_r48_planters import finish_planters
                    from autosim2.citygen.districts.beijing_assets.a1_r48_grip import finish_grip
                    from autosim2.citygen.districts.beijing_assets.a1_r48_sidebays import finish_sidebays
                    finish_viaduct(scene,ir.parent)
                    finish_planters(scene,ir.parent)
                    finish_grip(scene,ir.parent)
                    finish_sidebays(scene,ir.parent)
                if cfg.get("a1_street_r49"):
                    from autosim2.citygen.districts.beijing_assets.a1_r49_stationlight import finish_stationlight
                    from autosim2.citygen.districts.beijing_assets.a1_r49_crossingtrees import finish_crossingtrees
                    from autosim2.citygen.districts.beijing_assets.a1_r49_crosshead import finish_crosshead
                    from autosim2.citygen.districts.beijing_assets.a1_r49_commuters import finish_commuters
                    finish_stationlight(scene,ir.parent)
                    finish_crossingtrees(scene,ir.parent)
                    finish_crosshead(scene,ir.parent)
                    finish_commuters(scene,ir.parent)
                if cfg.get("a1_street_r50"):
                    from autosim2.citygen.districts.beijing_assets.a1_r50_eyefilm import finish_eyefilm
                    from autosim2.citygen.districts.beijing_assets.a1_r50_lipform import finish_lipform
                    from autosim2.citygen.districts.beijing_assets.a1_r50_coat import finish_coat
                    from autosim2.citygen.districts.beijing_assets.a1_r50_racklife import finish_racklife
                    from autosim2.citygen.districts.beijing_assets.a1_r50_wintersun import finish_wintersun
                    finish_eyefilm(scene,ir.parent)
                    finish_lipform(scene,ir.parent)
                    finish_coat(scene,ir.parent)
                    finish_racklife(scene,ir.parent)
                    finish_wintersun(scene,ir.parent)
                if cfg.get("a1_street_r51"):
                    from autosim2.citygen.districts.beijing_assets.a1_r51_pierglass import finish_pierglass
                    from autosim2.citygen.districts.beijing_assets.a1_r51_cyclefence import finish_cyclefence
                    from autosim2.citygen.districts.beijing_assets.a1_r51_courier import finish_courier
                    from autosim2.citygen.districts.beijing_assets.a1_r51_skinfold import finish_skinfold
                    from autosim2.citygen.districts.beijing_assets.a1_r51_refugepaint import finish_refugepaint
                    finish_pierglass(scene,ir.parent)
                    finish_cyclefence(scene,ir.parent)
                    finish_courier(scene,ir.parent)
                    finish_skinfold(scene,ir.parent)
                    finish_refugepaint(scene,ir.parent)
                if cfg.get("a1_street_r52"):
                    from autosim2.citygen.districts.beijing_assets.a1_r52_winterbed import finish_winterbed
                    from autosim2.citygen.districts.beijing_assets.a1_r52_portal import finish_portal
                    from autosim2.citygen.districts.beijing_assets.a1_r52_servicecart import finish_servicecart
                    from autosim2.citygen.districts.beijing_assets.a1_r52_drywear import finish_drywear
                    finish_winterbed(scene,ir.parent)
                    finish_portal(scene,ir.parent)
                    finish_servicecart(scene,ir.parent)
                    finish_drywear(scene,ir.parent)
                if cfg.get("a1_street_r53"):
                    from autosim2.citygen.districts.beijing_assets.a1_r53_mallveil import finish_mallveil
                    from autosim2.citygen.districts.beijing_assets.a1_r53_treewash import finish_treewash
                    from autosim2.citygen.districts.beijing_assets.a1_r53_crossers import finish_crossers
                    from autosim2.citygen.districts.beijing_assets.a1_r53_guides import finish_guides
                    finish_mallveil(scene,ir.parent)
                    finish_treewash(scene,ir.parent)
                    finish_crossers(scene,ir.parent)
                    finish_guides(scene,ir.parent)
                if cfg.get("a1_street_r54"):
                    from autosim2.citygen.districts.beijing_assets.a1_r54_shadowcast import finish_shadowcast
                    from autosim2.citygen.districts.beijing_assets.a1_r54_clump import finish_clump
                    from autosim2.citygen.districts.beijing_assets.a1_r54_gantry import finish_gantry
                    from autosim2.citygen.districts.beijing_assets.a1_r54_delivery import finish_delivery
                    from autosim2.citygen.districts.beijing_assets.a1_r54_curblens import finish_curblens
                    finish_shadowcast(scene,ir.parent)
                    finish_clump(scene,ir.parent)
                    finish_gantry(scene,ir.parent)
                    finish_delivery(scene,ir.parent)
                    finish_curblens(scene,ir.parent)
                if cfg.get("a1_street_r55"):
                    from autosim2.citygen.districts.beijing_assets.a1_r55_drivers import finish_drivers
                    from autosim2.citygen.districts.beijing_assets.a1_r55_louvres import finish_louvres
                    from autosim2.citygen.districts.beijing_assets.a1_r55_backlane import finish_backlane
                    from autosim2.citygen.districts.beijing_assets.a1_r55_carfinish import finish_carfinish
                    finish_drivers(scene,ir.parent)
                    finish_louvres(scene,ir.parent)
                    finish_backlane(scene,ir.parent)
                    finish_carfinish(scene,ir.parent)
                if cfg.get("a1_street_r56"):
                    from autosim2.citygen.districts.beijing_assets.a1_r56_coachcab import finish_coachcab
                    from autosim2.citygen.districts.beijing_assets.a1_r56_baffles import finish_baffles
                    from autosim2.citygen.districts.beijing_assets.a1_r56_shelterbelt import finish_shelterbelt
                    from autosim2.citygen.districts.beijing_assets.a1_r56_wings import finish_wings
                    from autosim2.citygen.districts.beijing_assets.a1_r56_lanekit import finish_lanekit
                    finish_coachcab(scene,ir.parent)
                    finish_baffles(scene,ir.parent)
                    finish_shelterbelt(scene,ir.parent)
                    finish_wings(scene,ir.parent)
                    finish_lanekit(scene,ir.parent)
                if cfg.get("a1_street_r57"):
                    from autosim2.citygen.districts.beijing_assets.a1_r57_antiglare import finish_antiglare
                    from autosim2.citygen.districts.beijing_assets.a1_r57_cabtrim import finish_cabtrim
                    from autosim2.citygen.districts.beijing_assets.a1_r57_courtyard import finish_courtyard
                    from autosim2.citygen.districts.beijing_assets.a1_r57_medianpaint import finish_medianpaint
                    finish_antiglare(scene,ir.parent)
                    finish_cabtrim(scene,ir.parent)
                    finish_courtyard(scene,ir.parent)
                    finish_medianpaint(scene,ir.parent)
                if cfg.get("a1_street_r58"):
                    from autosim2.citygen.districts.beijing_assets.a1_r58_gatepass import finish_gatepass
                    from autosim2.citygen.districts.beijing_assets.a1_r58_hinges import finish_hinges
                    from autosim2.citygen.districts.beijing_assets.a1_r58_plazaedge import finish_plazaedge
                    from autosim2.citygen.districts.beijing_assets.a1_r58_folded import finish_folded
                    from autosim2.citygen.districts.beijing_assets.a1_r58_counter import finish_counter
                    finish_gatepass(scene,ir.parent)
                    finish_hinges(scene,ir.parent)
                    finish_plazaedge(scene,ir.parent)
                    finish_folded(scene,ir.parent)
                    finish_counter(scene,ir.parent)
                if cfg.get("a1_street_r59"):
                    from autosim2.citygen.districts.beijing_assets.a1_r59_commuters import finish_commuters as finish_plaza_pair
                    from autosim2.citygen.districts.beijing_assets.a1_r59_canopy import finish_canopy as finish_canopy_clusters
                    from autosim2.citygen.districts.beijing_assets.a1_r59_retailreturn import finish_retailreturn
                    from autosim2.citygen.districts.beijing_assets.a1_r59_reseal import finish_reseal
                    finish_plaza_pair(scene,ir.parent)
                    finish_canopy_clusters(scene,ir.parent)
                    finish_retailreturn(scene,ir.parent)
                    finish_reseal(scene,ir.parent)
                if cfg.get("a1_street_r60"):
                    from autosim2.citygen.districts.beijing_assets.a1_r60_screenparts import finish_screenparts
                    from autosim2.citygen.districts.beijing_assets.a1_r60_hedgerow import finish_hedgerow
                    from autosim2.citygen.districts.beijing_assets.a1_r60_passers import finish_passers
                    from autosim2.citygen.districts.beijing_assets.a1_r60_stationcoat import finish_stationcoat
                    from autosim2.citygen.districts.beijing_assets.a1_r60_carriages import finish_carriages
                    finish_screenparts(scene,ir.parent)
                    finish_hedgerow(scene,ir.parent)
                    finish_passers(scene,ir.parent)
                    finish_stationcoat(scene,ir.parent)
                    finish_carriages(scene,ir.parent)
                if cfg.get("a1_street_r61"):
                    from autosim2.citygen.districts.beijing_assets.a1_r61_officecourt import finish_officecourt
                    from autosim2.citygen.districts.beijing_assets.a1_r61_saloons import finish_saloons
                    from autosim2.citygen.districts.beijing_assets.a1_r61_sidelife import finish_sidelife
                    from autosim2.citygen.districts.beijing_assets.a1_r61_tyrework import finish_tyrework
                    finish_officecourt(scene,ir.parent)
                    finish_saloons(scene,ir.parent)
                    finish_sidelife(scene,ir.parent)
                    finish_tyrework(scene,ir.parent)
                if cfg.get("a1_street_r62"):
                    from autosim2.citygen.districts.beijing_assets.a1_r62_windhair import finish_windhair
                    from autosim2.citygen.districts.beijing_assets.a1_r62_privetbank import finish_privetbank
                    from autosim2.citygen.districts.beijing_assets.a1_r62_shopglass import finish_shopglass
                    from autosim2.citygen.districts.beijing_assets.a1_r62_coping import finish_coping
                    finish_windhair(scene,ir.parent)
                    finish_privetbank(scene,ir.parent)
                    finish_shopglass(scene,ir.parent)
                    finish_coping(scene,ir.parent)
                if cfg.get("a1_street_r63"):
                    from autosim2.citygen.districts.beijing_assets.a1_r63_gateface import finish_gateface
                    from autosim2.citygen.districts.beijing_assets.a1_r63_cabintrim import finish_cabintrim
                    from autosim2.citygen.districts.beijing_assets.a1_r63_lobbyhall import finish_lobbyhall
                    from autosim2.citygen.districts.beijing_assets.a1_r63_lathe import finish_lathe
                    from autosim2.citygen.districts.beijing_assets.a1_r63_crosspan import finish_crosspan
                    from autosim2.citygen.districts.beijing_assets.a1_r63_skybalance import finish_skybalance
                    finish_gateface(scene,ir.parent)
                    finish_cabintrim(scene,ir.parent)
                    finish_lobbyhall(scene,ir.parent)
                    finish_lathe(scene,ir.parent)
                    finish_crosspan(scene,ir.parent)
                    finish_skybalance(scene,ir.parent)
                if cfg.get("a1_street_r64"):
                    from autosim2.citygen.districts.beijing_assets.a1_r64_cyclehardware import finish_cyclehardware
                    from autosim2.citygen.districts.beijing_assets.a1_r64_intersectiontrees import finish_intersectiontrees
                    from autosim2.citygen.districts.beijing_assets.a1_r64_cornerlife import finish_cornerlife
                    from autosim2.citygen.districts.beijing_assets.a1_r64_refugerows import finish_refugerows
                    finish_cyclehardware(scene,ir.parent)
                    finish_intersectiontrees(scene,ir.parent)
                    finish_cornerlife(scene,ir.parent)
                    finish_refugerows(scene,ir.parent)
                if cfg.get("a1_street_r65"):
                    from autosim2.citygen.districts.beijing_assets.a1_r65_roadpatina import finish_roadpatina
                    from autosim2.citygen.districts.beijing_assets.a1_r65_treeoutline import finish_treeoutline
                    from autosim2.citygen.districts.beijing_assets.a1_r65_crowdclose import finish_crowdclose
                    from autosim2.citygen.districts.beijing_assets.a1_r65_islandlight import finish_islandlight
                    from autosim2.citygen.districts.beijing_assets.a1_r65_signwalk import finish_signwalk
                    finish_roadpatina(scene,ir.parent)
                    finish_treeoutline(scene,ir.parent)
                    finish_crowdclose(scene,ir.parent)
                    finish_islandlight(scene,ir.parent)
                    finish_signwalk(scene,ir.parent)
                if cfg.get("a1_street_r66"):
                    from autosim2.citygen.districts.beijing_assets.a1_r66_islandreach import finish_islandreach
                    from autosim2.citygen.districts.beijing_assets.a1_r66_straightrail import finish_straightrail
                    from autosim2.citygen.districts.beijing_assets.a1_r66_stopline import finish_stopline
                    finish_islandreach(scene,ir.parent)
                    finish_straightrail(scene,ir.parent)
                    finish_stopline(scene,ir.parent)
                if cfg.get("a1_street_r67"):
                    from autosim2.citygen.districts.beijing_assets.a1_r67_carwindows import finish_carwindows
                    finish_carwindows(scene,ir.parent)
                if cfg.get("a1_street_r68"):
                    from autosim2.citygen.districts.beijing_assets.a1_r68_centerbed import finish_centerbed
                    from autosim2.citygen.districts.beijing_assets.a1_r68_centerrail import finish_centerrail
                    from autosim2.citygen.districts.beijing_assets.a1_r68_turnpaint import finish_turnpaint
                    from autosim2.citygen.districts.beijing_assets.a1_r68_singlehead import finish_singlehead
                    finish_centerbed(scene,ir.parent)
                    finish_centerrail(scene,ir.parent)
                    finish_turnpaint(scene,ir.parent)
                    finish_singlehead(scene,ir.parent)
                if cfg.get("a1_street_r69"):
                    from autosim2.citygen.districts.beijing_assets.a1_r69_platefit import finish_platefit
                    from autosim2.citygen.districts.beijing_assets.a1_r69_courtwinter import finish_courtwinter
                    from autosim2.citygen.districts.beijing_assets.a1_r69_shoppers import finish_shoppers
                    from autosim2.citygen.districts.beijing_assets.a1_r69_entrysigns import finish_entrysigns
                    finish_platefit(scene,ir.parent)
                    finish_courtwinter(scene,ir.parent)
                    finish_shoppers(scene,ir.parent)
                    finish_entrysigns(scene,ir.parent)
                if cfg.get("a1_street_r70"):
                    from autosim2.citygen.districts.beijing_assets.a1_r70_westmast import finish_westmast
                    from autosim2.citygen.districts.beijing_assets.a1_r70_westtowers import finish_westtowers
                    from autosim2.citygen.districts.beijing_assets.a1_r70_privetlight import finish_privetlight
                    from autosim2.citygen.districts.beijing_assets.a1_r70_crosswear import finish_crosswear
                    finish_westmast(scene,ir.parent)
                    finish_westtowers(scene,ir.parent)
                    finish_privetlight(scene,ir.parent)
                    finish_crosswear(scene,ir.parent)
                if cfg.get("a1_street_r71"):
                    from autosim2.citygen.districts.beijing_assets.a1_r71_showglass import finish_showglass
                    from autosim2.citygen.districts.beijing_assets.a1_r71_showcourt import finish_showcourt
                    from autosim2.citygen.districts.beijing_assets.a1_r71_roadpine import finish_roadpine
                    from autosim2.citygen.districts.beijing_assets.a1_r71_lotcars import finish_lotcars
                    from autosim2.citygen.districts.beijing_assets.a1_r71_lobbywash import finish_lobbywash
                    finish_showglass(scene,ir.parent)
                    finish_showcourt(scene,ir.parent)
                    finish_roadpine(scene,ir.parent)
                    finish_lotcars(scene,ir.parent)
                    finish_lobbywash(scene,ir.parent)
                if cfg.get("a1_street_r72"):
                    from autosim2.citygen.districts.beijing_assets.a1_r72_beamline import finish_beamline
                    from autosim2.citygen.districts.beijing_assets.a1_r72_curbtree import finish_curbtree
                    from autosim2.citygen.districts.beijing_assets.a1_r72_crosspair import finish_crosspair
                    from autosim2.citygen.districts.beijing_assets.a1_r72_stance import finish_stance
                    from autosim2.citygen.districts.beijing_assets.a1_r72_gutter import finish_gutter
                    from autosim2.citygen.districts.beijing_assets.a1_r72_westeye import finish_westeye
                    finish_beamline(scene,ir.parent)
                    finish_curbtree(scene,ir.parent)
                    finish_crosspair(scene,ir.parent)
                    finish_stance(scene,ir.parent)
                    finish_gutter(scene,ir.parent)
                    finish_westeye(scene,ir.parent)
                if cfg.get("a1_street_r73"):
                    from autosim2.citygen.districts.beijing_assets.a1_r73_dealerglass import finish_dealerglass
                    from autosim2.citygen.districts.beijing_assets.a1_r73_salespad import finish_salespad
                    from autosim2.citygen.districts.beijing_assets.a1_r73_roots import finish_roots
                    from autosim2.citygen.districts.beijing_assets.a1_r73_stairside import finish_stairside
                    from autosim2.citygen.districts.beijing_assets.a1_r73_ebike import finish_ebike
                    finish_dealerglass(scene,ir.parent)
                    finish_salespad(scene,ir.parent)
                    finish_roots(scene,ir.parent)
                    finish_stairside(scene,ir.parent)
                    finish_ebike(scene,ir.parent)
                if cfg.get("a1_street_r74"):
                    from autosim2.citygen.districts.beijing_assets.a1_r74_sidehall import finish_sidehall
                    from autosim2.citygen.districts.beijing_assets.a1_r74_servicefleet import finish_servicefleet
                    from autosim2.citygen.districts.beijing_assets.a1_r74_draincells import finish_draincells
                    from autosim2.citygen.districts.beijing_assets.a1_r74_hongdablade import finish_hongdablade
                    finish_sidehall(scene,ir.parent)
                    finish_servicefleet(scene,ir.parent)
                    finish_draincells(scene,ir.parent)
                    finish_hongdablade(scene,ir.parent)
                textures = {t["id"] for t in scene["textures"]}
                for mid, spec in scene["materials"].items():
                    if spec.get("roughness_texture_id") and not all(
                            spec.get(k) in textures for k in
                            ("texture_id", "normal_texture_id", "roughness_texture_id")):
                        raise ValueError(f"Incomplete PBR texture set for {mid}")
        save(ir, scene)
        meta = read(manifest)
        meta["ue_map_path"] = f'/Game/CityGen/{lane}/Maps/{scene["level_name"]}'
        save(manifest, meta)
    return lane, out, ir, scene


def write_batch_manifest_and_camera(
    dest: Path,
    scene: dict,
    switches: dict,
    map_sha: str,
    scene_sha: str,
    wide_records: dict[str, dict] | None = None,
    cal_records: dict[str, dict] | None = None,
    wide_job_id: str | None = None,
    cal_job_id: str | None = None,
    walk_record: dict | None = None,
    supersample_wide: int = 2,
    supersample_cal: int = 2,
    log_paths: list[str] | None = None,
    notes: list[str] | None = None,
):
    dest = assert_writable_dest(dest)
    dest.mkdir(parents=True, exist_ok=True)
    manifest_path = dest / "manifest.json"
    prev = read(manifest_path) if manifest_path.is_file() else {}

    images_meta = dict(prev.get("images", {}))
    views_wide = list(prev.get("views_wide", []))
    views_extra = list(prev.get("views_extra", []))
    views_cal = list(prev.get("views_calibration", []))

    for v, rec in (wide_records or {}).items():
        shutil.copy2(rec["abs_path"], dest / f"{v}.png")
        copied_sha = digest(dest / f"{v}.png")
        if copied_sha != rec["sha256"]:
            raise RuntimeError(f"Copied SHA mismatch on {v}")
        cat = "extra" if v in EXTRA_DIAG_VIEWS else "wide"
        images_meta[v] = dict(
            category=cat,
            source_path=rec["source_path"],
            sha256=copied_sha,
            width=rec["width"],
            height=rec["height"],
        )
        if cat == "wide" and v not in views_wide:
            views_wide.append(v)
        elif cat == "extra" and v not in views_extra:
            views_extra.append(v)

    for v, rec in (cal_records or {}).items():
        shutil.copy2(rec["abs_path"], dest / f"{v}.png")
        copied_sha = digest(dest / f"{v}.png")
        if copied_sha != rec["sha256"]:
            raise RuntimeError(f"Copied SHA mismatch on {v}")
        images_meta[v] = dict(
            category="calibration",
            source_path=rec["source_path"],
            sha256=copied_sha,
            width=rec["width"],
            height=rec["height"],
        )
        if v not in views_cal:
            views_cal.append(v)

    logs = list(prev.get("log_paths", []))
    for lp in (log_paths or []):
        if lp and lp not in logs:
            logs.append(lp)

    manifest_data = dict(
        batch_dir=dest.relative_to(ROOT).as_posix(),
        updated_utc=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        wide_job_id=wide_job_id or prev.get("wide_job_id"),
        calibration_job_id=cal_job_id or prev.get("calibration_job_id"),
        walk_job_id=(walk_record or {}).get("job_id") or prev.get("walk_job_id"),
        views_wide=views_wide,
        views_calibration=views_cal,
        views_extra=views_extra,
        parameters=dict(
            wide_resolution=[1920, 1080],
            calibration_resolution=[960, 720],
            supersample_wide=supersample_wide,
            supersample_calibration=supersample_cal,
            lighting=scene.get("lighting", {}),
        ),
        switches=switches,
        map_sha256=map_sha,
        scene_sha256=scene_sha,
        images=images_meta,
        walk=walk_record or prev.get("walk"),
        log_paths=logs,
        notes=notes if notes is not None else prev.get("notes", []),
    )
    save(manifest_path, manifest_data)

    # Also write coordinator-compatible camera.json (required by tools/v3/a1_paving.py --candidate <dir>)
    cams_all = {c["id"]: c for c in scene["cameras"]}
    # Archive every view actually rendered, including new diagnostic angles.
    present_cam_ids = [v for v in images_meta if v in cams_all]
    for cid in CALIBRATION_VIEWS:
        if cid in cams_all and cid not in present_cam_ids:
            present_cam_ids.insert(0, cid)
    cam_meta = dict(
        cameras={k: cams_all[k] for k in present_cam_ids},
        lighting=scene.get("lighting", {}),
        switches=switches,
        map_sha256=map_sha,
        scene_sha256=scene_sha,
        images={k: v["sha256"] for k, v in images_meta.items()},
        wide_job=wide_job_id or prev.get("wide_job_id"),
        calibration_job=cal_job_id or prev.get("calibration_job_id"),
        supersample=supersample_cal,
    )
    save(dest / "camera.json", cam_meta)
    return manifest_data


def capture_r04_calibration(dest_dir: Path, cal_views: list[str] | None = None, supersample: int = 2):
    """Read-only 4:3 calibration replay into an isolated render job & batch folder (never touches R01-R03 or day/*.png)."""
    dest = assert_writable_dest(Path(dest_dir))
    cal_views = cal_views or list(CALIBRATION_VIEWS)
    day_ir = OUTPUT / "day/city_ir" / TILE / "scene.json"
    resolved_yaml = OUTPUT / "day/resolved.yaml"
    scene = read(day_ir)
    cams_all = {c["id"]: c for c in scene["cameras"]}
    for k in cal_views:
        if k not in cams_all or abs(cams_all[k].get("aspect_ratio", 0) - 4 / 3) > 1e-6:
            raise ValueError(f"Invalid 4:3 calibration camera {k}")

    start_hash = digest(UMAP_FILE)
    scene_hash = digest(day_ir)
    job_id, job_dir = make_job_dir("cal")
    ue_runner.OUTPUTS_DIR = job_dir
    ue_runner.UE_SCRIPT_PATH = ROOT / "tools/ue_beijing.py"
    ue_runner.LOOK_RESOLUTION["final"] = (960, 720)
    os.environ.update(AS2_LANE="A1", AS2_REPLAY="1", AS2_MAP=FINAL)
    report = ue_runner.run_ue_assemble_and_render(day_ir, "final", list(cal_views), supersample, 1200)
    if digest(UMAP_FILE) != start_hash:
        raise RuntimeError("Saved map mutated during read-only calibration capture!")
    if 'shaderplatform="PCD3D_SM6"' not in Path(report["log_path"]).read_text("utf-8", errors="ignore"):
        raise RuntimeError("Expected PCD3D_SM6")

    rep_path = job_dir / "renders" / TILE / "final/render_report.json"
    _, cal_records = verify_and_collect_report_images(rep_path, job_dir, list(cal_views), (960, 720), FINAL)
    resolved_cfg = yaml.safe_load(resolved_yaml.read_text("utf-8")) if resolved_yaml.is_file() else {}
    sw = current_switches(
        cycle_preview=resolved_cfg.get("a1_cycle_preview", True),
        grille_mode=resolved_cfg.get("a1_grille_mode", "r03"),
        paving_mode=resolved_cfg.get("a1_paving_mode", "r03"),
        cycle_lod_mode=resolved_cfg.get("a1_cycle_lod_mode", "r03"),
        tree_preview=resolved_cfg.get("a1_tree_preview") or "off",
    )
    sw["a1_street_r05"] = bool(resolved_cfg.get("a1_street_r05"))
    sw["a1_street_r06"] = bool(resolved_cfg.get("a1_street_r06"))
    sw["a1_street_r07"] = bool(resolved_cfg.get("a1_street_r07"))
    sw["a1_street_r08"] = bool(resolved_cfg.get("a1_street_r08"))
    sw["a1_street_r09"] = bool(resolved_cfg.get("a1_street_r09"))
    sw["a1_street_r10"] = bool(resolved_cfg.get("a1_street_r10"))
    sw["a1_street_r11"] = bool(resolved_cfg.get("a1_street_r11"))
    sw["a1_street_r12"] = bool(resolved_cfg.get("a1_street_r12"))
    sw["a1_street_r13"] = bool(resolved_cfg.get("a1_street_r13"))
    sw["a1_street_r14"] = bool(resolved_cfg.get("a1_street_r14"))
    sw["a1_street_r15"] = bool(resolved_cfg.get("a1_street_r15"))
    sw["a1_street_r16"] = bool(resolved_cfg.get("a1_street_r16"))
    sw["a1_street_r17"] = bool(resolved_cfg.get("a1_street_r17"))
    sw["a1_street_r18"] = bool(resolved_cfg.get("a1_street_r18"))
    sw["a1_street_r19"] = bool(resolved_cfg.get("a1_street_r19"))
    sw["a1_street_r20"] = bool(resolved_cfg.get("a1_street_r20"))
    sw["a1_street_r21"] = bool(resolved_cfg.get("a1_street_r21"))
    sw["a1_street_r22"] = bool(resolved_cfg.get("a1_street_r22"))
    sw["a1_street_r23"] = bool(resolved_cfg.get("a1_street_r23"))
    sw["a1_street_r24"] = bool(resolved_cfg.get("a1_street_r24"))
    sw["a1_street_r25"] = bool(resolved_cfg.get("a1_street_r25"))
    sw["a1_street_r26"] = bool(resolved_cfg.get("a1_street_r26"))
    sw["a1_street_r27"] = bool(resolved_cfg.get("a1_street_r27"))
    sw["a1_street_r28"] = bool(resolved_cfg.get("a1_street_r28"))
    sw["a1_street_r29"] = bool(resolved_cfg.get("a1_street_r29"))
    sw["a1_street_r30"] = bool(resolved_cfg.get("a1_street_r30"))
    sw["a1_street_r31"] = bool(resolved_cfg.get("a1_street_r31"))
    sw["a1_street_r32"] = bool(resolved_cfg.get("a1_street_r32"))
    sw["a1_street_r33"] = bool(resolved_cfg.get("a1_street_r33"))
    sw["a1_street_r34"] = bool(resolved_cfg.get("a1_street_r34"))
    sw["a1_street_r35"] = bool(resolved_cfg.get("a1_street_r35"))
    sw["a1_street_r36"] = bool(resolved_cfg.get("a1_street_r36"))
    sw["a1_street_r37"] = bool(resolved_cfg.get("a1_street_r37"))
    sw["a1_street_r38"] = bool(resolved_cfg.get("a1_street_r38"))
    sw["a1_street_r39"] = bool(resolved_cfg.get("a1_street_r39"))
    sw["a1_street_r40"] = bool(resolved_cfg.get("a1_street_r40"))
    sw["a1_street_r41"] = bool(resolved_cfg.get("a1_street_r41"))
    sw["a1_street_r42"] = bool(resolved_cfg.get("a1_street_r42"))
    sw["a1_street_r43"] = bool(resolved_cfg.get("a1_street_r43"))
    sw["a1_street_r44"] = bool(resolved_cfg.get("a1_street_r44"))
    sw["a1_street_r45"] = bool(resolved_cfg.get("a1_street_r45"))
    sw["a1_street_r46"] = bool(resolved_cfg.get("a1_street_r46"))
    sw["a1_street_r47"] = bool(resolved_cfg.get("a1_street_r47"))
    sw["a1_street_r48"] = bool(resolved_cfg.get("a1_street_r48"))
    sw["a1_street_r49"] = bool(resolved_cfg.get("a1_street_r49"))
    sw["a1_street_r50"] = bool(resolved_cfg.get("a1_street_r50"))
    sw["a1_street_r51"] = bool(resolved_cfg.get("a1_street_r51"))
    sw["a1_street_r52"] = bool(resolved_cfg.get("a1_street_r52"))
    sw["a1_street_r53"] = bool(resolved_cfg.get("a1_street_r53"))
    sw["a1_street_r54"] = bool(resolved_cfg.get("a1_street_r54"))
    sw["a1_street_r55"] = bool(resolved_cfg.get("a1_street_r55"))
    sw["a1_street_r56"] = bool(resolved_cfg.get("a1_street_r56"))
    sw["a1_street_r57"] = bool(resolved_cfg.get("a1_street_r57"))
    sw["a1_street_r58"] = bool(resolved_cfg.get("a1_street_r58"))
    sw["a1_street_r59"] = bool(resolved_cfg.get("a1_street_r59"))
    sw["a1_street_r60"] = bool(resolved_cfg.get("a1_street_r60"))
    sw["a1_street_r61"] = bool(resolved_cfg.get("a1_street_r61"))
    sw["a1_street_r62"] = bool(resolved_cfg.get("a1_street_r62"))
    sw["a1_street_r63"] = bool(resolved_cfg.get("a1_street_r63"))
    sw["a1_street_r64"] = bool(resolved_cfg.get("a1_street_r64"))
    sw["a1_street_r65"] = bool(resolved_cfg.get("a1_street_r65"))
    sw["a1_street_r66"] = bool(resolved_cfg.get("a1_street_r66"))
    sw["a1_street_r67"] = bool(resolved_cfg.get("a1_street_r67"))
    sw["a1_street_r68"] = bool(resolved_cfg.get("a1_street_r68"))
    sw["a1_street_r69"] = bool(resolved_cfg.get("a1_street_r69"))
    sw["a1_street_r70"] = bool(resolved_cfg.get("a1_street_r70"))
    sw["a1_street_r71"] = bool(resolved_cfg.get("a1_street_r71"))
    sw["a1_street_r72"] = bool(resolved_cfg.get("a1_street_r72"))
    sw["a1_street_r73"] = bool(resolved_cfg.get("a1_street_r73"))
    sw["a1_street_r74"] = bool(resolved_cfg.get("a1_street_r74"))
    sw["a1_winter"] = bool(resolved_cfg.get("a1_winter"))
    shutil.copy2(rep_path, dest_Report := (job_dir / "calibration_render_report.json"))
    dest.mkdir(parents=True, exist_ok=True)
    shutil.copy2(dest_Report, dest / "calibration_render_report.json")
    write_batch_manifest_and_camera(
        dest=dest,
        scene=scene,
        switches=sw,
        map_sha=start_hash,
        scene_sha=scene_hash,
        cal_records=cal_records,
        cal_job_id=job_dir.relative_to(ROOT).as_posix(),
        supersample_cal=supersample,
        log_paths=[Path(report["log_path"]).relative_to(ROOT).as_posix()],
    )
    print("Calibration Capture OK", dest, report["elapsed_s"], flush=True)


def run(
    mode: str,
    views: list[str] | None = None,
    supersample: int | None = None,
    cycle_preview: bool = True,
    grille_mode: str = "g1_antimoire",
    paving_mode: str = "p3_a1_brick_and_band",
    cycle_lod_mode: str = "b2_screensize_lod",
    tree_preview: str = "off",
    out_dir: str | None = None,
    replay_only_views: bool = False,
    frame_range: str | None = None,
    street_r05: bool = True,
    street_r06: bool = True,
    street_r07: bool = True,
    street_r08: bool = True,
    street_r09: bool = True,
    street_r10: bool = True,
    street_r11: bool = True,
    street_r12: bool = True,
    street_r13: bool = True,
    street_r14: bool = True,
    street_r15: bool = True,
    street_r16: bool = True,
    street_r17: bool = True,
    street_r18: bool = True,
    street_r19: bool = True,
    street_r20: bool = True,
    street_r21: bool = True,
    street_r22: bool = True,
    street_r23: bool = True,
    street_r24: bool = True,
    street_r25: bool = True,
    street_r26: bool = True,
    street_r27: bool = True,
    street_r28: bool = True,
    street_r29: bool = True,
    street_r30: bool = True,
    street_r31: bool = True,
    street_r32: bool = True,
    street_r33: bool = True,
    street_r34: bool = True,
    street_r35: bool = True,
    street_r36: bool = True,
    street_r37: bool = True,
    street_r38: bool = True,
    street_r39: bool = True,
    street_r40: bool = True,
    street_r41: bool = True,
    street_r42: bool = True,
    street_r43: bool = True,
    street_r44: bool = True,
    street_r45: bool = True,
    street_r46: bool = True,
    street_r47: bool = True,
    street_r48: bool = True,
    street_r49: bool = True,
    street_r50: bool = True,
    street_r51: bool = True,
    street_r52: bool = True,
    street_r53: bool = True,
    street_r54: bool = True,
    street_r55: bool = True,
    street_r56: bool = True,
    street_r57: bool = True,
    street_r58: bool = True,
    street_r59: bool = True,
    street_r60: bool = True,
    street_r61: bool = True,
    street_r62: bool = True,
    street_r63: bool = True,
    street_r64: bool = True,
    street_r65: bool = True,
    street_r66: bool = True,
    street_r67: bool = True,
    street_r68: bool = True,
    street_r69: bool = True,
    street_r70: bool = True,
    street_r71: bool = True,
    street_r72: bool = True,
    street_r73: bool = True,
    street_r74: bool = True,
    winter: bool = True,
    street_pass: bool = False,
    traffic_pass: bool = False,
    bridge_pass: bool = False,
    commuter_pass: bool = False,
    hongda_pass: bool = False,
    drive_pass: bool = False,
    junction_pass: bool = False,
    on_foot_pass: bool = False,
    plaza_pass: bool = False,
    approach_pass: bool = False,
    portrait_pass: bool = False,
    retail_pass: bool = False,
    stop_pass: bool = False,
    turn_pass: bool = False,
    forecourt_pass: bool = False,
    queue_pass: bool = False,
    rail_pass: bool = False,
    sweep_pass: bool = False,
    refuge_pass: bool = False,
    signwalk_pass: bool = False,
    stopline_pass: bool = False,
    shopwalk_pass: bool = False,
    axis_pass: bool = False,
    foredrive_pass: bool = False,
    westwalk_pass: bool = False,
):
    if traffic_pass or bridge_pass or commuter_pass or hongda_pass or drive_pass or junction_pass or on_foot_pass or plaza_pass or approach_pass or portrait_pass or retail_pass or stop_pass or turn_pass or forecourt_pass or queue_pass or rail_pass or sweep_pass or refuge_pass or signwalk_pass or stopline_pass or shopwalk_pass or axis_pass or foredrive_pass or westwalk_pass:
        street_pass = True
    if street_pass and mode != "walk-15":
        raise ValueError("--street-pass requires walk-15")
    if builder.REPO_ROOT != ROOT or not UE_PROJECT_PATH.is_file() or (mode != "build" and not UE_EDITOR_CMD.is_file()):
        raise RuntimeError("Unexpected Python source or missing UE installation")
    plan = yaml.safe_load(PLAN.read_text("utf-8"))
    if mode == "check":
        production = yaml.safe_load((ROOT / "configs/parallel.yaml").read_text("utf8"))
        spec = production["lanes"]["bj"]
        if ((ROOT / spec["project"]).resolve() != UE_PROJECT_PATH or spec["map"] != FINAL or
                production["production"]["active"] != ["bj"]):
            raise RuntimeError("Project or active map does not match the Beijing handoff")
        kit = ROOT / plan["team"]["kit"]
        if not (kit / "READY").is_file():
            raise FileNotFoundError(kit / "READY")
        for material in read(kit / "manifest.json")["materials"]:
            for f in material["files"]:
                if not (kit / f["name"]).is_file():
                    raise FileNotFoundError(kit / f["name"])
    # The historical Beijing comparison is local evidence, not an input to
    # a clean A1 build. Only the baseline command opens that scene.
    required = [SOURCE, ROOT / plan["calibration"]["reference"], ROOT / "tools/ue_beijing.py"]
    if mode == "baseline":
        required.append(BASELINE)
    for p in required:
        if not p.is_file():
            raise FileNotFoundError(p)
    print(ROOT, UE_PROJECT_PATH, mode, flush=True)
    if mode == "check":
        return

    with lock(), ExitStack() as scratch:
        if mode == "capture":
            if not out_dir:
                raise ValueError("--out is required for capture mode")
            capture_r04_calibration(Path(out_dir), views, supersample=supersample or 2)
            return

        # For isolated batch runs (`--out` set on day/replay/walk-15/bike-walk), use isolated job dir
        batch_dest = assert_writable_dest(Path(out_dir) if Path(out_dir).is_absolute() else (ROOT / out_dir)) if out_dir else None
        job_id, job_override = (None, None)
        if batch_dest is not None and mode in ("day", "replay", "walk-15", "bike-walk"):
            job_id, job_override = make_job_dir(mode.replace("-", "_"))
            if mode == "day" and not replay_only_views:
                # We still build into outputs/a1/day so replay/capture reference the latest saved map's IR,
                # while keeping a pristine job copy for strict report verification!
                job_override = None

        build_mode = "replay" if (mode == "day" and replay_only_views) else mode
        lane, out, ir, scene = build(
            build_mode,
            cycle_preview=cycle_preview,
            grille_mode=grille_mode,
            paving_mode=paving_mode,
            cycle_lod_mode=cycle_lod_mode,
            tree_preview=tree_preview,
            street_r05=street_r05,
            street_r06=street_r06,
            street_r07=street_r07,
            street_r08=street_r08,
            street_r09=street_r09,
            street_r10=street_r10,
            street_r11=street_r11,
            street_r12=street_r12,
            street_r13=street_r13,
            street_r14=street_r14,
            street_r15=street_r15,
            street_r16=street_r16,
            street_r17=street_r17,
            street_r18=street_r18,
            street_r19=street_r19,
            street_r20=street_r20,
            street_r21=street_r21,
            street_r22=street_r22,
            street_r23=street_r23,
            street_r24=street_r24,
            street_r25=street_r25,
            street_r26=street_r26,
            street_r27=street_r27,
            street_r28=street_r28,
            street_r29=street_r29,
            street_r30=street_r30,
            street_r31=street_r31,
            street_r32=street_r32,
            street_r33=street_r33,
            street_r34=street_r34,
            street_r35=street_r35,
            street_r36=street_r36,
            street_r37=street_r37,
            street_r38=street_r38,
            street_r39=street_r39,
            street_r40=street_r40,
            street_r41=street_r41,
            street_r42=street_r42,
            street_r43=street_r43,
            street_r44=street_r44,
            street_r45=street_r45,
            street_r46=street_r46,
            street_r47=street_r47,
            street_r48=street_r48,
            street_r49=street_r49,
            street_r50=street_r50,
            street_r51=street_r51,
            street_r52=street_r52,
            street_r53=street_r53,
            street_r54=street_r54,
            street_r55=street_r55,
            street_r56=street_r56,
            street_r57=street_r57,
            street_r58=street_r58,
            street_r59=street_r59,
            street_r60=street_r60,
            street_r61=street_r61,
            street_r62=street_r62,
            street_r63=street_r63,
            street_r64=street_r64,
            street_r65=street_r65,
            street_r66=street_r66,
            street_r67=street_r67,
            street_r68=street_r68,
            street_r69=street_r69,
            street_r70=street_r70,
            street_r71=street_r71,
            street_r72=street_r72,
            street_r73=street_r73,
            street_r74=street_r74,
            winter=winter,
            out_override=job_override,
        )
        print(ir, len(scene["custom_meshes"]), "meshes", len(scene["textures"]), "textures", flush=True)
        if mode == "build":
            return

        defaults = {
            "baseline": ["C-near"],
            "fit": ["fit64", "fit72"],
            "gray": ["fit64", "right2m"],
            "day": list(STANDARD_WIDE_VIEWS),
            "replay": ["A1", "C-near", "Bike-near", "Bike-row"],
            "walk": ["A1"],
            "bike-walk": ["Bike-row"],
            "walk-15": ["Bike-row"],
        }
        views = views or defaults[mode]
        if not set(views).issubset(c["id"] for c in scene["cameras"]):
            raise ValueError(f"Unknown camera in {views}")

        look = "gray" if lane == "Fit" else "final"
        start_frame, end_frame = 0, 784
        route_path, route_sha = None, None
        if mode in ("walk", "bike-walk", "walk-15"):
            if not shutil.which("ffmpeg"):
                raise RuntimeError("Walk modes require ffmpeg")
            if mode == "walk":
                if views != ["A1"]:
                    raise RuntimeError("The walk needs its default camera")
                look = "walk"
            elif mode == "bike-walk":
                look = "bike_walk"
            else:
                look = "walk_15"
                route_path, route_rows, route_sha = street_route(traffic_pass, bridge_pass, commuter_pass, hongda_pass,scene,drive=drive_pass,junction=junction_pass,on_foot=on_foot_pass,plaza=plaza_pass,approach=approach_pass,portrait=portrait_pass,retail=retail_pass,stop=stop_pass,turn=turn_pass,forecourt=forecourt_pass,queue=queue_pass,rail=rail_pass,sweep=sweep_pass,refuge=refuge_pass,signwalk=signwalk_pass,stopline=stopline_pass,shopwalk=shopwalk_pass,axis=axis_pass,foredrive=foredrive_pass,westwalk=westwalk_pass) if street_pass else ensure_walk15_route()
                if queue_pass and not frame_range:
                    frame_range="600:1104"
                if forecourt_pass and not frame_range:
                    frame_range="0:1152"
                if turn_pass and not frame_range:
                    frame_range="0:504"
                if stop_pass and not frame_range:
                    frame_range="648:1152"
                if retail_pass and not frame_range:
                    frame_range="432:936"
                if (axis_pass or westwalk_pass) and not frame_range:
                    frame_range="648:864"
                if approach_pass and not frame_range:
                    frame_range="552:1056"
                if on_foot_pass and not frame_range:
                    frame_range="528:1032"
                if frame_range:
                    parts = frame_range.split(":")
                    start_frame, end_frame = int(parts[0]), int(parts[1])
                    if not (0 <= start_frame < end_frame <= len(route_rows)):
                        raise ValueError(f"Invalid --frame-range {frame_range} for {len(route_rows)} frames")
                else:
                    start_frame, end_frame = 0, len(route_rows)
                os.environ["AS2_WALK15_ROUTE"] = str(route_path.resolve())
                os.environ["AS2_WALK15_START"] = str(start_frame)
                os.environ["AS2_WALK15_END"] = str(end_frame)

        is_replay = mode in ("baseline", "replay", "walk", "bike-walk", "walk-15") or replay_only_views
        pre_umap_hash = digest(UMAP_FILE) if (is_replay and UMAP_FILE.is_file()) else None

        # Isolate render job folder whenever archiving to a batch directory so old outputs/a1/day/*.png never mix in!
        render_out = out
        if batch_dest is not None and job_override is None:
            job_id, render_out = make_job_dir(mode.replace("-", "_"))
            ue_runner.OUTPUTS_DIR = render_out

        os.environ.update(
            AS2_LANE=lane,
            AS2_REPLAY=str(int(is_replay)),
            AS2_MAP=f'/Game/CityGen/{lane}/Maps/{scene["level_name"]}',
        )
        ss = supersample or (1 if mode in ("walk", "bike-walk", "walk-15") else 2)
        ue_runner.LOOK_RESOLUTION[look] = (960, 720) if lane == "Fit" else (1920, 1080)
        if mode in ("walk", "bike-walk", "walk-15"):
            ue_runner.LOOK_RESOLUTION[look] = (1920, 1080) if street_pass else (1280, 720)

        dest = render_out / "renders" / TILE / look
        # Optional for frequent movie iterations. Keep the encoded take,
        # camera samples and original keyframes. Only the new intermediate
        # sequence belongs to the context manager. Default stays archival.
        sequence_folder = dest / "sequence"
        if mode == "walk-15":
            prior = os.environ.pop("AS2_WALK15_SCRATCH", None)
            if prior is not None:
                scratch.callback(os.environ.__setitem__, "AS2_WALK15_SCRATCH", prior)
            if batch_dest is not None and os.environ.get("AS2_TRANSIENT_FRAMES") == "1":
                dest.mkdir(parents=True, exist_ok=True)
                sequence_folder = Path(scratch.enter_context(TemporaryDirectory(
                    prefix="take_", dir=dest)))
                os.environ["AS2_WALK15_SCRATCH"] = str(sequence_folder)
                scratch.callback(os.environ.pop, "AS2_WALK15_SCRATCH", None)
        (dest / "render_report.json").unlink(missing_ok=True)
        report = ue_runner.run_ue_assemble_and_render(ir, look, views, ss, 1800)
        if report["ue_map_path"] != os.environ["AS2_MAP"] or not report["reloaded_ok"]:
            raise RuntimeError("Unexpected map or reload failure")
        if 'shaderplatform="PCD3D_SM6"' not in Path(report["log_path"]).read_text("utf-8", errors="ignore"):
            raise RuntimeError("SM6 not active")
        if pre_umap_hash is not None and digest(UMAP_FILE) != pre_umap_hash:
            raise RuntimeError("Saved .umap mutated during read-only replay/walk!")

        rep_file = dest / "render_report.json"
        umap_sha_now = digest(UMAP_FILE)
        day_ir_file = OUTPUT / "day/city_ir" / TILE / "scene.json"
        scene_sha_now = digest(day_ir_file if day_ir_file.is_file() else ir)
        resolved_yaml = OUTPUT / "day/resolved.yaml"
        resolved_cfg = yaml.safe_load(resolved_yaml.read_text("utf-8")) if resolved_yaml.is_file() else {}
        sw = current_switches(
            cycle_preview=resolved_cfg.get("a1_cycle_preview", cycle_preview),
            grille_mode=resolved_cfg.get("a1_grille_mode", grille_mode),
            paving_mode=resolved_cfg.get("a1_paving_mode", paving_mode),
            cycle_lod_mode=resolved_cfg.get("a1_cycle_lod_mode", cycle_lod_mode),
            tree_preview=resolved_cfg.get("a1_tree_preview") or tree_preview,
        )
        sw["a1_street_r05"] = bool(resolved_cfg.get("a1_street_r05"))
        sw["a1_street_r06"] = bool(resolved_cfg.get("a1_street_r06"))
        sw["a1_street_r07"] = bool(resolved_cfg.get("a1_street_r07"))
        sw["a1_street_r08"] = bool(resolved_cfg.get("a1_street_r08"))
        sw["a1_street_r09"] = bool(resolved_cfg.get("a1_street_r09"))
        sw["a1_street_r10"] = bool(resolved_cfg.get("a1_street_r10"))
        sw["a1_street_r11"] = bool(resolved_cfg.get("a1_street_r11"))
        sw["a1_street_r12"] = bool(resolved_cfg.get("a1_street_r12"))
        sw["a1_street_r13"] = bool(resolved_cfg.get("a1_street_r13"))
        sw["a1_street_r14"] = bool(resolved_cfg.get("a1_street_r14"))
        sw["a1_street_r15"] = bool(resolved_cfg.get("a1_street_r15"))
        sw["a1_street_r16"] = bool(resolved_cfg.get("a1_street_r16"))
        sw["a1_street_r17"] = bool(resolved_cfg.get("a1_street_r17"))
        sw["a1_street_r18"] = bool(resolved_cfg.get("a1_street_r18"))
        sw["a1_street_r19"] = bool(resolved_cfg.get("a1_street_r19"))
        sw["a1_street_r20"] = bool(resolved_cfg.get("a1_street_r20"))
        sw["a1_street_r21"] = bool(resolved_cfg.get("a1_street_r21"))
        sw["a1_street_r22"] = bool(resolved_cfg.get("a1_street_r22"))
        sw["a1_street_r23"] = bool(resolved_cfg.get("a1_street_r23"))
        sw["a1_street_r24"] = bool(resolved_cfg.get("a1_street_r24"))
        sw["a1_street_r25"] = bool(resolved_cfg.get("a1_street_r25"))
        sw["a1_street_r26"] = bool(resolved_cfg.get("a1_street_r26"))
        sw["a1_street_r27"] = bool(resolved_cfg.get("a1_street_r27"))
        sw["a1_street_r28"] = bool(resolved_cfg.get("a1_street_r28"))
        sw["a1_street_r29"] = bool(resolved_cfg.get("a1_street_r29"))
        sw["a1_street_r30"] = bool(resolved_cfg.get("a1_street_r30"))
        sw["a1_street_r31"] = bool(resolved_cfg.get("a1_street_r31"))
        sw["a1_street_r32"] = bool(resolved_cfg.get("a1_street_r32"))
        sw["a1_street_r33"] = bool(resolved_cfg.get("a1_street_r33"))
        sw["a1_street_r34"] = bool(resolved_cfg.get("a1_street_r34"))
        sw["a1_street_r35"] = bool(resolved_cfg.get("a1_street_r35"))
        sw["a1_street_r36"] = bool(resolved_cfg.get("a1_street_r36"))
        sw["a1_street_r37"] = bool(resolved_cfg.get("a1_street_r37"))
        sw["a1_street_r38"] = bool(resolved_cfg.get("a1_street_r38"))
        sw["a1_street_r39"] = bool(resolved_cfg.get("a1_street_r39"))
        sw["a1_street_r40"] = bool(resolved_cfg.get("a1_street_r40"))
        sw["a1_street_r41"] = bool(resolved_cfg.get("a1_street_r41"))
        sw["a1_street_r42"] = bool(resolved_cfg.get("a1_street_r42"))
        sw["a1_street_r43"] = bool(resolved_cfg.get("a1_street_r43"))
        sw["a1_street_r44"] = bool(resolved_cfg.get("a1_street_r44"))
        sw["a1_street_r45"] = bool(resolved_cfg.get("a1_street_r45"))
        sw["a1_street_r46"] = bool(resolved_cfg.get("a1_street_r46"))
        sw["a1_street_r47"] = bool(resolved_cfg.get("a1_street_r47"))
        sw["a1_street_r48"] = bool(resolved_cfg.get("a1_street_r48"))
        sw["a1_street_r49"] = bool(resolved_cfg.get("a1_street_r49"))
        sw["a1_street_r50"] = bool(resolved_cfg.get("a1_street_r50"))
        sw["a1_street_r51"] = bool(resolved_cfg.get("a1_street_r51"))
        sw["a1_street_r52"] = bool(resolved_cfg.get("a1_street_r52"))
        sw["a1_street_r53"] = bool(resolved_cfg.get("a1_street_r53"))
        sw["a1_street_r54"] = bool(resolved_cfg.get("a1_street_r54"))
        sw["a1_street_r55"] = bool(resolved_cfg.get("a1_street_r55"))
        sw["a1_street_r56"] = bool(resolved_cfg.get("a1_street_r56"))
        sw["a1_street_r57"] = bool(resolved_cfg.get("a1_street_r57"))
        sw["a1_street_r58"] = bool(resolved_cfg.get("a1_street_r58"))
        sw["a1_street_r59"] = bool(resolved_cfg.get("a1_street_r59"))
        sw["a1_street_r60"] = bool(resolved_cfg.get("a1_street_r60"))
        sw["a1_street_r61"] = bool(resolved_cfg.get("a1_street_r61"))
        sw["a1_street_r62"] = bool(resolved_cfg.get("a1_street_r62"))
        sw["a1_street_r63"] = bool(resolved_cfg.get("a1_street_r63"))
        sw["a1_street_r64"] = bool(resolved_cfg.get("a1_street_r64"))
        sw["a1_street_r65"] = bool(resolved_cfg.get("a1_street_r65"))
        sw["a1_street_r66"] = bool(resolved_cfg.get("a1_street_r66"))
        sw["a1_street_r67"] = bool(resolved_cfg.get("a1_street_r67"))
        sw["a1_street_r68"] = bool(resolved_cfg.get("a1_street_r68"))
        sw["a1_street_r69"] = bool(resolved_cfg.get("a1_street_r69"))
        sw["a1_street_r70"] = bool(resolved_cfg.get("a1_street_r70"))
        sw["a1_street_r71"] = bool(resolved_cfg.get("a1_street_r71"))
        sw["a1_street_r72"] = bool(resolved_cfg.get("a1_street_r72"))
        sw["a1_street_r73"] = bool(resolved_cfg.get("a1_street_r73"))
        sw["a1_street_r74"] = bool(resolved_cfg.get("a1_street_r74"))
        sw["a1_winter"] = bool(resolved_cfg.get("a1_winter"))

        if mode == "walk":
            encode_walk(dest / "sequence", render_out / "A1-walk.mp4")
        elif mode == "bike-walk":
            target_mp4 = (batch_dest / "A1-bike-walk.mp4") if batch_dest else (BATCH_ROOT / "_bike_walk/A1-bike-walk.mp4")
            encode_sequence(dest / "sequence", target_mp4, count=int(report.get("sequence_frames", 288)), start_index=0)
        elif mode == "walk-15":
            n_frames = end_frame - start_frame
            mp4_name = "walk_15.mp4" if (start_frame == 0 and end_frame == 784) else f"walk_15_{start_frame:04d}_{end_frame - 1:04d}.mp4"
            if street_pass:
                mp4_name = "A1-street.mp4" if not frame_range else f"A1-street_{start_frame:04d}_{end_frame - 1:04d}.mp4"
            if bridge_pass:
                mp4_name = mp4_name.replace("A1-street","A1-bridge")
            elif westwalk_pass:
                mp4_name = mp4_name.replace("A1-street","A1-westwalk")
            elif foredrive_pass:
                mp4_name = mp4_name.replace("A1-street","A1-foredrive")
            elif axis_pass:
                mp4_name = mp4_name.replace("A1-street","A1-axis")
            elif shopwalk_pass:
                mp4_name = mp4_name.replace("A1-street","A1-shopwalk")
            elif stopline_pass:
                mp4_name = mp4_name.replace("A1-street","A1-stopline")
            elif signwalk_pass:
                mp4_name = mp4_name.replace("A1-street","A1-signwalk")
            elif refuge_pass:
                mp4_name = mp4_name.replace("A1-street","A1-refuge")
            elif sweep_pass:
                mp4_name = mp4_name.replace("A1-street","A1-sweep")
            elif rail_pass:
                mp4_name = mp4_name.replace("A1-street","A1-rail")
            elif queue_pass:
                mp4_name = ("A1-queue.mp4" if (start_frame,end_frame)==(600,1104)
                            else mp4_name.replace("A1-street","A1-queue"))
            elif forecourt_pass:
                mp4_name = ("A1-forecourt.mp4" if (start_frame,end_frame)==(0,1152)
                            else mp4_name.replace("A1-street","A1-forecourt"))
            elif turn_pass:
                mp4_name = ("A1-turn.mp4" if (start_frame,end_frame)==(0,504)
                            else mp4_name.replace("A1-street","A1-turn"))
            elif stop_pass:
                mp4_name = ("A1-stop.mp4" if (start_frame,end_frame)==(648,1152)
                            else mp4_name.replace("A1-street","A1-stop"))
            elif retail_pass:
                mp4_name = ("A1-retail.mp4" if (start_frame,end_frame)==(432,936)
                            else mp4_name.replace("A1-street","A1-retail"))
            elif portrait_pass:
                mp4_name=mp4_name.replace("A1-street","A1-portrait")
            elif approach_pass:
                mp4_name = ("A1-approach.mp4" if (start_frame,end_frame)==(552,1056)
                            else mp4_name.replace("A1-street","A1-approach"))
            elif plaza_pass:
                mp4_name = mp4_name.replace("A1-street","A1-entrance")
            elif on_foot_pass:
                mp4_name = ("A1-crossing.mp4" if (start_frame,end_frame)==(528,1032)
                            else mp4_name.replace("A1-street","A1-crossing"))
            elif junction_pass:
                mp4_name = mp4_name.replace("A1-street","A1-junction")
            elif drive_pass:
                mp4_name = mp4_name.replace("A1-street","A1-drive")
            elif hongda_pass:
                mp4_name = mp4_name.replace("A1-street","A1-hongda")
            elif commuter_pass:
                mp4_name = mp4_name.replace("A1-street","A1-commuter")
            elif traffic_pass:
                mp4_name = mp4_name.replace("A1-street","A1-traffic")
            target_dir = batch_dest if batch_dest is not None else render_out
            target_dir.mkdir(parents=True, exist_ok=True)
            target_mp4 = target_dir / mp4_name
            if n_frames > 1:
                encode_sequence(sequence_folder, target_mp4, count=n_frames, start_index=start_frame)
            frames_dir = target_dir / ("frames" if ss == 1 else f"frames_ss{ss}")
            frames_dir.mkdir(parents=True, exist_ok=True)
            keep_indices = sorted(set(
                [k for k in (range(0, len(route_rows), 48) if street_pass else WALK15_KEY_FRAMES) if start_frame <= k < end_frame]
                + ([end_frame - 1] if street_pass else [])
                + (list(range(start_frame, end_frame)) if n_frames <= 64 else [])
            ))
            route_actual = read(dest / "route_actual.json")
            pose_by_idx = {int(r[0]): r for r in route_actual}
            saved_frames_meta = {}
            end_sig = bytes.fromhex("0000000049454e44ae426082")
            for k in keep_indices:
                raw_bytes = (sequence_folder / f"{k:04d}.png").read_bytes()
                clean_png = raw_bytes[:raw_bytes.index(end_sig) + len(end_sig)]
                fp_out = frames_dir / f"{k:04d}.png"
                fp_out.write_bytes(clean_png)
                saved_frames_meta[f"{k:04d}"] = dict(
                    frame=k,
                    sha256=digest(fp_out),
                    pose=pose_by_idx.get(k),
                    supersample=ss,
                )
            shutil.copy2(dest / "route_actual.json", target_dir / f"walk_15_route_{start_frame:04d}_{end_frame - 1:04d}.json")
            shutil.copy2(rep_file, target_dir / f"walk_15_report_{start_frame:04d}_{end_frame - 1:04d}_ss{ss}.json")
            walk_rec = dict(
                job_id=render_out.relative_to(ROOT).as_posix(),
                video=target_mp4.relative_to(ROOT).as_posix() if n_frames > 1 else None,
                video_sha256=digest(target_mp4) if (n_frames > 1 and target_mp4.is_file()) else None,
                route_source=route_path.relative_to(ROOT).as_posix(),
                route_sha256=route_sha,
                start_frame=start_frame,
                end_frame_exclusive=end_frame,
                frame_count=n_frames,
                resolution=list(ue_runner.LOOK_RESOLUTION[look]),
                supersample=ss,
                fps=24,
                hfov_deg=52.8 if signwalk_pass else 65.7046 if axis_pass else 77.4386 if westwalk_pass else 55.2 if rail_pass else 69.0 if queue_pass else 78.5 if forecourt_pass else 87.6 if turn_pass else 79.0 if stop_pass else 93.0 if retail_pass else 84.0 if drive_pass or approach_pass or foredrive_pass else 49.0 if portrait_pass else 72.0,
                saved_key_frames=saved_frames_meta,
            )
            save(frames_dir / "frames_camera.json", walk_rec)
            if batch_dest is not None:
                write_batch_manifest_and_camera(
                    dest=batch_dest,
                    scene=scene,
                    switches=sw,
                    map_sha=umap_sha_now,
                    scene_sha=scene_sha_now,
                    walk_record=walk_rec,
                    log_paths=[Path(report["log_path"]).relative_to(ROOT).as_posix()],
                )
        elif lane == "Fit":
            raise RuntimeError("Fit lane is locked to R01 and read-only in R04")
        else:
            # Verify report strictly before copying anything!
            _, wide_records = verify_and_collect_report_images(rep_file, render_out, list(views), (1920, 1080), os.environ["AS2_MAP"])
            # Update working outputs/a1/day or replay ONLY for the views actually rendered in this run
            for v, rec in wide_records.items():
                shutil.copy2(rec["abs_path"], out / f"{v}.png")
            if batch_dest is not None:
                shutil.copy2(rep_file, batch_dest_rep := (render_out / "verified_render_report.json"))
                batch_dest.mkdir(parents=True, exist_ok=True)
                shutil.copy2(batch_dest_rep, batch_dest / ("replay_report.json" if mode == "replay" else "render_report.json"))
                write_batch_manifest_and_camera(
                    dest=batch_dest,
                    scene=scene,
                    switches=sw,
                    map_sha=umap_sha_now,
                    scene_sha=scene_sha_now,
                    wide_records=wide_records,
                    wide_job_id=render_out.relative_to(ROOT).as_posix(),
                    supersample_wide=ss,
                    log_paths=[Path(report["log_path"]).relative_to(ROOT).as_posix()],
                )
        print("UE", report["elapsed_s"], "s", report["ue_map_path"], dest, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["check", "baseline", "fit", "gray", "day", "build", "replay", "walk", "bike-walk", "walk-15", "capture"])
    parser.add_argument("--views", help="Comma-separated camera IDs")
    parser.add_argument("--ss", type=int, choices=[1, 2, 3, 4])
    parser.add_argument("--no-cycle-preview", action="store_true", help="Disable Group A shared-bike replacement")
    parser.add_argument("--grille-mode", default="g1_antimoire", choices=["r03", "g1_antimoire"], help="U2 red-grille motion moire switch")
    parser.add_argument("--paving-mode", default="p3_a1_brick_and_band", choices=["r03", "p1_m1_tone", "p2_a1_brick_lift", "p3_a1_brick_and_band"], help="U2 entrance paving contrast switch")
    parser.add_argument("--cycle-lod-mode", default="b2_screensize_lod", choices=["r03", "b1_bike06_only", "b2_screensize_lod", "b3_route_lod0"], help="U3 mid-row bike LOD switch")
    parser.add_argument("--tree-preview", default="off", choices=["off", "mid", "near"], help="U4 single sw_01 tree trial switch (default off)")
    parser.add_argument("--out", help="Isolated R74 batch directory for verified archiving")
    parser.add_argument("--replay-views", action="store_true", help="Render views in read-only replay mode without rebuilding/saving map")
    parser.add_argument("--frame-range", help="START:END_EXCLUSIVE frame slice for walk-15 interval testing (e.g. 648:697)")
    parser.add_argument("--no-street-r05", action="store_true", help="Restore the R04 street, skyline and side entrances")
    parser.add_argument("--street-pass", action="store_true", help="Use the 21-second R05 curbside camera in walk-15")
    parser.add_argument("--no-street-r06", action="store_true", help="Generate the R05 layout and finishes")
    parser.add_argument("--westwalk-pass", action="store_true", help="Watch the farther zebra below the railway with the original traffic clock")
    parser.add_argument("--foredrive-pass", action="store_true", help="Ride down Hongda from the showroom to the signal queue")
    parser.add_argument("--axis-pass", action="store_true", help="Look west above the east crossing while both groups walk")
    parser.add_argument("--shopwalk-pass", action="store_true", help="Walk along the Han's Plaza storefronts toward the red entrance")
    parser.add_argument("--stopline-pass", action="store_true", help="Pan from A1 to the footbridge beside the stop line")
    parser.add_argument("--signwalk-pass", action="store_true", help="Walk on the north sidewalk looking at the A1 lettering")
    parser.add_argument("--refuge-pass", action="store_true", help="Turn from A1 to the footbridge over approaching traffic")
    parser.add_argument("--sweep-pass", action="store_true", help="Pan from the rail pier to the footbridge at one point")
    parser.add_argument("--rail-pass", action="store_true", help="Track the moving Yizhuang train for 14 seconds")
    parser.add_argument("--traffic-pass", action="store_true", help="Track the traffic and station from across the street")
    parser.add_argument("--no-street-r74", action="store_true",help="Disable Hongda ground glazing, maintenance vehicles, sign and drain cells")
    parser.add_argument("--no-street-r73", action="store_true",help="Disable showroom finishes, stair contrast, winter roots and bicycle crossing")
    parser.add_argument("--no-street-r72", action="store_true",help="Disable viaduct web, paired pedestrians, kerb trees and inlets")
    parser.add_argument("--no-street-r71", action="store_true",help="Disable Hongda showroom, winter cypresses, parking and lobby light falloff")
    parser.add_argument("--no-street-r70", action="store_true",help="Disable westbound signals, Ronghua skyline, winter median and pedestrians")
    parser.add_argument("--no-street-r69", action="store_true",help="Disable Han’s Plaza visitors, street-facing windbreaks, glass door detailing and recessed plates")
    parser.add_argument("--no-street-r68", action="store_true",help="Disable central railing, left-turn pocket and a single island signal")
    parser.add_argument("--no-street-r67", action="store_true",help="Disable separate automotive glazing with Nanite bodywork")
    parser.add_argument("--no-street-r66", action="store_true",help="Disable the northeast end of the bridge island, lane return and warning panel")
    parser.add_argument("--no-street-r65", action="store_true",help="Disable dry road sheen, winter pines, jacket, island signals and sidewalk camera")
    parser.add_argument("--no-street-r64", action="store_true",help="Disable street corner riders, trees, cycle rail and outer refuge")
    parser.add_argument("--no-street-r63", action="store_true",help="Disable lobby, ticket holder, seat trim, wheel finishes and shared road viewpoints")
    parser.add_argument("--no-street-r62", action="store_true",help="Disable winter planting, hair, high-rise glazing, rail parapet and tracking camera")
    parser.add_argument("--no-street-r61", action="store_true",help="Disable office approach, side lane commuters, saloon panels and rounded tyre shoulders")
    parser.add_argument("--no-street-r60", action="store_true",help="Disable folded screen clusters, west road hedge, walking pair and occupied train")
    parser.add_argument("--no-street-r59", action="store_true",help="Disable A1 plaza travellers, retail panels, foliage clusters and road repairs")
    parser.add_argument("--no-street-r58", action="store_true",help="Disable A1 passenger, entrance fittings, plaza return and service counter")
    parser.add_argument("--no-street-r57", action="store_true",help="Disable station blades, vehicle pillars, tower base, painted centre rail and camera fit")
    parser.add_argument("--no-street-r56", action="store_true",help="Disable shuttle cabin, bridge soffit, plaza trees, wing groups and cycle bay")
    parser.add_argument("--no-street-r55", action="store_true",help="Disable traffic cabins, station screens, tree line and winter car finishes")
    parser.add_argument("--no-street-r54", action="store_true",help="Disable winter canopy, service vehicle glazing, parcel delivery, gantry and camera consistency")
    parser.add_argument("--no-street-r53", action="store_true",help="Disable crosswalk markings, commuters, limewash and mall glazing")
    parser.add_argument("--no-street-r52", action="store_true",help="Disable winter planting, rail portal, service van and dry road wear")
    parser.add_argument("--no-street-r51", action="store_true",help="Disable plaza return, cycle fence, waiting riders and skin folds and island paint")
    parser.add_argument("--no-street-r50", action="store_true",help="Disable eyes, lips, coat, bike rows and winter light")
    parser.add_argument("--no-street-r49", action="store_true",help="Disable station glazing, winter forks, corner signal and side entrance commuters")
    parser.add_argument("--no-street-r48", action="store_true",help="Disable viaduct runoff, planters, hand grips and station kerb")
    parser.add_argument("--no-street-r47", action="store_true",help="Disable station side bay, winter tree crowns, car cabins and pedestrian features")
    parser.add_argument("--no-street-r46", action="store_true",help="Disable road repairs, footbridge trim and pedestrian eyewear")
    parser.add_argument("--no-street-r45", action="store_true",help="Disable station louvre finish, crossing wear, waiting passengers and side street layout")
    parser.add_argument("--no-street-r44", action="store_true",help="Disable station lettering, relighting, tree clusters, cycle docks, sweeper and expression changes")
    parser.add_argument("--no-street-r43", action="store_true",help="Disable winter median, retail trees, industrial return, pickup bays and parka silhouettes")
    parser.add_argument("--no-street-r42", action="store_true",help="Disable mall glazing, marked parking bays, corner building and delivery trike")
    parser.add_argument("--no-street-r41", action="store_true",help="Disable glazed stair interior, pine branch forms, jackets and per-car brake lights")
    parser.add_argument("--no-street-r40", action="store_true",help="Disable facial surfaces, roadway metalwork and pedestrian return views")
    parser.add_argument("--no-street-r39", action="store_true",help="Disable northbound cars, shoulders, adjusted post and facade benchmarks")
    parser.add_argument("--no-street-r38", action="store_true",help="Disable crossing round trip, concrete pier, service cabinets and parked cars")
    parser.add_argument("--no-street-r37", action="store_true",help="Disable station passengers, gate glass, parking, retail and bus glazing")
    parser.add_argument("--no-street-r36", action="store_true",help="Disable gaze, tower glazing, shop visitors, station fins and separate bridge lane")
    parser.add_argument("--no-street-r35", action="store_true",help="Disable automotive optics, lacquer, articulated hand shape and face detail")
    parser.add_argument("--no-street-r34", action="store_true",help="Disable skylight, side elevation, road surface variation and winter bark")
    parser.add_argument("--no-street-r33", action="store_true",help="Disable channel letters, commuters, textiles, pavement wear and light pass")
    parser.add_argument("--no-street-r32", action="store_true",help="Disable bridge camber, gait refinement, tree wells and tactile guidance")
    parser.add_argument("--no-street-r31", action="store_true",help="Disable lane wear, full-length asphalt, west lobby, inner retail and rail assemblies")
    parser.add_argument("--no-street-r30", action="store_true",help="Disable commuter head performance, bike accessories, foyer lighting and bridge directory")
    parser.add_argument("--no-street-r29", action="store_true",help="Disable dynamic eyelids, portraits, vehicle details and winter shoots")
    parser.add_argument("--no-street-r28", action="store_true",help="Disable station side wing, notice boards and Hongda divider")
    parser.add_argument("--no-street-r27", action="store_true",help="Disable southwest traffic, gait and detailed passengers")
    parser.add_argument("--no-street-r26", action="store_true",help="Disable concourse, street fixtures and vehicle glazing")
    parser.add_argument("--no-street-r25", action="store_true",help="Disable verge wear, layered finishes, evergreens, background and fleet")
    parser.add_argument("--no-street-r24", action="store_true",help="Disable station slats, bike racks, viaduct and sign realignment")
    parser.add_argument("--no-street-r23", action="store_true",help="Disable facade entrances, overpass, visitors and walking head turns")
    parser.add_argument("--no-street-r22", action="store_true",help="Disable mall facade, winter planting, side court, road wear and traffic variation")
    parser.add_argument("--no-street-r21", action="store_true",help="Disable street trees, horizon and pedestrian exchange")
    parser.add_argument("--no-street-r20", action="store_true",help="Disable A1 registration trial and bodywork upgrades")
    parser.add_argument("--no-street-r19", action="store_true",help="Disable the A1 crown, service vehicles and approach")
    parser.add_argument("--no-street-r18", action="store_true",help="Disable the coordinated crossing, clothing and skyline pass")
    parser.add_argument("--no-street-r17", action="store_true",help="Disable the station tracks, arrival and tree changes")
    parser.add_argument("--no-street-r16", action="store_true",help="Disable the R16 human, ground and frontage passes")
    parser.add_argument("--no-street-r15",action="store_true",help="Generate R14 before the viaduct, plaza and station upgrade")
    parser.add_argument("--no-street-r14",action="store_true",help="Generate R13 before the transit and pedestrian upgrade")
    parser.add_argument("--no-street-r13",action="store_true",help="Generate R12 before the mall, parking and avenue rebuild")
    parser.add_argument("--no-street-r12",action="store_true",help="Generate R11 with non-looping playback")
    parser.add_argument("--no-street-r11",action="store_true",help="Generate R10 before showroom and lighting upgrades")
    parser.add_argument("--no-street-r10",action="store_true",help="Generate R09 before Hongda realignment")
    parser.add_argument("--green-canopy",action="store_true",help="Keep summer leaves in R10")
    parser.add_argument("--no-street-r09",action="store_true",help="Generate R08 before tree, window and lighting upgrades")
    parser.add_argument("--no-street-r08",action="store_true",help="Generate R07 with static people and fixed wheels")
    parser.add_argument("--no-street-r07", action="store_true", help="Generate R06 before corridor verification")
    parser.add_argument("--bridge-pass",action="store_true",help="21 seconds past the Han's Plaza frontage and independent footbridge")
    parser.add_argument("--commuter-pass", action="store_true",help="21 second walking shot behind the bike racks")
    parser.add_argument("--queue-pass", action="store_true", help="Follow braking vehicles from the second car through release")
    parser.add_argument("--forecourt-pass", action="store_true", help="Continuous rear parking row, A1 and reverse look at the street")
    parser.add_argument("--turn-pass", action="store_true", help="Follow the SUV between the bridge island and gold railing")
    parser.add_argument("--stop-pass", action="store_true", help="Stop on red and start from the crossing on green")
    parser.add_argument("--retail-pass", action="store_true", help="Westbound rear-facing shot towards the shopping centre")
    parser.add_argument("--portrait-pass", action="store_true", help="Portrait tracking motion in the cycle parking aisle")
    parser.add_argument("--approach-pass", action="store_true", help="Ride the Hongda queue beyond the station")
    parser.add_argument("--plaza-pass", action="store_true", help="Climb the five steps from the forecourt into A1")
    parser.add_argument("--on-foot-pass", action="store_true", help="Cross Rongjing on the pedestrian signal")
    parser.add_argument("--junction-pass", action="store_true", help="Observe a full 48 second signal cycle")
    parser.add_argument("--drive-pass", action="store_true", help="Follow a westbound SUV from the junction to the mall")
    parser.add_argument("--hongda-pass", action="store_true", help="Travel along the station glass stair side")
    args = parser.parse_args()
    if sum((args.street_pass,args.traffic_pass,args.bridge_pass,args.commuter_pass,args.hongda_pass,args.drive_pass,args.junction_pass,args.on_foot_pass,args.plaza_pass,args.approach_pass,args.portrait_pass,args.retail_pass,args.stop_pass,args.turn_pass,args.forecourt_pass,args.queue_pass,args.rail_pass,args.sweep_pass,args.refuge_pass,args.signwalk_pass,args.stopline_pass,args.shopwalk_pass,args.axis_pass,args.foredrive_pass,args.westwalk_pass))>1:
        parser.error("Choose one camera route")
    run(
        args.mode,
        args.views.split(",") if args.views else None,
        args.ss,
        cycle_preview=not args.no_cycle_preview,
        grille_mode=args.grille_mode,
        paving_mode=args.paving_mode,
        cycle_lod_mode=args.cycle_lod_mode,
        tree_preview=args.tree_preview,
        out_dir=args.out,
        replay_only_views=args.replay_views,
        frame_range=args.frame_range,
        street_r05=not args.no_street_r05,
        street_r06=not args.no_street_r06,
        street_r07=not args.no_street_r07,
        street_r08=not args.no_street_r08,
        street_r09=not args.no_street_r09,
        street_r10=not args.no_street_r10,
        street_r11=not args.no_street_r11,
        street_r12=not args.no_street_r12,
        street_r13=not args.no_street_r13,
        street_r14=not args.no_street_r14,
        street_r15=not args.no_street_r15,
        street_r16=not args.no_street_r16,
        street_r17=not args.no_street_r17,
        street_r18=not args.no_street_r18,
        street_r19=not args.no_street_r19,
        street_r20=not args.no_street_r20,
        street_r21=not args.no_street_r21,
        street_r22=not args.no_street_r22,
        street_r23=not args.no_street_r23,
        street_r24=not args.no_street_r24,
        street_r25=not args.no_street_r25,
        street_r26=not args.no_street_r26,
        street_r27=not args.no_street_r27,
        street_r28=not args.no_street_r28,
        street_r29=not args.no_street_r29,
        street_r30=not args.no_street_r30,
        street_r31=not args.no_street_r31,
        street_r32=not args.no_street_r32,
        street_r33=not args.no_street_r33,
        street_r34=not args.no_street_r34,
        street_r35=not args.no_street_r35,
        street_r36=not args.no_street_r36,
        street_r37=not args.no_street_r37,
        street_r38=not args.no_street_r38,
        street_r39=not args.no_street_r39,
        street_r40=not args.no_street_r40,
        street_r41=not args.no_street_r41,
        street_r42=not args.no_street_r42,
        street_r43=not args.no_street_r43,
        street_r44=not args.no_street_r44,
        street_r45=not args.no_street_r45,
        street_r46=not args.no_street_r46,
        street_r47=not args.no_street_r47,
        street_r48=not args.no_street_r48,
        street_r49=not args.no_street_r49,
        street_r50=not args.no_street_r50,
        street_r51=not args.no_street_r51,
        street_r52=not args.no_street_r52,
        street_r53=not args.no_street_r53,
        street_r54=not args.no_street_r54,
        street_r55=not args.no_street_r55,
        street_r56=not args.no_street_r56,
        street_r57=not args.no_street_r57,
        street_r58=not args.no_street_r58,
        street_r59=not args.no_street_r59,
        street_r60=not args.no_street_r60,
        street_r61=not args.no_street_r61,
        street_r62=not args.no_street_r62,
        street_r63=not args.no_street_r63,
        street_r64=not args.no_street_r64,
        street_r65=not args.no_street_r65,
        street_r66=not args.no_street_r66,
        street_r67=not args.no_street_r67,
        street_r68=not args.no_street_r68,
        street_r69=not args.no_street_r69,
        street_r70=not args.no_street_r70,
        street_r71=not args.no_street_r71,
        street_r72=not args.no_street_r72,
        street_r73=not args.no_street_r73,
        street_r74=not args.no_street_r74,
        winter=not args.green_canopy,
        street_pass=args.street_pass,
        traffic_pass=args.traffic_pass,
        bridge_pass=args.bridge_pass,
        commuter_pass=args.commuter_pass,
        hongda_pass=args.hongda_pass,
        drive_pass=args.drive_pass,
        junction_pass=args.junction_pass,
        on_foot_pass=args.on_foot_pass,
        plaza_pass=args.plaza_pass,
        approach_pass=args.approach_pass,
        portrait_pass=args.portrait_pass,
        retail_pass=args.retail_pass,
        stop_pass=args.stop_pass,
        turn_pass=args.turn_pass,
        forecourt_pass=args.forecourt_pass,
        queue_pass=args.queue_pass,
        rail_pass=args.rail_pass,
        sweep_pass=args.sweep_pass,
        refuge_pass=args.refuge_pass,
        signwalk_pass=args.signwalk_pass,
        stopline_pass=args.stopline_pass,
        shopwalk_pass=args.shopwalk_pass,
        axis_pass=args.axis_pass,
        foredrive_pass=args.foredrive_pass,
        westwalk_pass=args.westwalk_pass,
    )
