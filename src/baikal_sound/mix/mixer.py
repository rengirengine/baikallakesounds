"""Layering: per-stem target levels, reverb sends, and the sum into the master bus."""
from dataclasses import dataclass

import numpy as np

from ..constants import N
from . import reverb
from .master import master


@dataclass(frozen=True)
class Level:
    """A stem's target: RMS in dBFS over a window (seconds, or the name of a window
    a source reported, such as 'horn'), or a linear peak if ``window`` is None."""
    target: float
    window: object = None

    def apply(self, stem, windows):
        if stem.peak() <= 1e-9:          # a silent stem (e.g. no tight curves) stays silent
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

# the order stems are summed in (it only matters in the last bit)
MIX_ORDER = ('wind', 'snow', 'forest', 'rolling', 'joints', 'flange', 'loco', 'panto', 'horn', 'ice', 'branch')
BUSES = (reverb.SHORT, reverb.LONG)

GROUPS = {
    'train': ('rolling', 'joints', 'flange', 'loco', 'panto', 'horn'),
    'branch': ('branch',),
}


def level(stems, windows, levels=LEVELS):
    """Scale every stem to its target level, in place."""
    for name, lv in levels.items():
        if name in stems:
            lv.apply(stems[name], windows)


def mixdown(stems, buses=BUSES, order=MIX_ORDER):
    """Dry sum plus reverb returns, before the master bus."""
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
    """Level the stems, sum them with their reverbs and master: final (L, R)."""
    level(stems, windows, levels)
    return master(*mixdown(stems, buses))


def group(stems, names, order=MIX_ORDER):
    """Dry sum (L, R) of a group of stems, e.g. GROUPS['train']."""
    picked = [stems[n] for n in order if n in names and n in stems]
    return sum(st.L for st in picked), sum(st.R for st in picked)
