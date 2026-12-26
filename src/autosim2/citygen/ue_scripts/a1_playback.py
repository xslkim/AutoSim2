"""Continuous vehicle motion for game playback; time in seconds, positions in cm."""
from math import ceil, cos, pi


def position_keys(car,last):
    """Wrap only in the designated out-of-shot interval.

    Hold the last pre-wrap pose for one tick. Interpolating across the seam
    would drive a vehicle backwards through the whole corridor.
    """
    if "wrap_s" not in car:
        return [(0,0.,False),(last,21.,False)]
    cut=max(1,min(last,int(ceil(24*car["wrap_s"]))))
    frames=sorted(set((0,cut-1,cut,last)))
    return [(f,(f if f<cut else f-last)/24.,f==cut-1) for f in frames]


def dolly_key(f,last):
    return .5-.5*cos(2.*pi*f/last)
