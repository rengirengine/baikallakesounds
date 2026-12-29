"""Stem leveling, reverb sends and summing into the master bus."""
from dataclasses import dataclass

import numpy as np

from ..constants import N
from . import reverb
from .master import master


@dataclass(frozen=True)
class Level:
    """Target level for one stem.

    ``target`` is an RMS level in dBFS over ``window``. The window is a pair of times in
    seconds or the name of a window that a source reported, such as 'horn'. When
    ``window`` is None, ``target`` is a linear peak instead.
    """
    target: float
    window: object = None

    def apply(self, stem, windows):
        if stem.peak() <= 1e-9:          # leave silent stems silent, such as the flange stem on a track without tight curves
            return
        if self.window is None:
            stem.level_peak(self.target)
            return
        a, b = windows[self.window] if isinstance(self.window, str) else self.window
        stem.level_rms(a, b, self.target)


LEVELS = {
    'wind': Level(-21.5, (0.5, 29.5)),
    'snow': Level(-29.0, (0.5, 29.5)),
    'forest': Level(-26.0, (12.0, 28.0)),
    'rolling': Level(-23.5, (15.0, 22.0)),
    'joints': Level(-20.5, (15.0, 22.0)),
    'loco': Level(-26.0, (13.0, 18.0)),
    'panto': Level(0.06),
    'flange': Level(-40.0, (12.0, 24.0)),
    'horn': Level(-14.5, 'horn'),
    'ice': Level(0.85),
    'branch': Level(0.12),
}

# summing order of the stems, which affects the result in the last bit
MIX_ORDER = ('wind', 'snow', 'forest', 'rolling', 'joints', 'flange', 'loco', 'panto', 'horn', 'ice', 'branch')
BUSES = (reverb.SHORT, reverb.LONG)

GROUPS = {
    'train': ('rolling', 'joints', 'flange', 'loco', 'panto', 'horn'),
    'branch': ('branch',),
}


def level(stems, windows, levels=LEVELS):
    """Scale each stem to its target level in place."""
    for name, lv in levels.items():
        if name in stems:
            lv.apply(stems[name], windows)


def mixdown(stems, buses=BUSES, order=MIX_ORDER):
    """Return the dry sum plus the reverb returns, before the master bus."""
    L, R = np.zeros(N), np.zeros(N)
    sends = [[np.zeros(N), np.zeros(N)] for _ in buses]
    for name in order:
        if name not in stems:
            continue
        st = stems[name]
        L += st.L
        R += st.R
        for bus, acc in zip(buses, sends):
            k = bus.sends.get(name, 0.0)
            if k:
                acc[0] += st.L * k
                acc[1] += st.R * k
    for bus, acc in zip(buses, sends):
        wl, wr = bus.process(*acc)
        L += wl
        R += wr
    return L, R


def mix(stems, windows, levels=LEVELS, buses=BUSES):
    """Level the stems, sum them with their reverbs and master the result. Return the final ``(L, R)``."""
    level(stems, windows, levels)
    return master(*mixdown(stems, buses))


def group(stems, names, order=MIX_ORDER):
    """Return the dry sum ``(L, R)`` of a group of stems, such as ``GROUPS['train']``."""
    picked = [stems[n] for n in order if n in names and n in stems]
    return sum(st.L for st in picked), sum(st.R for st in picked)
