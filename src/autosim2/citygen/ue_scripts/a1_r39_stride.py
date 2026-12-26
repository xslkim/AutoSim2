"""Counter-rotation and arm follow-through for the four R36 portrait walkers.

Sample after the original R32 body, R23 head, R29 lids and R36 eyes. Leave
the original shoe transforms and head/eye angles intact, including on turns.
This module is shared by the generator and the editor's Python interpreter.
"""
from math import cos, radians, sin, tau

if __package__:
    from .a1_r21_gesture import _ease, _joint, _leg
    from .a1_r23_gaze import PIVOT
    from .a1_r32_gait import _exchange
else:
    from a1_r21_gesture import _ease, _joint, _leg
    from a1_r23_gaze import PIVOT
    from a1_r32_gait import _exchange


# Additional chest excursion, arm response, less loaded side and rhythm.
CAST = {
    "R08_Walk_00": (1.74, 1.00, -1, .48),
    "R08_Walk_03": (1.07, .66, -1, 2.25),
    "R14_Walk_00": (1.17, .78, -1, 4.61),
    "R14_Walk_01": (1.29, .73, 1, 5.73),
}


def stride(w, seconds, pose):
    uid = w["id"]
    if uid not in CAST or not w.get("r39_stride") or w.get("r21_cross"):
        return pose
    loop, scale = w["loop_s"], w["scale"]
    t = seconds % loop
    duration = w["length_m"]/w["speed_mps"]+.66
    elapsed = (t+w["offset_s"]) % (duration+1.30)
    move = _ease(elapsed/.69)*_ease((duration-elapsed)/.76)
    if move <= 0.:
        return pose
    period = 2.*duration/round(2.*duration/w["period_s"])
    phase = tau*(elapsed/period+(.5 if w["phase"]>.5 else 0.)+.01)
    clock = tau*t/loop
    excursion, response, free, seed = CAST[uid]
    hand, beat, answer = _exchange(uid, t, loop)
    energy = move*(.93+.095*sin(7*clock+seed)+.051*cos(3*clock-seed))
    # A modest lead into weight transfer. The rigid chest shares both hip
    # sockets, so the real stance and swing ankles must close both legs.
    twist = energy*(-excursion*cos(phase+.44)+.31*free*sin(2.*phase-.31)
                    +.25*sin(5.*clock+seed)+.48*hand*beat)
    out = pose.copy()
    e, n, h, pitch, yaw = pose["torso"]
    out["torso"] = (e,n,h,pitch,yaw+twist)
    heading = pose["shoe_l"][4]
    east, north = sin(radians(heading)), cos(radians(heading))
    for sign, side in ((1, "_l"), (-1, "_r")):
        hip = _joint(out["torso"], 0., .097*sign, scale)
        foot = pose["shoe"+side]
        de, dn = (foot[0]-hip[0])/scale, (foot[1]-hip[1])/scale
        _leg(out, side, hip, de*east+dn*north, dn*east-de*north,
             (h-foot[2])/scale, heading, scale)

        # Lead with the humerus, trail a little at the wrist. Preserve the
        # paired gestures on their existing side and clock. A sleeve clears
        # the coat on the back stroke and comes in again past the hip.
        upper, lower = pose["upper"+side], pose["lower"+side]
        weight = energy*response*(1.+.11*sign*free)
        if sign == hand:
            weight *= 1.-.94*max(beat,answer)
        wave, rate = -sign*cos(phase), sign*sin(phase)
        drift = sin(5.*clock+seed+1.43*sign)
        arm = upper[3]+weight*(2.48*rate+1.08*wave+.67*drift-.44)
        wrist = lower[3]+weight*(1.69*wave-1.36*rate+.77*drift+1.34)
        # Retain a soft elbow as the wrist trails the jacket.
        wrist += max(0., 12.-(wrist-arm))**2/28.
        # The cut now has its own elbow room. Ease R32's large lateral
        # excursion instead of adding another yaw swing to that allowance.
        elbow_yaw = upper[4]+twist+.48*move*(yaw-upper[4])-sign*weight*(.68*wave+.69*rate)
        wrist_yaw = lower[4]+twist+sign*weight*(2.94*wave-.96*rate+.72*drift)
        shoulder = _joint(out["torso"], -.453, .207*sign, scale)
        out["upper"+side] = (*shoulder, arm, elbow_yaw)
        elbow = _joint(out["upper"+side], .305, 0., scale)
        out["lower"+side] = (*elbow, wrist, wrist_yaw)

    # Keep the head stabilised, including the look-ahead of both pupils.
    # Move the entire facial rig by exactly the neck socket displacement.
    neck = _joint(out["torso"], -PIVOT, 0., scale)
    dx, dy = neck[0]-pose["head"][0], neck[1]-pose["head"][1]
    for name in ("head", "lids", "eye_l", "eye_r"):
        x, y, z, a, b = pose[name]
        out[name] = (x+dx, y+dy, z, a, b)
    return out
