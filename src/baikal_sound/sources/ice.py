"""Baikal ice at sunset. The sheet cracks as it cools and contracts.

At distances of 100 to 400 m, dispersion in the ice is too weak to produce the long
descending "pew" sweep. The design therefore omits it.
"""
import math

import numpy as np

from ..constants import SR
from ..dsp import bp, dist_lp, env, hp, lp, peaknorm, rms, unit
from ..score import (BOOMS, CRACKS, GROANS, TICK_BEARING, TICK_DISTANCE, TICK_END, TICK_RATE,
                     TICK_START)
from ..stem import Stem

REF_ICE = 120.0             # distance-gain reference for ice sources (m)


def crack(rng, dist):
    """Synthesize a nearby crack.

    After the initial rifle-shot snap, a short run of micro-fractures follows the
    traveling crack. The plate adds a dull thud underneath.
    """
    m = int(1.6 * SR)
    tm = np.arange(m) / SR
    out = np.zeros(m + SR // 4)
    k = int(0.03 * SR)
    tk = np.arange(k) / SR
    snap = hp(rng.standard_normal(k) * np.exp(-tk / 0.0025) * np.minimum(1, tk / 0.0003), 350)
    out[:k] += peaknorm(snap, 1.0)
    run = rng.uniform(0.15, 0.45)
    times = np.cumsum(rng.exponential(run / 40, 60))
    times = times[times < run]
    for tr in times:
        i0 = int((0.004 + tr) * SR)
        kk = int(0.006 * SR)
        a = np.exp(-tr / (run * 0.6)) * rng.uniform(0.25, 0.7)
        out[i0:i0 + kk] += hp(rng.standard_normal(kk) * np.exp(-np.arange(kk) / SR / 0.0012), 600) * a
    out[:m] += peaknorm(lp(rng.standard_normal(m) * np.exp(-tm / 0.06) * np.minimum(1, tm / 0.004), 150), 0.75)
    out[:m] += peaknorm(lp(rng.standard_normal(m) * np.exp(-tm / 0.40), 240), 0.16)
    return dist_lp(out, dist, 70.0, floor=400.0)


def boom(rng, dist):
    """Synthesize a distant crack in the main sheet as a low thump followed by rolling aftershocks."""
    n = int(4.5 * SR)
    out = peaknorm(lp(rng.standard_normal(n) * env(n, 0.012, 0.25), 110, 4), 1.0)
    out += peaknorm(lp(rng.standard_normal(n) * env(n, 0.06, 1.3), 70, 4), 0.55)
    for _ in range(int(rng.integers(3, 6))):
        i0 = int(rng.uniform(0.12, 1.3) * SR)
        m = int(0.8 * SR)
        out[i0:i0 + m] += peaknorm(lp(rng.standard_normal(m) * env(m, 0.01, 0.15), 140), rng.uniform(0.3, 0.6))
    k = int(0.02 * SR)
    snap = hp(rng.standard_normal(k) * env(k, 0.0005, 0.004), 300)
    out[:k] += peaknorm(snap, 0.2)
    return dist_lp(out, dist, 80.0, floor=250.0)


def groan(rng, dur):
    """Synthesize a grinding pressure ridge from irregular stick-slip pulses through broad low resonances, with added grit."""
    n = int((dur + 0.6) * SR)
    t, times = 0.0, []
    while t < dur:
        t += (1.0 / (10 + 30 * math.sin(math.pi * t / dur) ** 1.3)) * math.exp(0.35 * rng.standard_normal())
        times.append(t)
    idx = (np.array(times) * SR).astype(int)
    idx = idx[idx < n]
    imp = np.zeros(n)
    imp[idx] = rng.lognormal(0, 0.5, len(idx))
    s = bp(imp, 60, 220, 1) + 0.6 * bp(imp, 200, 600, 1)
    s += unit(bp(rng.standard_normal(n), 80, 900)) * rms(s) * 0.55
    return s * np.sin(np.pi * np.clip(np.arange(n) / SR / dur, 0, 1)) ** 0.8


def tick(rng):
    """Synthesize a micro-crack as a click of band-limited noise lasting 1 to 2 ms."""
    k = int(0.03 * SR)
    tk = bp(rng.standard_normal(k) * env(k, 0.0002, 0.0014), 1200, 7000)
    return np.concatenate([tk, np.zeros(SR // 8)])


def ice(ctx):
    """Render the ice events from the score (BOOMS, CRACKS and GROANS) with scattered micro-cracks."""
    lis, rng, track = ctx.listener, ctx.rng, ctx.scene.track
    stem = Stem('ice')

    def place(t, d, az):
        return lis.spatial_at(t, lis.lake_point(t, d, az, track), REF_ICE)

    for ta, d, size, az in BOOMS:
        g, pan, dist = place(ta, d, az)
        stem.put(boom(rng, dist) * 3.0 * size, ta, pan, g)
    for ta, d, az in CRACKS:
        g, pan, dist = place(ta, d, az)
        stem.put(crack(rng, dist) * 0.65, ta, pan, g)
    for ta, d, dur, az in GROANS:
        g, pan, dist = place(ta, d, az)
        stem.put(dist_lp(peaknorm(groan(rng, dur), 0.35), dist, 70.0), ta, pan, g)
    ta, ticks = TICK_START, 0
    while ta < TICK_END:
        ta += rng.exponential(1 / TICK_RATE)
        g, pan, dist = place(ta, rng.uniform(*TICK_DISTANCE), rng.uniform(*TICK_BEARING))
        stem.put(dist_lp(peaknorm(tick(rng), 0.15), dist, 70.0), ta, pan, g * rng.uniform(0.5, 1.0))
        ticks += 1
    ctx.info['ice_ticks'] = ticks
    return stem
