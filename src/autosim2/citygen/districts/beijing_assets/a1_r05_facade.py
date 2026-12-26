"""A1 north end. Local dimensions in metres are staged estimates, not survey data.

R04_001 P02a, P03a/b and P04a show the projecting glazed bays, inclined
enclosure and ramp. Hat600's 2011 exterior view confirms the folded silhouette.
No reference imagery is baked into these meshes.
"""
from __future__ import annotations

from autosim2.citygen.mesh_builder import MeshBuilder, Vec3
from .street_life import _add_tube_3d


def add_a1_r05_facade(
    smb: MeshBuilder, st_e: float, st_n: float, st_bearing: float,
    st_fwd: tuple[float, float], st_right: tuple[float, float], r10=False,
) -> None:
    """Append to the existing station mesh after the flank louvers are built."""
    aluminium = "portal_metal_dark"
    stainless = "foyer_stainless_gate"
    granite = "a1_step_granite_m2"
    panel_uv = ((0., 0.), (1., 0.), (1., 1.), (0., 1.))

    def p(u: float, r: float, z: float) -> Vec3:
        return (st_e + st_fwd[0]*u + st_right[0]*r,
                st_n + st_fwd[1]*u + st_right[1]*r, z)

    def box(a, b, r0, r1, z, h, mat, bottom=False):
        e, n, _ = p((a+b)*.5, (r0+r1)*.5, z)
        smb.add_box(e, n, z, b-a, abs(r1-r0), h, mat,
                    bearing_deg=st_bearing, bottom=bottom)

    def band(a, b, r0, r1, za, zb, height, mat):
        # The local (u,r,z) basis is left handed. Ascending r across the top
        # followed by ascending u gives an upward-facing walk surface.
        lo, hi = sorted((r0, r1))
        def section(u, z):
            return [p(u, lo, z), p(u, lo, z+height),
                    p(u, hi, z+height), p(u, hi, z)]
        smb.add_loft([section(a, za), section(b, zb)], mat, cap_start=True,
                     cap_end=True, uv_scale_m=1.8)

    # Raised landing runs across the end of the return stairs. The original
    # landing ends at r=12.40 and the last stair at 14.20. Keep the clear run
    # outside the parallel tactile strip at 14.68. Entry from the high end is
    # towards -r, the unobstructed lower approach is from +u.
    back, start, end = -62.19, -60.37, -52.10
    inner, outer = 15.13, 16.95
    top, toe = .763, .162
    box(back, start, 12.40, outer, .145, top-.165, "a1_step_riser_worn_m2")
    box(back, start, 12.40, outer, top-.020, .020, granite)
    # The stone bed goes below the paving at the toe, so there is no
    # upright lip to step over. Independent, shallow tiles sit on its slope.
    smb.add_loft([
        [p(u,inner,.13), p(u,inner,z-.017), p(u,outer,z-.017), p(u,outer,.13)]
        for u, z in ((start,top), (end,toe))
    ], "a1_step_riser_worn_m2", cap_end=True, uv_scale_m=1.7)

    def level(u):
        return top + (toe-top) * max(0., (u-start)/(end-start))

    for i in range(10):
        a = start + (end-start)*i/10
        b = start + (end-start)*(i+1)/10
        if i != 9:
            b -= .005
        band(a, b, inner, outer, level(a)-.017, level(b)-.017,
             .017, "a1_step_granite_m2_var" if i % 3 == 1 else granite)

    def post(u, r):
        e, n, z = p(u, r, level(u))
        smb.add_cylinder(e,n,z+.055,.068,.063,.025,stainless,segments=10)
        smb.add_cylinder(e,n,z+.080,.024,.024,.830,stainless,segments=8)

    def rails(a, b):
        for h, radius in ((.91, .027), (.665, .019)):
            _add_tube_3d(smb, p(*a,level(a[0])+h), p(*b,level(b[0])+h),
                         radius, stainless, sides=8)

    for edge in (inner, outer):
        r = edge + (.065 if edge == inner else -.065)
        band(start,end,r-.063,r+.063,top,toe,.062,"a1_step_nosing_m2")
        rails((start,r), (end,r))
        for i in range(7):
            post(start + i*(end-start)/6, r)
    # Two short transverse rails guard the bridge, with an open turning area.
    for u, limit in ((back+.066,outer-.065), (start,inner+.065)):
        box(u-.06,u+.06,12.42,limit,top,.062,"a1_step_nosing_m2")
        rails((u,12.49), (u,limit))
        count = 3 if u < start else 2
        for i in range(count):
            post(u, 12.49+(limit-12.49)*i/count)
    box(back, start, outer-.128, outer, top, .062, "a1_step_nosing_m2")
    rails((back+.066,outer-.065),(start,outer-.065))
    post(back+.066, outer-.065)
    post((back+start)*.5, outer-.065)

    # Curtain wall with deep glazed end returns and real shadow seams. Only
    # end returns are clear; the outer long elevation uses coated panels.
    def bay(a, b, za, zb, h, side, panes, cap_a, cap_b):
        rd = 13.48 * side
        shell = 10.78 * side
        sign = 1 if side > 0 else -1
        def z_at(u):
            return za + (zb-za) * (u-a)/(b-a)

        # Floor, roof, rear liner, and projecting drip trim. The rear liner
        # masks existing wall ribs seen through the clear side panes.
        band(a,b,shell,rd,za,zb,.19,aluminium)
        band(a,b,shell,rd,za+h-.16,zb+h-.16,.16,aluminium)
        band(a,b,11.66*sign,11.75*sign,za+.19,zb+.19,h-.35,aluminium)
        for dz, thick in ((.19,.072), (h-.205,.055)):
            band(a,b,rd-.14*sign,rd+.048*sign,za+dz,zb+dz,thick,"igu_spacer_silver")
        transoms = (.235, .85, h-.93, h-.185)
        for dz in transoms[1:-1]:
            band(a,b,rd-.11*sign,rd+.026*sign,za+dz-.025,zb+dz-.025,.05,aluminium)
        for i in range(panes):
            u0, u1 = a+(b-a)*i/panes, a+(b-a)*(i+1)/panes
            for z0,z1 in zip(transoms,transoms[1:]):
                smb.add_quad(p(u0,rd,z_at(u0)+z0),p(u1,rd,z_at(u1)+z0),
                             p(u1,rd,z_at(u1)+z1),p(u0,rd,z_at(u0)+z1),
                             "arch_glass_transom_coat" if z0 == .235 else "arch_glass_wing_frosted",
                             uvs=panel_uv,flip=side < 0)
        for i in range(panes+1):
            u = a+(b-a)*i/panes
            if i == 0 and not cap_a:
                continue
            w = .055 if i in (0,panes) else .024
            box(u-w,u+w,rd-.13*sign,rd+.043*sign,z_at(u)+.16,h-.28,aluminium)
        for u, z, enabled in ((a,za,cap_a),(b,zb,cap_b)):
            if not enabled:
                continue
            # Outward return at the leading (-u) and trailing (+u) edges.
            for r in (11.17,12.35):
                box(u-.045,u+.045,(r-.04)*sign,(r+.04)*sign,z+.175,h-.3,aluminium)
            for dz in transoms:
                box(u-.057,u+.057,11.01*sign,rd,z+dz-.035,.07,aluminium)
            for r0, r1 in ((11.17,12.35),(12.35,13.48)):
                for dz0,dz1 in zip(transoms,transoms[1:]):
                    smb.add_quad(p(u,r0*sign,z+dz0),p(u,r1*sign,z+dz0),
                                 p(u,r1*sign,z+dz1),p(u,r0*sign,z+dz1),
                                 "arch_glass_clear",uvs=panel_uv,flip=(u==b) != (side<0))

    # The transverse road hugs the NE wall; keep the projecting construction
    # high on that side. The SW stair enclosure clears the existing A2 portal.
    for side in ((1,) if r10 else (-1,1)):
        bay(-47.70, -39.42, 8.02, 8.02, 4.58, side, 8, True, True)
    # Solid plinth ties the lower landing into the existing stepped return.
    box(-39.00,-32.72,11.12,13.448,.154,.611,"a1_step_riser_worn_m2")
    bay(-39.00,-32.72,.765,.765,4.58,1,6,True,False)
    bay(-32.72,-20.10,.765,8.02,4.58,1,12,False,False)
    bay(-20.10,-13.82,8.02,8.02,4.58,1,6,False,True)

    if not r10:
        # P02a: the NE return has a separate closed entrance below its upper
        # window bays. Stop short of the existing room partition at u=-55.55.
        # The R05 caller omits the old solid ground strip from this corner.
        u0, u1 = -55.34, -48.90
        centre = .5*(u0+u1)
        for a, b in ((-61.,u0), (u1,-48.5)):
            box(a,b,-11.,-10.68,.76,3.59,"station_louver_red_far")
        for a, b in ((u0,u0+.31), (u1-.31,u1)):
            box(a,b,-11.015,-9.61,.76,3.59,aluminium)
            box(a+.052,b-.052,-11.032,-11.011,.78,3.25,"station_body_grey")
        box(u0,u1,-11.028,-9.61,4.03,.32,aluminium,bottom=True)
        box(u0+.30,u1-.30,-10.64,-9.58,.748,.020,granite)
        # Recessed rolling shutter with separate header, bottom seal and slats.
        box(u0+.30,u1-.30,-9.81,-9.65,.768,3.262,"station_body_grey")
        for i in range(22):
            z = .84 + .14*i
            box(u0+.32,u1-.32,-9.842,-9.808,z,.022,"igu_spacer_silver")
        for u in (u0+.34,centre,u1-.34):
            box(u-.036,u+.036,-9.887,-9.79,.77,3.26,aluminium)
        box(u0+.30,u1-.30,-9.873,-9.806,.769,.089,aluminium)
        for u in (centre-1.12,centre+1.12):
            box(u-.023,u+.023,-10.65,-10.59,3.49,.56,stainless)
        smb.add_textured_panel(*p(centre,-10.62,3.28),width=2.66,height=.45,
                               facing_bearing_deg=(st_bearing-90.)%360,
                               front_material="bj_sign_entrance_lightbox",
                               back_material=aluminium,thickness=.12)
        # Narrow return to the existing plinth on the constrained road side.
        for i in range(4):
            r = -10.60-.18*i
            box(-60.99,-48.52,r-.18,r,.147,.613-.15*i,granite)

    # Separate blue/cyan information cases on the SW wall. The original
    # duplicated prohibition boards are suppressed only on this entrance.
    for u, face, trim in ((-50.65,"bj_sign_network_map","bike_cyan"),
                          (-49.35,"bj_sign_passenger_rules","sign_channel_blue")):
        box(u-.571,u+.571,11.051,11.135,1.436,1.01,trim)
        box(u-.591,u+.591,10.984,11.27,2.449,.035,stainless,bottom=True)
        for du in (-.445,.445):
            box(u+du-.025,u+du+.025,10.953,11.10,1.45,.948,stainless)
        smb.add_textured_panel(*p(u,11.167,1.94), width=1.049, height=.834,
                               facing_bearing_deg=(st_bearing+90.)%360,
                               front_material=face, back_material=stainless, thickness=.066)
