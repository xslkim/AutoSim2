"""Shared gait timing for offline UE cameras and the real-time level sequence.

World coordinates: east, north, height (metres). Body parts use local +X as
forward and +Z as up. Positive Unreal pitch swings a hanging limb forward.
Pure Python so the same solver runs in the generator and in Unreal Python.
"""
from math import acos, atan2, cos, degrees, hypot, pi, radians, sin, sqrt

UPPER = .435
LOWER = .430
ANKLE = .078
HOLD = .57
PARTS = ("torso",) + tuple(
    name + side for side in ("_l", "_r")
    for name in ("thigh", "shin", "shoe", "upper", "lower")
)


def _ease(t):
    x = max(0., min(1., t))
    return x*x*(3.-2.*x)


def _distance(span, speed, elapsed):
    # Constant velocity in mid-stride. Integrate a linear ramp at both ends.
    ramp = .66
    duration = span/speed + ramp
    if elapsed <= 0.:
        return 0.
    if elapsed >= duration:
        return span
    if elapsed < ramp:
        return .5*speed*elapsed**2/ramp
    if elapsed > duration-ramp:
        return span-.5*speed*(duration-elapsed)**2/ramp
    return (elapsed-.5*ramp)*speed


def parts(w):
    skeleton=PARTS+("head",) if "r23_gaze" in w else PARTS
    skeleton=skeleton+("lids",) if w.get("r29_lids") else skeleton
    return skeleton+("eye_l","eye_r") if w.get("r36_gaze") else skeleton


def sample(w, seconds):
    pose=_body_pose(w,seconds)
    if "r23_gaze" in w:
        if __package__:
            from .a1_r23_gaze import face
        else:
            from a1_r23_gaze import face
        pose["head"]=face(w,seconds,pose["torso"])
        if w.get("r29_lids"):
            if __package__:
                from .a1_r29_blink import blink
            else:
                from a1_r29_blink import blink
            pose["lids"]=blink(w,seconds,pose["head"])
            if w.get("r36_gaze"):
                if __package__:
                    from .a1_r36_focus import eyes
                else:
                    from a1_r36_focus import eyes
                eyes(w,seconds,pose)
    if w.get("r39_stride"):
        if __package__:
            from .a1_r39_stride import stride
        else:
            from a1_r39_stride import stride
        pose=stride(w,seconds,pose)
    return pose


def _body_pose(w, seconds):
    if w.get("r21_cross"):
        if __package__:
            from .a1_r21_crossing import crossing_pose
        else:
            from a1_r21_crossing import crossing_pose
        return crossing_pose(w,seconds,_sample)
    pose=_sample(w,seconds)
    if w.get("r21_gesture"):
        if __package__:
            from .a1_r21_gesture import gesture
        else:
            from a1_r21_gesture import gesture
        pose=gesture(w,seconds,pose)
    if w.get("r27_stride"):
        if __package__:
            from .a1_r27_stride import stride
        else:
            from a1_r27_stride import stride
        pose=stride(w,seconds,pose)
    if w.get("r32_gait"):
        if __package__:
            from .a1_r32_gait import natural
        else:
            from a1_r32_gait import natural
        pose=natural(w,seconds,pose)
    return pose


def _sample(w, seconds):
    """Pose the articulated figure with alternating world-space foot contacts.

    Returns {local part name: (east, north, z, pitch, bearing)}.
    """
    t = seconds + w["offset_s"]
    scale = w["scale"]
    period = w["period_s"]
    span = w["length_m"]
    speed = w["speed_mps"]
    duration = span/speed+.66
    turnaround = 1.30
    leg = int(t // (duration+turnaround))
    elapsed = t-leg*(duration+turnaround)
    base = w["bearing"]+180.*leg
    turn = (elapsed-duration)/turnaround
    # Five steps around alternating planted feet. The body follows the turn
    # continuously, independently of the foot holding weight on the ground.
    yaw = base+180.*_ease(turn)
    root = _distance(span,speed,elapsed)
    along = span-root if leg%2 else root
    initial = radians(w["bearing"])
    pe = w["start_en"][0] + along*sin(initial)
    pn = w["start_en"][1] + along*cos(initial)
    fwd = sin(radians(yaw)), cos(radians(yaw))
    def point(x, y, z, pitch):
        return (pe+scale*(fwd[0]*x-fwd[1]*y), pn+scale*(fwd[1]*x+fwd[0]*y),
                w["z"]+scale*z, pitch, yaw)

    # Align each stop with double support. Quantize *period*, never time, so
    # contact centres remain constant throughout a stride (even on the return).
    period = 2.*duration/round(2.*duration/period)
    phase = elapsed/period + (.5 if w["phase"]>.5 else 0.) + .035
    walking = _ease(elapsed/.58)*_ease((duration-elapsed)/.58)
    def anchor(center):
        # Any stance spanning a stop must plant exactly at the endpoint.
        if center <= (.5*HOLD+.05)*period:
            return 0.
        if center >= duration-(.5*HOLD+.05)*period:
            return span
        return _distance(span,speed,center)
    contacts = []
    # The foot rolls up at toe-off, clears the ground in swing and lands heel first.
    for sign, delta in ((1,0.),(-1,.5)):
        p = (phase+delta)%1.
        center = elapsed+(HOLD*.5-p)*period
        a,b = anchor(center),anchor(center+period)
        start = max(0.,center+.5*HOLD*period)
        end = min(duration,center+(1.-.5*HOLD)*period)
        q = max(0.,min(1.,(elapsed-start)/(end-start))) if end>start else 0.
        x = (a+(b-a)*_ease(q)-root)/scale
        lift = sin(pi*q)**2
        angle = (-16.*sin(2.*pi*q)+4.*lift)*walking
        z = ANKLE + lift*(.104*walking)
        z += max(-.19*sin(radians(angle)), .064*sin(radians(angle)), 0.)
        heading,dy = yaw,0.
        if turn>0.:
            step = 5.*turn
            heading = base
            for j,advance in ((0,45.),(2,90.),(4,45.)) if sign<0 else ((1,90.),(3,90.)):
                heading += advance*_ease(step-j)
                if j<step<j+1:
                    z += .058*sin(pi*(step-j))**2
            delta=radians(heading-yaw)
            x = .097*sign*sin(delta)
            dy = .097*sign*(cos(delta)-1.)
        contacts.append((sign,x,z,angle,heading,dy))

    # Adapt hip height to guarantee reach at double support. Lock the entire
    # stance foot; the pelvis moves over it while knee flexion absorbs the step.
    hip = .902 - .024*cos(4*pi*(phase-.035))*walking + .003*cos(2*pi*t/(w.get("loop_s",45.6)/12.))
    for _,x,z,_,_,dy in contacts:
        hip = min(hip, z+sqrt(max(.01,(UPPER+LOWER-.007)**2-x*x-dy*dy)))
    body_pitch = -1.7-1.8*walking+.68*sin(4*pi*phase)*walking
    result = {"torso":point(0.,0.,hip,body_pitch)}
    for sign,x,z,angle,heading,dy in contacts:
        suffix = "_l" if sign>0 else "_r"
        d = hypot(x,hip-z)
        angle_a = atan2(x,hip-z) + acos(max(-1.,min(1., (d*d+UPPER**2-LOWER**2+dy*dy)/(2*UPPER*d))))
        kx, kz = UPPER*sin(angle_a), hip-UPPER*cos(angle_a)
        angle_b = -atan2(hypot(x-kx,dy),kz-z) if dy else atan2(x-kx,kz-z)
        calf_yaw = yaw+degrees(atan2(dy,kx-x)) if dy else yaw
        ly = .097*sign
        result["thigh"+suffix] = point(0.,ly,hip,degrees(angle_a))
        result["shin"+suffix] = (*point(kx,ly,kz,degrees(angle_b))[:4],calf_yaw)
        result["shoe"+suffix] = (*point(x,ly+dy,z,angle)[:4],heading)
        swing = -sign*cos(2*pi*(phase-.025))*walking
        arm = -7. + 17.*swing
        forearm = arm + 17. + 7.*swing
        px = -.453*sin(radians(body_pitch))
        pz = hip+.453*cos(radians(body_pitch))
        result["upper"+suffix] = point(px,.207*sign,pz,arm)
        result["lower"+suffix] = point(px+.305*sin(radians(arm)),.207*sign,
                                         pz-.305*cos(radians(arm)),forearm)
    return result


def wheel_pitch(velocity, radius, time):
    return -degrees(hypot(*velocity)*time/radius)
