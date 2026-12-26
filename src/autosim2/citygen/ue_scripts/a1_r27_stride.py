"""Speed-dependent swing and support for the promenade walkers.

Runs after the R21 upper-body pass and before the R23 neck pivot. Keep the
timing and horizontal anchors from R08, including its five-step about-turn.
No state is carried between samples, including at the sequence loop.
"""
from math import cos, hypot, radians, sin, sqrt, tau

if __package__:
    from .a1_motion import ANKLE, HOLD
    from .a1_r21_gesture import _ease, _joint, _leg
else:
    from a1_motion import ANKLE, HOLD
    from a1_r21_gesture import _ease, _joint, _leg


def _foot(foot, ground, scale, pace, ramp):
    """Recover R08's lift envelope independently of its heel/toe roll.

    This preserves even the shortened swings either side of a stop. A soft
    maximum between heel and toe heights avoids a kink as the sole levels.
    The rounding vanishes at both ends, leaving flat planted feet untouched.
    """
    e, n, z, pitch, yaw = foot
    if pitch == 0. and abs(z - ground - scale * ANKLE) < 1.e-9:
        return foot
    s = sin(radians(pitch))
    lift = ((z - ground) / scale - ANKLE - max(-.19*s, .064*s)) / .104
    # Horizontal swing ends before the body stops. R08 tapers both foot
    # roll and clearance with the body's speed. Ease that taper to avoid
    # a premature flat contact during the last few millimetres of travel.
    if 1.e-10 < ramp < 1.:
        gain = .45 + .55/sqrt(ramp)
        lift *= gain
        pitch *= gain
    lift = min(1., max(0., lift))
    pitch *= (.57 + .39*pace) * (.72 + .28*sqrt(lift))
    s = sin(radians(pitch))
    roll = .127*hypot(s, .088*lift) - .063*s
    rise = (.043 + .027*pace) * lift + roll
    return e, n, ground + scale*(ANKLE + rise), pitch, yaw


def _support(height, reach):
    # Ease into the extension limit. Near a straight leg even a millimetre of
    # hard clipping can cause a visible pop as the knee goes through vertical.
    return min(height, reach) - max(0., .009 - abs(height - reach))**2 / .036


def stride(w, seconds, pose):
    """Re-solve knees and elbows at fixed limb lengths in the existing rig."""
    if w.get("r21_cross") or not w.get("r27_stride"):
        return pose
    scale, speed, ground = w["scale"], w["speed_mps"], w["z"]
    duration = w["length_m"]/speed + .66
    elapsed = (seconds + w["offset_s"]) % (duration + 1.30)
    if elapsed >= duration:
        return pose
    cruise = _ease(elapsed/.64) * _ease((duration - elapsed)/.69)
    ramp = _ease(elapsed/.58) * _ease((duration - elapsed)/.58)
    pace = _ease((speed/scale - .50)/.72)
    period = 2.*duration / round(2.*duration / w["period_s"])
    cycle = tau*(elapsed/period + .01)
    e, n, root_z, pitch, yaw = pose["torso"]
    pitch += cruise*(1. - pace)*1.04
    # Both shoes point down the route outside the turn. Use that frame, not
    # the rotating shoulders, for the knee bend and cross-track correction.
    heading = pose["shoe_l"][4]
    east, north = sin(radians(heading)), cos(radians(heading))
    # Shorter steps allow more hip height at weight transfer. Keep less of
    # the old vertical oscillation at an amble than at commuting speed.
    transfer = .5 + .5*cos(2.*cycle - .146)
    height = (root_z - ground)/scale
    height += cruise*(.004 + (1. - pace)*(.006 + .024*transfer))
    # Anticipate the reach limit for long strides rather than waiting for
    # the leading leg to pull the hips down sharply in a single frame.
    length = speed*period/scale
    weight = cruise*_ease((length - .86)/.29)
    span = length*HOLD*.5 + .005
    trough = ANKLE + sqrt(max(.01, .8615**2 - span*span)) - .004
    crest = .925 - .003*pace
    stance = .5 - .5*cos(2.*cycle + .08)
    height += weight*(trough + (crest - trough)*stance**1.33 - height)
    out, legs = pose.copy(), []
    for suffix, sign in (("_l", 1), ("_r", -1)):
        shoe = "shoe" + suffix
        foot = out[shoe] = _foot(pose[shoe], ground, scale, pace, ramp)
        he, hn, _ = _joint((e, n, 0., pitch, yaw), 0., .097*sign, scale)
        de, dn = (foot[0] - he)/scale, (foot[1] - hn)/scale
        x, y = de*east + dn*north, dn*east - de*north
        z = (foot[2] - ground)/scale
        # Leave at least 3.5 mm of flexion in the .865 m leg, even at full
        # reach. The R21 leg solver always uses the forward-bending solution.
        height = _support(height, z + sqrt(max(0., .8615**2 - x*x - y*y)))
        legs.append((suffix, sign, he, hn, x, y, z))
    root_z = ground + scale*height
    out["torso"] = (e, n, root_z, pitch, yaw)
    for suffix, sign, he, hn, x, y, z in legs:
        _leg(out, suffix, (he, hn, root_z), x, y, height-z, heading, scale)
        # Preserve the individual's leading side and elbow lag from R21. A
        # slow walker swings a shorter arc around a relaxed, bent elbow.
        upper, lower = pose["upper"+suffix], pose["lower"+suffix]
        ease = cruise*(1. - pace)
        arm = upper[3] - .44*ease*(upper[3] + 6.4)
        bend = lower[3] - upper[3]
        bend += .29*ease*(18. - bend)
        shoulder = _joint(out["torso"], -.453, .207*sign, scale)
        arm_yaw = upper[4] + .30*ease*(yaw - upper[4])
        fore_yaw = lower[4] + .24*ease*(yaw - lower[4])
        out["upper"+suffix] = (*shoulder, arm, arm_yaw)
        elbow = _joint(out["upper"+suffix], .305, 0., scale)
        out["lower"+suffix] = (*elbow, arm+bend, fore_yaw)
    return out
