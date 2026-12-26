"""Analytic road-user profiles for a repeatable 48 second intersection take."""
import math

if __package__:
    from . import a1_r36_curve
else:
    import a1_r36_curve


def signals(t):
    """Phase trial for this shot, not a real-world controller or timing survey."""
    t=t%48.
    if t<17. or t>=39.:
        return "green","red",math.ceil(17.-t if t<17. else 65.-t)
    if t<20.:
        return "amber","red",math.ceil(20.-t)
    other="green" if 23.<=t<31. else "amber" if 31.<=t<34. else "red"
    return "red",other,math.ceil(39.-t)


def ramp(t,duration):
    """Distance in cruise seconds for an acceleration from rest."""
    if t<0.:
        return 0.
    return t*t/(2*duration) if t<duration else t-.5*duration


def progress(plan,t):
    """Signed distance from the stop line along travel, metres."""
    v=plan["speed"]
    if "depart" not in plan:
        return (t-plan["pass"]-(48. if t>=plan["cut"] else 0.))*v
    launch=plan["depart"]
    if 0<=t<launch:
        t+=48.
    if t>=launch+48.:
        return plan["hold"]+v*ramp(t-launch-48.,plan["ramp"])
    if t>=plan["cut"]:
        return plan["hold"]-v*ramp(plan["stop"]-t,plan["ramp"])
    return plan["hold"]+v*ramp(t-launch,plan["ramp"])


def seconds(car,t):
    if "plan" not in car:
        return t
    plan=car["plan"]
    return (progress(plan,t)-progress(plan,0.))/plan["speed"]


def keyframes(car,last):
    """Linear segments at full speed, 6 Hz while braking, no interpolated reset."""
    plan=car["plan"]
    cut=round(plan["cut"]*24)
    assert abs(cut/24.-plan["cut"])<1.e-7
    ticks={0,cut-1,cut,last}
    if "r36_curve" in car:
        ticks.update(a1_r36_curve.ticks(car,last,seconds))
    if "depart" in plan:
        for start in (plan["depart"],plan["depart"]+48.,plan["stop"]-plan["ramp"],plan["stop"]-plan["ramp"]-48.):
            end=start+plan["ramp"]
            ticks.update(range(max(0,round(24*start)),min(last,round(24*end))+1,4))
            ticks.update(f for f in (round(24*start),round(24*end)) if 0<=f<=last)
        if plan["depart"]>0:
            ticks.update(range(0,last+1,4))
    return [(f,seconds(car,f/24.),f==cut-1) for f in sorted(ticks)]

def bend(lane,station):
    # Identical easing and two-lane fractions as a1_r10_hongda.cross.
    u=min(1.,max(0.,(station-21.)/54.))
    v=min(1.,max(0.,(249.-station)/59.))
    smooth=lambda q:q*q*(3.-2.*q)
    return -(6.1+lane*.238)*smooth(u)*smooth(v)


def position(car,t,initial,pivot=(0.,0.),is_wheel=False):
    """ENU in metres. Initial and pivot are absolute rolling-stock coordinates."""
    step=seconds(car,t)
    if "r36_curve" in car:
        return a1_r36_curve.pose(car,step,initial,pivot,is_wheel)
    e,n=car["velocity_en_mps"]
    de,dn=step*e,step*n
    yaw=0.
    length=math.hypot(e,n)
    if car.get("axis")=="HD":
        lane=car["lane"]
        station=car["start_s"]+length*step
        skew=bend(lane,station)
        de+=n*skew/length
        dn-=e*skew/length
        angle=math.atan2(bend(lane,station+.25)-bend(lane,station-.25),.5)
        yaw=math.degrees(angle)
        if is_wheel:
            x,y=initial[0]-pivot[0],initial[1]-pivot[1]
            de+=(math.cos(angle)-1)*x+math.sin(angle)*y
            dn+=(math.cos(angle)-1)*y-math.sin(angle)*x
    return initial[0]+de,initial[1]+dn,yaw,step


_SEGMENTS=("abcdef","bc","abdeg","abcdg","bcfg","acdfg","acdefg","abc","abcdefg","abcdfg")


def indicators(t, crosswalk=False):
    main,side,count=signals(t)
    active={"RJ_"+main,"HD_"+side}
    # Give pedestrians a short clearance period before the main road reopens.
    active.add("PED_green" if (21. if crosswalk else 23.)<=t%48.<33. else "PED_red")
    if main=="green":
        if count>=10:
            active.update("T_"+c for c in _SEGMENTS[count//10])
        active.update("U_"+c for c in _SEGMENTS[count%10])
    return active
