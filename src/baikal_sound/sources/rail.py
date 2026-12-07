"""Wheels on rails: joint hits, rolling roar and flange rub.

25 m jointed rail (R65) with aligned joints, as on the line in 1990. Every axle crosses
every joint, so the bogie geometry sets the rhythm: Co-Co bogies (2.3 m) give the
engine's "ta-ta-tam", the cars' 2.4 m bogies give "ta-tam" pairs.
"""
import numpy as np

from ..constants import C_AIR, N, SR
from ..dsp import bp, dist_lp, hp, lfo, lp, pink, sstep, unit
from ..stem import Stem

RAIL_LENGTH = 25.0
JOINT_PHASE = 11.3          # joints at s0 - 800 + 11.3 + 25 k (the picture's visible joints sit here)


def joint_hit(rng, heavy, dist):
    """A wheel crossing a rail joint in hard frost: the step-up click, a short metallic
    edge (band-limited noise, no sine partials), the unsprung mass thumping down, and
    the sleeper/ballast knock."""
    n = int(0.30 * SR)
    t = np.arange(n) / SR
    click = hp(rng.standard_normal(n) * np.exp(-t / 0.0016) * np.minimum(1.0, t / 0.0002), 900) * 0.9
    edge = bp(rng.standard_normal(n) * np.exp(-t / 0.010), 1300, 5200) * 0.55
    thump = lp(rng.standard_normal(n) * np.exp(-t / (0.055 if heavy else 0.036)) * np.minimum(1.0, t / 0.002), 170) * (3.0 if heavy else 2.0)
    knock = bp(rng.standard_normal(n) * np.exp(-t / 0.024), 210, 720) * 1.3
    s = click + edge + thump + knock
    if heavy:
        s *= 1.3
    return dist_lp(s, dist, ref=22.0, top=15500.0, floor=500.0) * rng.uniform(0.8, 1.15)


def joints(ctx):
    """Every axle over every joint it crosses during the shot."""
    sc, lis, rng = ctx.scene, ctx.listener, ctx.rng
    stem = Stem('joints')
    stations = np.arange(sc.s0 - 800 + JOINT_PHASE, sc.s0 + 1100, RAIL_LENGTH)
    hits = 0
    for off, heavy in sc.consist.axles():
        for J in stations:
            te = (J + off - sc.s0) / sc.train_speed
            if not (-1.0 < te < 30.0):
                continue
            g, pan, dist = lis.spatial_at(te, sc.track.pos(J) + np.array([0, 0.2, 0]), 22.0)
            if g < 0.02:
                continue
            stem.put(joint_hit(rng, heavy, dist), te + dist / C_AIR, pan, g)
            hits += 1
    ctx.info['joint_hits'] = hits
    return stem


def rolling(ctx):
    """Rolling roar, low rumble and snow hiss from every bogie, each with its own slow swell."""
    lis, rng = ctx.listener, ctx.rng
    stem = Stem('rolling')
    n_long = N + 50 * SR
    base_hi = unit(bp(pink(n_long, 61, 0.6), 300, 2600))
    base_lo = unit(lp(rng.standard_normal(n_long), 120))
    base_sn = unit(bp(rng.standard_normal(n_long), 2800, 9000))
    for k, (off, heavy) in enumerate(ctx.scene.consist.bogies()):
        g, pan, dist = lis.spatial(ctx.on_track(off, 0.4), 22.0)
        o = int(((k * 3.71) % 45.0) * SR)       # each bogie reads its own stretch of the noise
        am = 1.0 + 0.18 * lfo(1.2, 100 + k)
        hi = lis.up(g / (1 + dist / 80.0) * am)
        lo = lis.up(g * am)
        y = base_hi[o:o + N] * hi + base_lo[o:o + N] * lo * 0.9 + base_sn[o:o + N] * hi * 0.22
        stem.full(y * (1.35 if heavy else 1.0), lis.up(pan))
    return stem


def flange(ctx):
    """Broadband flange rub on the tighter curves (radius under ~420 m), never a tonal squeal."""
    lis, rng, track = ctx.listener, ctx.rng, ctx.scene.track
    stem = Stem('flange')
    kmax = 0.0
    for k, (off, _) in enumerate(ctx.scene.consist.bogies()):
        kap = track.curvature(ctx.front - off)
        kmax = max(kmax, float(kap.max()))
        wgt = np.clip((kap - 1 / 420.0) / (1 / 170.0 - 1 / 420.0), 0, 1)
        if wgt.max() < 0.05:
            continue
        g, pan, dist = lis.spatial(ctx.on_track(off, 0.3), 18.0)
        gate = sstep((0.5 + 0.5 * lfo(2.5, 300 + k) - 0.45) * 3.0)
        y = bp(rng.standard_normal(N), 1800, 6000)
        stem.full(y * lis.up(wgt * gate * g / (1 + dist / 60.0)), lis.up(pan))
    ctx.info['max_curvature'] = kmax
    return stem
