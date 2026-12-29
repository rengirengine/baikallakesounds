"""Synthetic reverbs.

Each impulse response is exponentially decaying noise, low-pass filtered and combined
with a few early reflections.
"""
from dataclasses import dataclass, field

import numpy as np
from scipy import signal

from ..constants import N, SR
from ..dsp import lp


def make_ir(sec, t60, cut, seed, early=()):
    """Return a unit-energy impulse response of ``sec`` seconds with decay time ``t60``.

    The response is low-pass filtered at ``cut`` Hz. ``early`` lists early reflections
    as ``(delay in seconds, relative gain)`` pairs.
    """
    r = np.random.default_rng(seed)
    n = int(sec * SR)
    t = np.arange(n) / SR
    h = r.standard_normal(n) * 10 ** (-3 * t / t60)
    k = int(0.008 * SR)
    h[:k] *= np.linspace(0, 1, k)
    h = lp(h, cut)
    for d, gn in early:
        i = int(d * SR)
        h[i:i + 96] += gn * r.standard_normal(96) * np.sqrt((h ** 2).sum() / n) * 6
    return h / np.sqrt((h ** 2).sum())


@dataclass(frozen=True)
class ReverbBus:
    """Reverb send bus. Each stem sends the fraction ``sends[name]`` of its signal to the bus. The reverb returns at level ``wet``."""
    seconds: float
    t60: float
    cutoff: float
    early: tuple
    wet: float
    sends: dict = field(default_factory=dict)
    seeds: tuple = (71, 72)     # noise seeds for the left and right channels

    def process(self, bus_l, bus_r):
        """Return the wet ``(left, right)`` signal for the summed sends."""
        out = []
        for x, seed in ((bus_l, self.seeds[0]), (bus_r, self.seeds[1])):
            ir = make_ir(self.seconds, self.t60, self.cutoff, seed + int(self.seconds * 10), self.early)
            out.append(signal.fftconvolve(x, ir)[:N] * self.wet)
        return out


# short reverb for the train, representing the cutting and the nearby trees
SHORT = ReverbBus(1.2, 0.7, 4500.0, ((0.045, 0.6), (0.11, 0.35)), wet=0.6,
                  sends=dict(joints=0.10, rolling=0.05, loco=0.08, panto=0.1, branch=0.2, forest=0.04, flange=0.05))
# long, dark reverb for the ice and the horn, representing the bay and the hills
LONG = ReverbBus(3.5, 2.6, 2500.0, ((0.21, 0.5), (0.47, 0.35), (0.83, 0.2)), wet=0.7,
                 sends=dict(horn=0.30, ice=0.5, joints=0.03))
