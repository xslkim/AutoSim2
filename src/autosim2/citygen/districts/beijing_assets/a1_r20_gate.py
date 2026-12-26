"""Hongda side of A1, before the station actor's R20 translation.

P02a shows a closed shutter next to the corner. The separate double door
under the red awning in S10 belongs to the next bay. Reuse the station's
own signs and metals. The dimensions of the recess are visually inferred.
"""
from .a1_r10_side import ALU, LAMP, SATIN, STEEL, STONE, TRIM, _Elevation


_OLD = (-57.37, -55.81, True)
_NEW = (-58.96, -54.20, "shutter")
_DARK = "foyer_gunmetal_dark"
_SEAL = "foyer_plinth_kickplate"
_LINER = "foyer_door_recess_dark"


class GateElevation(_Elevation):
    """Use the R10 flank and its uninterrupted access ramp around a new bay."""

    def screen(self, a, b, z, top, openings):
        revised = [_NEW if opening == _OLD else opening for opening in openings]
        super().screen(a, b, z, top, revised)

    def room(self, a, b, z, top, door=False):
        if door != "shutter":
            return super().room(a, b, z, top, door)
        self._jambs(a, b, z, top)
        self._curtain(a+.286, b-.286, .854, 3.045)
        self._head(a, b, top)
        self._corner_board()
        self._return_rail(b+.168)

    def _jambs(self, a, b, z, top):
        box = self.box
        # The existing corner-room partition terminates at d=9.84 in R20.
        # The slab at d=10.55 and apron beyond it remain at their R10 levels.
        box(a, b, 9.917, 10.028, z, top, _DARK)
        box(a+.07, b-.07, 10.02, 10.573, z+.006, z+.022, STONE)
        box(a+.12, b-.12, 10.531, 10.599, z+.003, z+.023, TRIM)
        for start, end, side in ((a, a+.245, 1), (b-.245, b, -1)):
            box(start, end, 9.964, 10.846, z, top, _LINER)
            box(start+.018, end-.018, 10.842, 10.885, z+.01, top-.04, SATIN)
            box(start+.027, end-.027, 10.883, 10.89, z+.025, z+.215, STEEL)
            lip = end if side == 1 else start
            lo, hi = sorted((lip, lip+side*.093))
            box(lo, hi, 10.034, 10.201, z+.018, 3.158, ALU)
            box(lo+.009, hi-.009, 10.195, 10.222, z+.028, 3.107, TRIM)
            for i in range(6):
                u = lip+side*.046
                h = .944+i*.391
                box(u-.009, u+.009, 10.222, 10.23, h-.009, h+.009, _DARK)
            # Slim reveals down the outer corner of each stainless return.
            lo, hi = sorted((lip, lip-side*.026))
            box(lo, hi, 10.205, 10.851, z+.024, 3.588, _DARK)

    def _curtain(self, a, b, bottom, top):
        box = self.box
        box(a, b, 10.022, 10.116, bottom-.012, top+.028, _LINER)
        # Rolled interlocking sections. Lit folds alternate with narrow shadow
        # gaps, leaving enough uninterrupted metal to read from across the road.
        pitch = (top-bottom)/24
        profile = ((.0, 10.123), (.14, 10.157), (.75, 10.153),
                   (.90, 10.141), (1., 10.123))
        for i in range(24):
            z = bottom+i*pitch
            for k, ((t, d), (s, e)) in enumerate(zip(profile, profile[1:])):
                p, q = z+t*pitch, z+s*pitch
                self.mesh.add_quad(self.p(a, d, p), self.p(b, d, p),
                                   self.p(b, e, q), self.p(a, e, q),
                                   (_LINER, SATIN, TRIM, ALU)[k], flip=True)
        # Reinforced bottom rail, dark gasket, flush lock and two grab loops.
        box(a, b, 10.046, 10.169, .788, bottom-.034, _SEAL)
        box(a, b, 10.044, 10.181, bottom-.035, bottom+.018, TRIM)
        c = .5*(a+b)
        box(c-.066, c+.066, 10.165, 10.202, .803, .867, SATIN)
        box(c-.014, c+.014, 10.2, 10.21, .818, .851, _DARK)
        for u in (c-.926, c+.926):
            for t in (u-.118, u+.118):
                self.tube((t, 10.139, .999), (t, 10.221, .999), .012, SATIN)
            self.tube((u-.118, 10.221, .999), (u+.118, 10.221, .999), .012, STEEL)

    def _head(self, a, b, top):
        box = self.box
        c = .5*(a+b)
        box(a+.243, b-.243, 10.026, 10.512, 3.025, top-.016, _DARK, True)
        box(a, b, 10.487, 10.847, top-.172, top-.012, ALU, True)
        box(a+.091, b-.091, 10.846, 10.864, top-.18, top-.143, TRIM, True)
        # Cassette access covers and two recessed warm downlights.
        for side in (-1, 1):
            u = c+side*.982
            box(u-.956, u+.956, 10.511, 10.544, 3.613, 3.887, SATIN, True)
            box(u-.478, u+.478, 10.603, 10.788, top-.226, top-.167, _DARK, True)
            box(u-.439, u+.439, 10.626, 10.754, top-.234, top-.225, LAMP, True)
            bracket = c+side*.438
            box(bracket-.031, bracket+.031, 10.567, 10.642, 3.506, top-.165, TRIM)
            box(bracket-.081, bracket+.081, 10.553, 10.677, top-.195, top-.17, SATIN)
        # R10's d is the negative station-right axis. Face the sign towards
        # Hongda with increasing image U running back towards the A1 corner.
        box(c-1.496, c+1.496, 10.551, 10.707, 3.037, 3.643, _DARK, True)
        self.mesh.add_textured_panel(
            *self.p(c, 10.704, 3.34), width=2.923, height=.557,
            facing_bearing_deg=(self.bearing-90.) % 360.,
            front_material="bj_sign_entrance_lightbox", back_material=SATIN, thickness=.057)

    def _corner_board(self):
        box = self.box
        c = -60.075
        for h in (1.661, 2.348):
            box(c-.35, c+.35, 10.736, 10.932, h-.037, h+.037, SATIN)
        box(c-.423, c+.423, 10.909, 10.951, 1.492, 2.524, STEEL)
        self.mesh.add_textured_panel(
            *self.p(c, 10.959, 2.008), width=.806, height=.986,
            facing_bearing_deg=(self.bearing-90.) % 360.,
            front_material="bj_sign_notice_board", back_material=ALU, thickness=.032)
        box(c-.44, c+.44, 10.89, 11.018, 2.521, 2.548, TRIM, True)

    def _return_rail(self, u):
        # A short steel return at the landing, outside the shutter opening.
        # The incline and its two continuous handrails start at d=12.439.
        a, b = 10.999, 12.246
        self.handrail([(u, a, .765), (u, b, .765)])
        for d in (a, b):
            self.tube((u, d, .813), (u, d, .861), .038, TRIM)
        for z in (1.425, 1.685):
            self.tube((u, 10.786, z), (u, a+.006, z), .023, STEEL)
            self.tube((u, 10.831, z), (u, 10.863, z), .047, SATIN)
