"""Xueyuan Rd (Sector 1) & Qinghua East Rd (Sector 2) winter tree rows, shrubs, cars & cyclists.

Upgraded with shared `beijing_assets.traffic` & `beijing_assets.foliage` components:
  1. Xueyuan Rd (WDK_02_axis & WDK_02_facade): fine-branched winter sophoras (10.6m pitch)
     alternating with lush clipped winter boxwood shrub domes, shared clearcoat VW silver
     sedan across Main/Offset/Gate, olive-coat cyclist on compact blue folding bicycle,
     southbound white SUVs/sedans, and distant green electric city bus.
  2. Qinghua East Rd (WDK_02_bonus): calibrated 10.0m fine-branched winter sophora rows
     on both divider verges (with hanging winter seed-pod clusters on north trees & white
     lime-washed lower trunks on south trees), feathered juniper verge shrubs (`hedge_fringe`),
     6.0m pale-barked south poplar greenway row, and center eastbound dark clearcoat sedan.
"""
from math import cos, pi, radians, sin, tau
from random import Random

from beijing_assets.foliage import hedge_fringe, winter_street_tree
from beijing_assets.traffic import bus as shared_bus
from beijing_assets.traffic import car as shared_car
from beijing_assets.traffic import cycle as shared_cycle
from beijing_assets.traffic import palette as traffic_palette
from beijing_assets.traffic import pedestrian as shared_pedestrian


def _leaf_spray(scope, centre, radius, az, rng, twig_mat, leaf_mats, count=12):
    """Organic folded pentagonal leaf-sprig cluster for winter boxwood/juniper shrubs."""
    cx, cy, cz = centre
    verts, faces, tones = [], [], []
    phase = rng.random() * tau
    for i in range(count):
        a = phase + i * 2.399 + rng.uniform(-0.30, 0.30)
        u, v = cos(a), sin(a)
        reach = radius * rng.uniform(0.45, 1.02)
        dx = reach * u + 0.10 * radius * cos(az)
        dy = reach * v + 0.10 * radius * sin(az)
        dz = radius * rng.uniform(-0.24, 0.38)
        k = len(verts)
        verts.extend(((cx - 0.007 * v, cy + 0.007 * u, cz),
                      (cx + 0.007 * v, cy - 0.007 * u, cz),
                      (cx, cy, cz - 0.007),
                      (cx, cy, cz + 0.007),
                      (cx + dx, cy + dy, cz + dz)))
        faces.extend(((k, k + 1, k + 4), (k + 2, k + 3, k + 4)))
        tones.extend((twig_mat, twig_mat))
        for j in range(5):
            t = (j + rng.uniform(0.18, 0.95)) / 5
            px, py, pz = cx + dx * t, cy + dy * t, cz + dz * t
            b = a + (-1 if j % 2 else 1) * rng.uniform(0.42, 1.40)
            span = radius * rng.uniform(0.22, 0.38)
            slope = rng.uniform(-0.38, 0.56)
            tilt = rng.uniform(-0.62, 0.62)
            ex, ey = span * cos(b), span * sin(b)
            wx, wy = -0.32 * span * sin(b), 0.32 * span * cos(b)
            kb = len(verts)
            for f, w, sag in ((0.0, 0.0, 0.0), (0.36, -0.88, 0.06), (0.54, 0.90, 0.08),
                              (0.76, -0.54, 0.09), (1.0, 0.05, -0.12)):
                verts.append((px + ex * f + wx * w, py + ey * f + wy * w,
                              pz + span * (slope * f + tilt * w * 0.30 + sag)))
            faces.extend(((kb, kb + 1, kb + 2), (kb + 1, kb + 3, kb + 2), (kb + 2, kb + 3, kb + 4)))
            lm = leaf_mats[(i + j) % len(leaf_mats)]
            lm2 = leaf_mats[(i + j + 1) % len(leaf_mats)]
            tones.extend((lm, lm, lm2))
    scope.mesh(verts, faces, tones, smooth=False)


def _rounded_boxwood_mound(scope, rng, core_mat, twig_mat, shrub_mats, radius=0.74, height=0.98):
    """Lush clipped rounded winter olive-green boxwood shrub dome (zero drum look!)."""
    # Small inner dark shadow core recessed well inside dense outer leaf sprays
    scope.cylinder((0.0, 0.0, 0.04), (0.0, 0.0, height * 0.44), radius * 0.64, core_mat, 10,
                   r2=radius * 0.68)
    scope.cylinder((0.0, 0.0, height * 0.44), (0.0, 0.0, height * 0.72), radius * 0.68, core_mat, 10,
                   r2=radius * 0.38)
    _leaf_spray(scope, (0.0, 0.0, height * 0.70), radius * 0.88, rng.random() * tau,
                rng, twig_mat, shrub_mats, count=16)
    for k in range(8):
        ak = k * tau / 8 + rng.uniform(-0.18, 0.18)
        _leaf_spray(scope, (0.50 * radius * cos(ak), 0.50 * radius * sin(ak), height * 0.48),
                    radius * 0.62, ak, rng, twig_mat, shrub_mats, count=10)
        _leaf_spray(scope, (0.62 * radius * cos(ak + 0.35), 0.62 * radius * sin(ak + 0.35), height * 0.24),
                    radius * 0.52, ak + 0.35, rng, twig_mat, shrub_mats, count=8)


def _seed_pod_clusters(scope, rng, pod_mat, scale=1.0):
    """Hanging dark winter sophora seed-pod strings (`槐豆`) in upper crown (WDK_02_bonus left!)."""
    for i in range(36):
        a = rng.random() * tau
        r = rng.uniform(1.1, 2.9) * scale
        z = rng.uniform(4.2, 7.6) * scale
        px, py = r * cos(a), r * sin(a)
        scope.cylinder((px, py, z), (px + rng.uniform(-0.04, 0.04), py, z - rng.uniform(0.16, 0.28)),
                       0.018, pod_mat, 5, r2=0.007)


def _winter_poplar(scope, rng, pale_bark, twig, height=15.2):
    """Tall straight pale-silver-barked winter poplar (`毛白杨`) with fine upper twigs."""
    lean_x = rng.uniform(-0.12, 0.12)
    lean_y = rng.uniform(-0.12, 0.12)
    scope.cylinder((0.0, 0.0, 0.0), (lean_x * 0.4, lean_y * 0.4, height * 0.45),
                   0.19, pale_bark, 8, r2=0.14)
    scope.cylinder((lean_x * 0.4, lean_y * 0.4, height * 0.45), (lean_x, lean_y, height * 0.94),
                   0.14, pale_bark, 7, r2=0.036)
    for k in range(13):
        zk = height * (0.24 + 0.056 * k)
        a = k * 2.38 + rng.uniform(-0.22, 0.22)
        span = (1.75 - 0.08 * k) * rng.uniform(0.85, 1.15)
        bx = lean_x * (zk / height)
        by = lean_y * (zk / height)
        mid = (bx + 0.55 * span * cos(a), by + 0.55 * span * sin(a), zk + 1.15)
        tip = (bx + span * cos(a), by + span * sin(a), zk + rng.uniform(2.0, 2.9))
        scope.cylinder((bx, by, zk), mid, 0.042, twig, 5, r2=0.022)
        scope.cylinder(mid, tip, 0.022, twig, 4, r2=0.007)
        for s in (-1, 1):
            b = a + s * 0.48
            sub = (mid[0] + 0.55 * cos(b), mid[1] + 0.55 * sin(b), mid[2] + 0.85)
            scope.cylinder(mid, sub, 0.014, twig, 4, r2=0.005)


def _folding_bike_cyclist(scope, tp, coat_mat, bike_mat):
    """Cyclist in long olive-green winter coat on compact blue folding bicycle (WDK_02_facade!)."""
    # Use shared cycle rider/wheel quality scaled slightly for compact folding frame + long coat skirt
    shared_cycle(scope, tp, bike_mat, electric=False, rider=coat_mat, summer=False, basket=False)
    # Long winter trench-coat lower skirt & rear rack characteristic of WDK_02_facade foreground cyclist
    scope.box((-0.14, 0.0, 0.64), (0.34, 0.36, 0.36), coat_mat)
    scope.box((-0.46, 0.0, 0.56), (0.28, 0.16, 0.03), tp["alloy"])


def build_corridor(ir, root):
    rng = Random(60106)
    tp = traffic_palette(ir, "XY_T_")

    def mat(name, color, kind="plain", rough=.68, metal=0., emit=0.):
        return ir.mat("XY_C_" + name, color, kind=kind, rough=rough, metal=metal, emit=emit)

    mats = {
        "bark": mat("Bark", "#4d4439", "plain", .91),
        "twig": mat("Twig", "#63594c", "plain", .87),
        "poplar_bark": mat("PoplarBark", "#9b9991", "plain", .84),
        "lime_wash": mat("LimeWash", "#d5d3cb", "plain", .82),
        "seed_pod": mat("SeedPod", "#352f27", "plain", .88),
        "shrub_a": mat("ShrubA", "#334525", "leaf", .76),
        "shrub_b": mat("ShrubB", "#465a31", "leaf", .74),
        "shrub_c": mat("ShrubC", "#596d3d", "leaf", .75),
        "juniper_a": mat("JuniperA", "#3e4b2c", "leaf", .78),
        "juniper_b": mat("JuniperB", "#525e39", "leaf", .76),
        "juniper_c": mat("JuniperC", "#656d46", "leaf", .77),
        "bus_green": mat("BusGreen", "#266a47", "paint", .32, .18),
        "olive_coat": mat("OliveCoat", "#2e3a24", "plain", .78),
        "fold_blue": mat("FoldBlue", "#4882a6", "paint", .34, .22),
        "box_yellow": mat("BoxYellow", "#daa224", "paint", .36, .12),
    }
    shrub_leaves = (mats["shrub_a"], mats["shrub_b"], mats["shrub_c"])
    juniper_leaves = (mats["juniper_a"], mats["juniper_b"], mats["juniper_c"])

    # =========================================================================
    # 1. SECTOR 1 — XUEYUAN ROAD (WDK_02_axis & WDK_02_facade)
    # =========================================================================
    xy = root.child((0.0, 0.0, 0.0), radians(11.98))

    # Signature Xueyuan Rd Main-Auxiliary Divider Fine-Branched Winter Sophoras (10.6m pitch)
    # & Alternating Lush Rounded Winter Boxwood Shrub Domes!
    for k in range(16):
        ty = -25.0 + k * 10.6
        is_hero = abs(ty - 6.8) < 1.5
        sc_xy = 1.28 if is_hero else rng.uniform(1.02, 1.18)
        # The shelter occupies the full centre strip at y=35.6..42.
        if not 34.0 < ty < 43.6:
            t_sc = xy.child((4.65, ty, 0.15), rng.random() * tau)
            winter_street_tree(t_sc,rng,mats["bark"],mats["twig"],scale=sc_xy,
                               fine_branches=(ty < 55.0),trunk_sides=16)
        sy = ty - 5.1
        if not (34.0 < sy < 44.0):
            _rounded_boxwood_mound(
                xy.child((4.42, sy, 0.15)), rng, mats["shrub_a"], mats["twig"], shrub_leaves,
                radius=0.84 if abs(sy - 1.7) < 2.0 else 0.74,
                height=1.10 if abs(sy - 1.7) < 2.0 else 0.96,
            )
    # Prominent bottom-right foreground boxwood shrub dome in front of hero tree (WDK_02_axis!)
    _rounded_boxwood_mound(xy.child((4.26, 3.85, 0.15)), rng, mats["shrub_a"], mats["twig"],
                           shrub_leaves, radius=0.92, height=1.18)

    # West campus sidewalk fine-branched winter trees & parked bikes in bike shed
    for wy in (-25.0, 20.8, 28.0, 38.6, 49.2, 60.5, 72.0):
        winter_street_tree(xy.child((-5.85, wy, 0.15), rng.random() * tau),
                           rng, mats["bark"], mats["twig"],
                           scale=rng.uniform(0.92, 1.08), fine_branches=(wy < 45.0), trunk_sides=16)
    for ey in (-12.0, 4.0, 20.0, 36.0, 52.0, 68.0, 84.0, 100.0):
        winter_street_tree(xy.child((29.6, ey, 0.15), rng.random() * tau),
                           rng, mats["bark"], mats["twig"],
                           scale=rng.uniform(0.90, 1.05), fine_branches=(ey < 40.0))

    # Parked bicycles inside/beside the CUMT green-roofed bicycle shed (`y_xy in [19.5, 30.5]`)
    for bk_i, by_s in enumerate((13.0, 14.4, 16.2, 18.5, 20.8, 22.6)):
        shared_cycle(xy.child((-9.8, by_s + 7.0, 0.15), 0.15),
                     tp, (tp["ink"], tp["blue"], tp["sun"])[bk_i % 3], electric=(bk_i % 2 == 1))

    # Inner campus bare winter sophora behind CUMT arch (seen above guard booth in WDK_02_facade!)
    winter_street_tree(xy.child((-28.5, 5.3, 0.16), 0.8),
                       rng, mats["bark"], mats["twig"], scale=1.16, fine_branches=True)

    # Campus screening behind the north gate, clear of the arch lettering.
    extra = Random(616)
    for tx, ty, scale in ((-15.9,21.3,1.48),(-11.8,33.8,1.38),(-21.8,33.9,1.67)):
        winter_street_tree(xy.child((tx,ty,.15),extra.random()*tau),extra,
                           mats["bark"],mats["twig"],scale=scale,
                           fine_branches=True,trunk_sides=16)
    # Roadside skirt of clipping, broken at the actual shelter entry.
    for start,run in ((-3.5,10.1),(7.4,8.6),(18.2,5.),(24.4,8.3),(44.,14.9),(60.8,11.)):
        hedge_fringe(xy.child((4.29,start+run,.15),-pi*.5),extra,
                     mats["twig"],shrub_leaves,run,1.19,extra.uniform(.57,.82))
        for i in range(round(run/1.28)):
            _rounded_boxwood_mound(xy.child((4.53,start+.6+i*1.28,.15)),
                extra,mats["shrub_b"],mats["twig"],shrub_leaves,
                radius=extra.uniform(.48,.73),height=extra.uniform(.56,.89))
    for i,(x,y,angle) in enumerate(((-6.1,16.34,1.18),(-7.19,17.13,-.8),
            (-7.12,24.6,.72),(4.78,36.52,-.15),(4.95,39.25,.18),(4.89,40.47,-.69))):
        shared_pedestrian(xy.child((x,y,.15),angle),tp,
                          (tp["clay"],tp["slate"],tp["ink"],mats["olive_coat"])[i%4],
                          tp["denim"],index=i+1,stride=.04,winter=True)
    for i,y in enumerate((21.48,22.58,28.85,29.66)):
        shared_cycle(xy.child((-7.05,y,.15),.16*i),tp,
                     (tp["ink"],tp["blue"],tp["sun"])[i%3],electric=i==0)
    shared_cycle(xy.child((-1.32,11.64,.0),1.45),tp,tp["blue"],
                 rider=tp["slate"],electric=True,summer=False)

    # Hero metallic-silver VW sedan at (-2.45, +3.15) facing SSW (-pi/2 - 0.22) so BOTH Main
    # (rear flank, alloy rim & red tail lamp) AND Gate (front headlamp & hood) match 1:1!
    shared_car(xy.child((-2.45, 3.15, 0.0), -pi * 0.5 - 0.22), tp, tp["silver_warm"])

    # Cyclist in long olive-green winter coat riding blue folding bike (WDK_02_facade bottom-left!)
    _folding_bike_cyclist(xy.child((-3.25, -3.55, 0.0), pi * 0.5 + 0.55),
                          tp, mats["olive_coat"], mats["fold_blue"])

    # Auxiliary-lane northbound traffic (+Y_xy => yaw = +pi/2): winter e-bike rider, white sedan & green bus!
    shared_cycle(xy.child((0.45, 19.5, 0.0), pi * 0.5),
                 tp, tp["charcoal_car"], electric=True, rider=tp["ink"], summer=False)
    shared_car(xy.child((-0.55, 42.5, 0.0), pi * 0.5), tp, tp["pearl"])
    shared_bus(xy.child((0.25, 76.0, 0.0), pi * 0.5),
               tp, mats["bus_green"], tp["pearl"], mats["bus_green"])

    # Winter pedestrians walking by CUMT bike shed & bus shelter (WDK_02_axis!)
    shared_pedestrian(xy.child((-5.65, 13.8, 0.15), -pi * 0.5 + 0.2),
                      tp, tp["ink"], tp["ink"], index=2, winter=True)
    shared_pedestrian(xy.child((-5.95, 29.5, 0.15), pi * 0.5),
                      tp, tp["slate"], tp["denim"], index=4, winter=True)
    shared_pedestrian(xy.child((4.35, 37.2, 0.15), 0.0),
                      tp, tp["clay"], tp["ink"], index=1, winter=True)

    # Main-road southbound (-Y_xy => yaw = -pi/2) white Nissan SUV & white sedans (WDK_02_axis right!)
    shared_car(xy.child((9.2, 12.6, 0.0), -pi * 0.5 + 0.07), tp, tp["pearl"], tall=True)
    shared_car(xy.child((12.8, 27.0, 0.0), -pi * 0.5), tp, tp["pearl"])
    shared_car(xy.child((9.6, 62.0, 0.0), -pi * 0.5), tp, tp["bone"])
    shared_car(xy.child((21.2, 54.0, 0.0), pi * 0.5), tp, tp["silver_warm"])

    # =========================================================================
    # 2. SECTOR 2 — QINGHUA EAST ROAD (WDK_02_bonus, calibrated 10.0m tree pitch!)
    # =========================================================================
    qh = root.child((-440.3, 461.5, 0.0), radians(1.51))

    # Feathered winter olive-sage juniper shrub beds along BOTH divider verges (v_qh = +-8.0)
    # Recessed dark inner core + rich `hedge_fringe` & irregular top plumes (zero blocky green box!)
    for sv in (-1.0, 1.0):
        # Edge foliage faces the camera from the road side. The small soil
        # backing sits below the crown. Interrupted beds allow maintenance access.
        for lo, hi in ((-17., 24.), (25.35, 52.), (54., 80.), (83., 127.)):
            depth = rng.uniform(1.24, 1.44)
            height = rng.uniform(.35, .51)
            qh.box(((lo+hi)/2, sv*8., .23), (hi-lo-.15,depth-.34,.16), mats["juniper_a"])
            hedge_fringe(qh.child((lo if sv > 0 else hi, sv*8., .15), 0. if sv > 0 else pi),
                         rng, mats["twig"], juniper_leaves, hi-lo, depth, height)
        for k in range(34):
            su = -28.0 + k * 3.4
            _leaf_spray(qh, (su, sv * 7.95 + rng.uniform(-0.3, 0.3), 0.56),
                        0.64, k * 1.3, rng, mats["twig"], juniper_leaves, count=9)

    # Calibrated 10.0m Fine-Branched Winter Sophora Rows along North (+7.95) & South (-7.95) Verges!
    for k in range(17):
        tu = -28.0 + k * 10.0 + rng.uniform(-1.35, 1.35)
        # North verge sophoras with hanging winter seed-pod clusters (`槐豆`, WDK_02_bonus foreground-left!)
        nt = qh.child((tu, 7.95, 0.15), rng.random() * tau)
        sc_n = 1.18 if abs(tu - 12.0) < 6.0 else rng.uniform(0.96, 1.12)
        winter_street_tree(nt, rng, mats["bark"], mats["twig"],
                           scale=sc_n, fine_branches=(tu < 55.0), trunk_sides=16)
        if -5.0 <= tu <= 35.0:
            _seed_pod_clusters(nt, rng, mats["seed_pod"], scale=sc_n)

        # South verge sophoras with white lime-washed lower trunks (`涂白`, Z=0.15..1.20m)!
        st_pos = (tu + rng.uniform(-1.5, 2.3), -7.95, 0.15)
        sc_s = rng.uniform(1.00, 1.16)
        st = qh.child(st_pos, rng.random() * tau)
        winter_street_tree(st, rng, mats["bark"], mats["twig"],
                           scale=sc_s, fine_branches=(tu < 55.0),
                           trunk_sides=16, lime=mats["lime_wash"])

    # Second dense row of tall pale-barked winter poplars along South Park Greenway (6.0m pitch!)
    qh.box((30.0, -19.8, 0.27), (63.8, 0.72, 0.24), mats["shrub_b"])
    hedge_fringe(qh.child((62.0, -19.8, 0.15), pi), rng, mats["twig"], shrub_leaves, 64.0, 1.05, 0.68)
    for k in range(28):
        pu = -28.0 + k * 6.0
        _winter_poplar(qh.child((pu, -15.8 + rng.uniform(-0.4, 0.4), 0.15)),
                       rng, mats["poplar_bark"], mats["twig"], height=rng.uniform(14.2, 17.6))

    # Clipped green campus hedge along North BJFU Xueyan Center sidewalk (v_qh = +17.8)

    for a, b in ((-10., 18.), (19., 23.5), (34., 45.), (51., 72.)):
        qh.box(((a+b)/2, 17.8, .29), (b-a-.18,.65,.28), mats["shrub_b"])
        hedge_fringe(qh.child((a, 17.8, .15)), rng, mats["twig"], shrub_leaves, b-a, .96, .68)

    for idx, u in enumerate((24.5, 25.44, 26.7, 35.2, 36.1)):
        shared_cycle(qh.child((u, 16.41, .15), 1.23+.07*idx), tp,
                     (tp["blue"],tp["ink"],tp["sun"])[idx%3], electric=idx==4)
    for idx, u in enumerate((30.4, 31.35, 44.)):
        shared_pedestrian(qh.child((u,15.65,.15),1.42 if idx<2 else .08), tp,
                          (tp["ink"],tp["clay"],tp["slate"])[idx],tp["ink"],index=idx+2,winter=True)
    # Center eastbound (+U_qh => yaw = 0.0) dark clearcoat VW sedan & distant traffic (WDK_02_bonus!)
    shared_car(qh.child((21.5, 0.22, 0.0), 0.0), tp, tp["charcoal_car"])
    shared_car(qh.child((48.0, 1.65, 0.0), 0.0), tp, tp["slate"])
    shared_car(qh.child((63.0, -1.65, 0.0), 0.0), tp, tp["charcoal_car"], tall=True)
    shared_car(qh.child((84.0, 1.65, 0.0), 0.0), tp, tp["pearl"])
    shared_bus(qh.child((122.0, -1.65, 0.0), 0.0),
               tp, mats["bus_green"], tp["pearl"], mats["bus_green"])

    # Winter sidewalk pedestrians & south bike-lane yellow-box delivery e-bike rider (WDK_02_bonus!)
    shared_pedestrian(qh.child((14.5, 15.6, 0.15), 0.05), tp, tp["ink"], tp["ink"], index=1, winter=True)
    shared_pedestrian(qh.child((22.0, 16.0, 0.15), pi), tp, tp["slate"], tp["denim"], index=3, winter=True)
    eb_s = qh.child((31.5, -11.2, 0.0), 0.0)
    shared_cycle(eb_s, tp, tp["charcoal_car"], electric=True, rider=tp["ink"], summer=False)
    eb_s.box((-0.60, 0.0, 0.90), (0.40, 0.42, 0.34), mats["box_yellow"])
