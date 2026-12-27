"""Build an offline reserve queue without editing assignments or creating cameras.

One row per unassigned 1 km cell. nearest_m is the closest pair of registered
wide-view XY positions across this cell and an assigned job, not a road length.
grid_center_m is between that same pair of cells' centres. District and OSM
counts follow grid.csv (largest-area district, point-on-surface for buildings).
All priorities are planning suggestions. No pair is visually accepted here.
"""
from collections import Counter
import csv
import math

import beijing_dispatch as d
from beijing_routes import load_routes


OUT = d.ROOT / "outputs/beijing_city"

# Each entry names one existing wide photo in the cell, not a new job ID.
# The optional second ID indicates a candidate connection to investigate.
# Grid adjacency or a shared name alone does not establish a physical seam.
PLAN = (
    ("P1", "WJ_03_axis", "广顺北大街与望京北路", "WJ_03_facade", "同路共边",
     "先核南侧华彩入口、路口灯杆与中央隔离带，越过望京北路回看同一路缘。"),
    ("P1", "SD_01_axis", "上地信息路与实创大厦", "SD_04_axis", "上地西邻格，登记点在不同道路",
     "沿信息路移至楼角斜看，核对实创大厦退距，另查向东接上地东二路的横街。"),
    ("P2", "SD_03_axis", "上地五街研发园区", "SD_01_axis", "沿信息路向北接支路",
     "从信息路转入五街后回望路口，同时带入门卫和围墙转角。门禁特写只核构造。"),
    ("P2", "SD_02_axis", "上地十街辉煌国际广场", "SD_03_axis", "上地组团继续北扩",
     "核对信息北路至十街的转角和商场入口。五街至十街间先检查连续道路缺口。"),
    ("P2", "S16_axis", "南苑路 BRT 岛站与架空线", "S16_facade", "南苑路相邻两格",
     "沿南苑路南移回看站台与接触网立杆，核对南侧分隔栏收头。"),
    ("P2", "S16_facade", "南苑路和义社区底商", "S16_axis", "同路共边，南北两图跨年",
     "从和义底商北侧移位回看楼角与主辅路开口。分开核对旧招牌与现状。"),
    ("P2", "N5R_01_axis", "北五环仰山桥西侧", "YYC_01_axis", "安立路向北至五环，隔一格",
     "先查安立路接五环的匝道，再沿主路换点回望门架和防眩板。"),
    ("P2", "N5R_01_barrier", "林萃桥隔音屏与北五环", "N5R_01_axis", "五环向西延伸，非相邻格",
     "从林萃路核桥下净空和声屏障收边，确认是否为桥下视角。不能借用仰山桥机位。"),
    ("P2", "W21_axis", "阜石路高架与 BRT 站箱", "W21_facade", "西部相邻格，路名不同",
     "沿高架另一侧回看双柱墩与站箱，先核田村路连接支路。"),
    ("P2", "W21_facade", "田村路京粮广场", "W21_axis", "阜石路邻格，需查地面通路",
     "移动到广场另一端看退进店面与路缘开口，单独记录通往高架的横街。"),
    ("P2", "S18_axis", "丰科路汉威国际与诺德中心", "S18_facade", "总部基地东侧相邻格",
     "从丰科路路口反看双塔和中央绿带，核对通向外环西路的街口。"),
    ("P2", "S18_facade", "丰台总部基地独栋楼群", "S18_axis", "总部基地西侧相邻格",
     "在园区入口对街斜看前后两栋和围墙，按道路图核西侧入口与丰科路关系。"),
    ("P3", "E14_axis", "金蝉西路欢乐谷入口", "", "同月双登记点优先看图",
     "检查两图是否同见主题天桥落点与入口雕塑。若无共同固定物，绕至门侧补拍。"),
    ("P3", "S17_axis", "槐房西路新宫站与万达", "", "同路跨年双登记点",
     "先核车站出口与商场折角是否在两图同见。以同月补拍排除入口改造影响。"),
    ("P3", "TYG_02_axis", "太阳宫中路与凯德商场", "SYQ_01_facade", "与四元桥任务仅角接",
     "沿太阳宫中路斜看玻璃转角与停车入口，另查接北四环的道路。"),
    ("P3", "W22_facade", "颐和园东宫门", "", "门楼近景仅可核构造",
     "换至广场另一侧回望宫门和铜狮，核对门柱遮挡变化与路口方向。"),
    ("P3", "W22_axis", "闵庄路林荫大道", "", "独立低密园区街段",
     "先找园区主入口和固定灯杆，反向核对绿带与地块边界。"),
    ("P3", "E11_axis", "朝阳北路与青年路大悦城", "", "路口与商场同点转向",
     "先以路牌复核登记位置和跨格关系，再从路口另一侧核商场折面与转角。"),
    ("P3", "W20_axis", "石景山路鲁谷段与万达", "", "同坐标不同朝向",
     "从路口另一侧回看裙楼与双塔，核对主辅路分隔带终点。"),
    ("P3", "E12_axis", "京通快速路高碑店与古家具街", "", "高架和商街分属不同目标",
     "分别核京通与八通线相对位置、家具街门楼与路口。两处需各补一个反向点。"),
    ("P3", "E13_axis", "广渠快速路与百子湾南一路", "", "高架与底商分属不同目标",
     "先核高架桥名与桥下出口，另核商街转角。每处独立补点，避免按同街连续建模。"),
    ("P3", "W19_axis", "卢沟桥南路与宛平城东门", "", "跨线桥与城门分属不同目标",
     "桥区补门架与桥墩反向图，东门另补瓮城转角。砖墙特写只核材质。"),
    ("P3", "S15_axis", "德贤路快速路高架", "", "南部独立快速路段",
     "在桥侧换点看桥墩与隔音屏收边，辨认辅路高差及出入口。"),
    ("P3", "S15_facade", "旧宫万科广场与朗润园", "", "独立商住地块",
     "核对街口路名，在商场另一侧回看悬挑体与红砖住宅的前后关系。"),
)


def queue():
    cfg = d.read(d.CONFIG)
    by_cell, by_id, _ = d.inventory(cfg, verify=False)
    jobs = [t for route in load_routes().values() for t in route]
    assigned = {tuple(t["cell"]): t["id"] for t in jobs}
    used = [r["id"] for t in jobs for r in t["reference_views"]]
    d.require(len(used) == len(set(used)), "Repeated assigned image")
    remaining = set(by_id).difference(used)
    with (OUT / "grid.csv").open(encoding="utf-8-sig", newline="") as source:
        grid = {(int(r["x"]), int(r["y"])): r for r in csv.DictReader(source)}
    d.require(all(grid[cell]["job"] == job for cell, job in assigned.items()),
              "Grid and current route assignments differ")
    rows, seen = [], set()
    for priority, seed, topic, other, reason, action in PLAN:
        cell = tuple(by_id[seed]["tile_1km_guomao_v6"])
        stats = grid[cell]
        d.require(not stats["job"] and seed in remaining and not by_id[seed]["is_closeup"],
                  f"Review stale seed {seed}")
        candidates = by_cell[cell]
        ids = {v["id"] for v in candidates}
        d.require(not seen.intersection(ids) and ids <= remaining, f"Conflict at {cell}")
        seen.update(ids)
        wide = [v for v in candidates if not v["is_closeup"]]
        stations = d.stations(wide)
        months = sorted({v["capture_datetime"][:7] for v in wide})
        nearest, job, source_id, target_id, target_cell = min(
            (math.dist(a["enu_from_guomao_v6_m"], b["enu_from_guomao_v6_m"]),
             j["id"], a["id"], b["id"], tuple(j["cell"]))
            for j in jobs for a in wide for b in j["reference_views"] if not b["is_closeup"])
        neighbors = sorted(j for c, j in assigned.items() if math.dist(c, cell) == 1)
        if stations < 2:
            gate = "单登记点，需补异位广角"
        elif seed in {"E12_axis", "E13_axis", "W19_axis"}:
            gate = "双登记点异目标，各需补点"
        elif len(months) > 1:
            gate = "双登记点跨月，待核共同固定物和年代"
        else:
            gate = "双登记点同月，待核共同固定物和视差"
        rows.append(dict(rank=len(rows)+1, priority=priority, x=cell[0], y=cell[1],
                         district=stats["district"], road_m=stats["road_m"], main_m=stats["main_m"],
                         buildings=stats["buildings"], topic=topic,
                         ref_ids="|".join([seed, *sorted(ids-{seed})]), ref_count=len(ids),
                         wide_stations=stations, months="|".join(months),
                         nearest_job=job, nearest_m=round(nearest, 1),
                         grid_center_m=round(math.dist(cell, target_cell)*cfg["cell_m"], 1),
                         adjacent_jobs="|".join(neighbors),
                         related_cell=",".join(map(str, by_id[other]["tile_1km_guomao_v6"])) if other else "",
                         reason=reason, gate=gate, action=action, verified_pair=0,
                         nearest_ref_pair=source_id+"|"+target_id, related_ref=other))
    d.require(seen == remaining, f"Unplanned references: {remaining-seen}")
    return rows


if __name__ == "__main__":
    rows = queue()
    target = OUT / "backlog.csv"
    with target.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(target, len(rows), "cells,", sum(r["ref_count"] for r in rows), "references")
    print(Counter(r["priority"] for r in rows), Counter(r["gate"] for r in rows))
