"""Binocular fixations on the 48 s A1 clock. ENU in metres, local Y is left."""
from math import cos, sin, radians, atan2, degrees, tau

if __package__:
    from .a1_r23_gaze import face
    from .a1_r29_blink import X, Z
else:
    from a1_r23_gaze import face
    from a1_r29_blink import X, Z

# Onset, fixation duration, lateral look (clockwise), elevation, range.
# The two walking companions glance toward one another on their first and
# return trips. Beat timings match the gestures in the shoulder animation.
_LOOKS = {
    "R08_Walk_00": (
        (.56,.97,-6.7,-2.5,6.), (2.96,.81,-4.,1.15,9.), (4.42,.39,4.5,-2.,6.),
        (5.92,.77,7.6,1.,11.), (7.46,.69,-5.31,-3.7,4.), (8.84,.91,2.66,-1.,5.),
        (10.57,.5,6.8,-4.16,2.7), (12.74,1.,-7.,-.1,10.), (15.26,.51,-4.,1.36,7.),
        (16.89,.48,2.56,-3.54,5.), (19.2,1.09,8.62,-1.7,6.), (22.06,.83,-3.,2.,10.),
        (27.17,.92,6.,-3.,6.), (31.81,.87,-6.,.45,9.), (34.36,.81,-7.3,2.,9.),
        (39.89,1.53,5.8,-3.9,5.), (44.47,1.21,-8.,-2.,8.)),
    "R08_Walk_03": ((.87,1.41,8.,-2.,7.), (4.82,.66,-5.,2.1,8.),
        (7.81,.79,6.8,-4.,4.), (13.52,1.26,-9.6,-1.8,4.), (17.3,1.51,-4.,-2.,6.),
        (25.33,1.25,-7.,1.4,9.), (28.8,.92,5.81,2.,10.), (37.7,1.6,8.,-1.45,7.),
        (42.36,1.41,-8.76,-2.34,4.)),
    "R14_Walk_00": ((-.36,1.44,10.91,2.46,1.68), (3.26,.66,6.,-2.,5.),
        (7.35,1.02,-6.,.91,11.), (12.66,1.3,4.67,-3.4,6.), (17.4,1.2,7.5,.23,11.),
        (22.65,.47,-4.,2.,8.), (25.,1.16,-10.2,2.16,1.7), (28.36,1.06,-7.,1.,6.),
        (36.6,.73,6.,-3.,4.), (41.78,.67,7.,.8,8.)),
    "R14_Walk_01": ((.36,1.66,-11.43,-2.5,1.67), (4.9,1.36,-5.,1.03,7.),
        (7.44,.82,7.63,-4.26,4.), (12.1,.77,-7.,1.,8.), (17.21,.66,3.,-2.,6.),
        (23.96,1.42,10.42,-3.,1.62), (26.54,.56,5.2,-2.,4.), (31.85,.75,-7.,1.,9.),
        (37.13,.58,5.49,-4.,4.), (43.6,.86,-4.6,.87,9.)),
}


def _ease(u):
    k = min(1.,max(0.,u))
    return k*k*k*(10.+k*(-15.+6.*k))


def eyes(w, seconds, pose):
    """Rotate about the eyes, never the head origin. Return unwrapped angles."""
    t = seconds % 48.
    e, n, z, pitch, bearing = pose["head"]
    ahead = face(w, (t+.182)%48., pose["torso"])
    phase = t*tau/48.
    variant = w["r23_gaze"]*1.49
    yaw = .32*sin(17*phase+variant)+.17*sin(43*phase-variant)
    tilt = -.86+.29*cos(26*phase+variant)
    # Anticipate a turn. Compensate for a portion of the walking nod.
    yaw += max(-5.,min(5.,1.34*(ahead[4]-bearing)))
    tilt += .61*(ahead[3]-pitch) - .45*(pitch+1.8)
    distance = 12.
    for start, hold, x, y, reach in _LOOKS[w["id"]]:
        dt = (t-start)%48.
        if dt < hold+.24:
            f = _ease(dt/.113)*_ease((hold+.24-dt)/.127)
            yaw += f*x
            tilt += f*y
            distance += f*(reach-distance)
    b, p = radians(bearing), radians(pitch)
    s = w["scale"]
    along = s*(X*cos(p)-Z*sin(p))
    height = z+s*(X*sin(p)+Z*cos(p))
    center_e, center_n = e+along*sin(b), n+along*cos(b)
    half = s*w["r36_gaze"]
    # Both eyes fixate the same point. Include convergence for nearby targets.
    alpha = radians(max(-14.,min(14.,yaw)))
    delta = radians(max(-7.,min(6.,tilt)))
    dx = distance*cos(delta)*cos(alpha)
    dy = distance*cos(delta)*sin(alpha)
    dz = distance*sin(delta)
    for suffix, a in (("eye_l", half),("eye_r",-half)):
        pitch_offset = degrees(atan2(dz, (dx*dx+(dy+a)**2)**.5))
        pose[suffix] = (center_e-a*cos(b), center_n+a*sin(b), height,
                        pitch+pitch_offset,bearing+degrees(atan2(dy+a,dx)))
