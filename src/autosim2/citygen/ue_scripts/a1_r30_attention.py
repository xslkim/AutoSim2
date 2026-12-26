"""48 s head performance for stationary figures. The authored rest pose is frame zero."""
from math import sin, tau

# Start, turn duration, fixation, release, yaw and pitch deltas. The street-side
# group looks up in sequence. Serve / collect has a lead, a response and a nod.
_BEATS = {
    "MeetGuest": ((.5,.54,2.65,.84,-12,2), (6.37,.71,3.05,.89,-16,5), (12.86,.44,1.75,.52,-7,-3), (21.54,.68,2.03,.87,-15,3), (26.33,.41,1.04,.49,-8,-4), (35.47,.53,3.38,.86,-12,2), (42.04,.61,.93,.63,-8,4)),
    "MeetGuide": ((.98,.61,1.74,.68,7,-2), (4.83,.75,2.61,1.01,-8,2), (8.53,.56,.74,.49,8,-4), (15.7,.63,2.75,.79,11,-2), (22.29,.49,2.11,.71,9,-4), (31.13,.63,1.64,.89,-8,2), (36.24,.68,1.85,.6,12,-3)),
    "MeetCycle": ((1.18,.49,1.48,.7,9,4), (8.35,.78,.94,.85,-8,5), (16.41,.67,1.85,.89,11,4), (20.53,.46,1.53,.55,6,-4), (29.09,.49,2.53,.64,-9,4), (36.88,.64,1.26,.55,9,5), (42.08,.73,2.2,.93,8,4)),
    "ScooterStop": ((1.4,.58,2,.91,11,3), (10.16,.67,.72,.84,-10,-3), (24.31,.42,1.72,.65,12,1), (37.71,.49,1.23,.5,-9,4)),
    "ScooterPhone": ((2.3,.52,2,.65,6,7), (14.39,.38,.62,.39,-4,2), (29.66,.44,1.3,.65,5,8), (41.3,.53,.92,.79,-6,6)),
    "Bench": ((1.2,.64,1.3,.85,11,8), (16,.55,.58,.68,5,4), (36,.63,2,.9,-10,7)),
    "Wait_14": ((.68,.43,2.7,.8,9,6), (14.8,.59,.6,1,-8,4), (24,.54,2,.88,6,7), (42,.37,.7,.5,-6,5)),
    "Wait_15": ((.32,.48,1.3,.62,15,4), (6,.63,2,.65,-12,-3), (17.2,.72,.75,.75,10,3), (34,.46,1.3,.71,-13,3)),
    "Cafe": ((4,.57,1.5,.89,-7,5), (22,.45,.92,.73,8,6), (29,.66,3,.99,4,5)),
    "Server": ((3,.56,.8,.46,-6,-3), (6,.39,1,.75,7,4), (14.8,.31,.18,.41,1,-3.6), (26,.54,1.1,.8,13,-2), (40,.54,2,.78,8,3)),
    "Counter": ((4.3,.46,.32,.6,6,-3), (7.2,.32,.09,.45,0,-3.4), (13.8,.49,1.6,.54,9,5), (29,.55,.75,.5,11,2), (39.3,.65,.7,.4,-5,-2)),
    "Shopper": ((3,.47,.54,.75,-9,6), (9.6,.38,.76,.64,8,5), (26,.72,2,.55,5,7), (37,.58,2,.78,-7,6)),
    "Takeaway": ((1.3,.44,1.1,.58,11,5), (12,.65,2.2,.56,-8,-4), (30,.62,.66,.82,10,4), (44,.47,.92,.62,6,-4)),
    "Exit": ((2,.7,1,.66,-12,-3), (12,.58,2,.55,8,4), (16.65,.52,1.45,.81,13,5), (22,.66,.74,.82,-13,-4), (36.4,.48,2,.7,10,4)),
    "Reader": ((4,.4,.8,.6,6,4), (13.7,.48,1.2,.7,-4,5), (18.21,.37,.66,.59,-7,5.3), (29,.72,2.2,.91,6,4), (43,.44,.6,.56,-6,4)),
    "Wait_01": ((6,.52,.83,.94,7,5), (14,.49,1.1,.55,-6,4), (31.5,.32,.99,.66,5,5)),
    "Wait_08": ((2.8,.55,1.18,.73,-8,6), (22.2,.46,.73,.73,8,6), (40.4,.54,2,.8,8,5)),
    "Wait_13": ((1.8,.62,1.35,.9,-11,7), (19,.58,.63,.85,9,6), (32,.76,2,.86,-9,6), (43,.58,.32,.78,7,5)),
}


def _ease(u):
    x = min(1.,max(0.,u))
    return x*x*x*(10+x*(-15+6*x))


def angles(w, seconds):
    role=w["role"]
    cycle=seconds%48.
    phase=tau*cycle/48.
    key=sum(map(ord,role))
    yaw=.42*sin(phase*(7+key%12))+.18*sin(phase*(17+key%19))
    pitch=.26*sin(phase*(11+key%11))+.13*sin(phase*(26+key%21))
    for start,turn,hold,release,h,v in _BEATS[role]:
        t=cycle-start
        if 0 < t < turn+hold+release:
            k=_ease(t/turn)*_ease((turn+hold+release-t)/release)
            yaw+=k*h
            pitch+=k*v
    return pitch, w["bearing_deg"]-90.+yaw


def sequence(ue, scene, by_name, bind, last):
    for w in scene["r30_waiters"]:
        channels,_=bind(by_name[w["head_id"]])
        for f in range(last+1):
            key=ue.FrameNumber(f)
            for k,v in enumerate(angles(w,f/24.),4):
                channels[k].add_key(key,v,interpolation=ue.MovieSceneKeyInterpolation.LINEAR)
    ue.log("AS2_WAITERS "+str(len(scene["r30_waiters"])))


def capture(ue, scene, by_name, seconds, snapshot):
    for w in scene["r30_waiters"]:
        actor=by_name[w["head_id"]]
        pitch,yaw=angles(w,seconds)
        actor.set_actor_rotation(ue.Rotator(pitch=pitch,yaw=yaw,roll=0.),False)
        if snapshot is not None:
            pos,rot=actor.get_actor_location(),actor.get_actor_rotation()
            snapshot[w["head_id"]]=[pos.x,pos.y,pos.z,rot.pitch,rot.yaw,rot.roll]
