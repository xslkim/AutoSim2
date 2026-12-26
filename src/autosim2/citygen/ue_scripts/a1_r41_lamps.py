"""R41 stop lamps. Shared timing for the live sequencer and the street captures."""
from __future__ import annotations

import math


def enabled(link, tick):
    on, off = link["ticks"]
    return (tick-on) % 1152 < (off-on) % 1152


def _display(actor, state):
    actor.set_actor_hidden_in_game(not state)
    actor.set_is_temporarily_hidden_in_editor(not state)


def bind(ue, links, named, seq, last):
    if last != 1152:
        raise ValueError("The road fleet needs the original 48 second loop")
    snap = ue.AttachmentRule.SNAP_TO_TARGET
    for row in links:
        lamp, vehicle = named[row["id"]], named[row["parent"]]
        lamp.static_mesh_component.set_mobility(ue.ComponentMobility.MOVABLE)
        if not lamp.attach_to_actor(vehicle, ue.Name("None"), snap, snap, snap, False):
            raise RuntimeError("Failed to mount " + row["id"])
        # The UE visibility section stores *visible* despite the bound property
        # being called bHidden. Its state changes with no linear interpolation.
        track = seq.add_possessable(lamp).add_track(ue.MovieSceneVisibilityTrack)
        track.set_property_name_and_path(ue.Name("bHidden"), "bHidden")
        section = track.add_section()
        section.set_range(0, last+1)
        channel, = section.get_channels_by_type(ue.MovieSceneScriptingBoolChannel)
        for frame in sorted({0, last, *row["ticks"]}):
            channel.add_key(ue.FrameNumber(frame), enabled(row,frame))
        _display(lamp, enabled(row,0))
    ue.log("AS2_STOP_LAMPS " + str(len(links)))


def initial(links,named):
    for row in links:
        lamp = named[row["id"]]
        if lamp.get_attach_parent_actor() != named[row["parent"]]:
            raise RuntimeError("Stop lamp attachment lost " + row["id"])
        _display(lamp,enabled(row,0))


def update(links,named,frame,first):
    for row in links:
        if first or frame % 1152 in row["ticks"]:
            _display(named[row["id"]],enabled(row,frame))


def sample(links,named):
    observed = {}
    for row in links:
        lamp,vehicle = named[row["id"]],named[row["parent"]]
        pose,ref = lamp.get_actor_location(),vehicle.get_actor_location()
        a,b=lamp.get_actor_rotation(),vehicle.get_actor_rotation()
        dp=math.dist((pose.x,pose.y,pose.z),(ref.x,ref.y,ref.z))
        da=max(abs((v-w+180.)%360.-180.) for v,w in
               ((a.pitch,b.pitch),(a.yaw,b.yaw),(a.roll,b.roll)))
        hidden=lamp.get_editor_property("hidden")
        if hidden != lamp.is_temporarily_hidden_in_editor():
            raise RuntimeError("Capture/game visibility disagreement on "+row["id"])
        observed[row["parent"]]=[not hidden,dp,da]
    return observed
