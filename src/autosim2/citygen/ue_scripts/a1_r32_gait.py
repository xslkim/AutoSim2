"""R32 walking upper-body detail, between the R27 legs and the R23 neck.

The rigid torso is also the pelvis. Pitching about its lateral axis preserves
both hip sockets exactly. Neither a root translation nor a yaw correction
would have this property. Shoulder caps articulate about the R08 sockets.
"""
from math import cos, radians, sin, tau

if __package__:
    from .a1_r21_gesture import _ease, _joint, _pulse
else:
    from a1_r21_gesture import _ease, _joint, _pulse


# Sleeve travel, chest inclination, freer arm (+1 left), rhythm offset.
# The shoulder straps and satchels belong to the chest, watches to the wrist.
CAST = {
    "R08_Walk_00": (1.04, .79, -1, .31),   # backpack, brisk pace
    "R08_Walk_03": (.87, .34, -1, 2.16),   # crossing the steps forecourt
    "R14_Walk_00": (1.02, .59, -1, 4.27),  # speaking first
    "R14_Walk_01": (.94, .68, 1, 5.06),    # answering
}


def _exchange(uid, t, loop):
    """A low one-handed conversational beat, changing sides on the return.

    Follow the R21 paired glance and allow the forearm to settle after the
    shoulder. The first movement straddles the loop boundary.
    """
    if uid == "R14_Walk_00":
        beats = ((-.22, -1, 1.), (loop*.5+1.19, 1, .71))
    elif uid == "R14_Walk_01":
        beats = ((.84, 1, .73), (loop*.5+.24, -1, .87))
    else:
        return 0, 0., 0.
    for at, hand, gain in beats:
        arm = gain*_pulse(t, at, 1.39, loop)
        fore = gain*_pulse(t, at+.098, 1.31, loop)
        if arm or fore:
            return hand, arm, fore
    return 0, 0., 0.


def natural(w, seconds, pose):
    """Return a new body pose, leaving contacts, cadence and neck solve intact."""
    uid = w.get("id")
    if uid not in CAST or not w.get("r32_gait") or w.get("r21_cross"):
        return pose
    duration = w["length_m"]/w["speed_mps"] + .66
    loop = w.get("loop_s", 2.*(duration+1.30))
    t = seconds % loop
    elapsed = (t+w["offset_s"]) % (duration+1.30)
    cruise = _ease(elapsed/.71)*_ease((duration-elapsed)/.78)
    if cruise <= 0.:
        return pose

    # Same half-step quantisation and side as the R08 shoe anchors. Slower
    # envelopes are integral harmonics, so the loop is independent of FPS.
    period = 2.*duration/round(2.*duration/w["period_s"])
    a = tau*(elapsed/period + (.5 if w["phase"] > .5 else 0.) + .01)
    clock = tau*t/loop
    amplitude, lean, free, seed = CAST[uid]
    energy = .91 + .12*cos(5*clock+seed) + .07*sin(8*clock-2*seed)
    breath = sin(10*clock+seed)
    side, beat, settle = _exchange(uid, t, loop)
    e, n, z, pitch, yaw = pose["torso"]
    # Yield at weight transfer and recover as the stance leg straightens.
    # Replace part of R21's double-frequency nod with a slower asymmetry.
    incline = (-lean + .42*breath + .27*cos(4*clock-seed)
               + .61*free*sin(a-.46) + .37*sin(2*a-1.16)
               - .45*sin(2*a+.27) - .78*beat)
    out = pose.copy()
    out["torso"] = (e, n, z, pitch+incline*cruise, yaw)
    for suffix, sign in (("_l", 1), ("_r", -1)):
        upper, lower = pose["upper"+suffix], pose["lower"+suffix]
        drive = -sign*cos(a)
        velocity = sign*sin(a)
        # Sleeve opens over the back stroke. The forearm trails its socket,
        # folding on the forward stroke before the next change of direction.
        weight = energy*amplitude*(1.+.14*free*sign)
        upper_delta = (weight*(1.68*drive-.91*velocity)
                       + .84*sin(2*a-.87) + .81*sign*breath)
        lower_delta = (weight*(1.92*drive-3.76*velocity)
                       + 1.07*cos(2*a-.61) + 1.29*sin(7*clock+sign*seed))
        # Open the arc around the trousers. With no roll channel, horizontal
        # reach reverses as each segment crosses vertical. Follow the actual
        # sleeve pitch instead of applying a fixed abduction to both strokes.
        turn = sign*(-6.7*sin(radians(4.*upper[3])) + .8*velocity)
        wrist = sign*(-8.7*sin(radians(4.3*lower[3])) + .85*breath)
        if sign == side:
            # Almost still upper sleeve, elbow doing most of the work. Open
            # toward the listener only while the wrist clears the jacket.
            upper_delta += beat*(5.4-upper[3]-upper_delta)
            lower_delta += settle*(47.-lower[3]-lower_delta)
            turn += beat*(yaw-sign*4.1-upper[4]-turn)
            wrist += settle*(yaw-sign*7.7-lower[4]-wrist)
        shoulder = _joint(out["torso"], -.453, .207*sign, w["scale"])
        arm = (*shoulder, upper[3]+cruise*upper_delta, upper[4]+cruise*turn)
        elbow = _joint(arm, .305, 0., w["scale"])
        out["upper"+suffix] = arm
        out["lower"+suffix] = (*elbow, lower[3]+cruise*lower_delta,
                               lower[4]+cruise*wrist)
    return out
