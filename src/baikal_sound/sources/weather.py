"""Weather sounds, including the wind, blowing snow over the ice and the taiga.

Gust-driven layers follow the traveling gust that bends the trees in the picture. The
gust controls their gain alone. Filter frequencies stay fixed to avoid a "whoosh".
"""
import math
from dataclasses import dataclass

import numpy as np
from scipy.spatial import cKDTree

from ..constants import C_AIR, N, SR
from ..dsp import bp, dist_lp, hp, lfo, lfo_audio, lp, peaknorm, pink, rms, smooth, unit
from ..geometry.gust import gust
from ..score import CREAK_TIMES
from ..stem import Stem

EAR_LAG = 0.35              # delay of each gust at the right ear relative to the left (s)
FOREST_EDGE = 28.0          # distance inland of the track at which the forest gust is sampled (m)
CANOPY_HEIGHT = 12.0        # canopy height used for the camera's distance to the trees (m)


@dataclass
class Gusts:
    at_eye: np.ndarray      # gust at the camera mixed with a slow random component, from 0 to 1
    in_forest: np.ndarray   # gust at the forest edge in the camera's view, from 0 to 1


def gusts(ctx):
    """Return the gust strength at the camera and in the trees at control rate. The values are computed once per render and cached."""
    if 'gusts' not in ctx.cache:
        sc, lis = ctx.scene, ctx.listener
        g_eye = gust(lis.eye[:, [0, 2]], lis.times, sc.wind)
        lead = sc.camera.column('lead', lis.times)
        sv = ctx.front - lead
        _, side = sc.track.frame(sv)
        fpos = sc.track.pos(sv) + side * FOREST_EDGE
        g_forest = gust(fpos[:, [0, 2]], lis.times, sc.wind)
        slow = 0.5 + 0.5 * lfo(0.15, 7)
        ctx.cache['gusts'] = Gusts(np.clip(smooth(0.62 * g_eye + 0.38 * slow, 0.8), 0, 1),
                                   np.clip(smooth(0.75 * g_forest + 0.25 * slow, 1.2), 0, 1))
    return ctx.cache['gusts']


def _wind_channel(ctx, seed, lag):
    """Return one channel of broadband wind.

    Gust strength cross-fades three fixed bands, a dark hush, a body and a bright edge.
    The loudness and the spectral tilt change with the gust, while the filter
    frequencies stay fixed.
    """
    lis = ctx.listener
    g = lis.up(lis.shift(gusts(ctx).at_eye, lag))
    base = pink(N, seed, 1.15)
    dark = lp(base, 320.0, 2)
    body = bp(base, 220.0, 1700.0, 2)
    bright = bp(base, 1500.0, 6500.0, 2)
    flutter = 1 + 0.22 * lfo_audio(6.0, seed + 1) * (0.3 + g)
    return (unit(dark) * (0.45 + 0.9 * g) + unit(body) * (0.12 + 0.95 * g ** 1.4) + unit(bright) * (0.03 + 0.35 * g ** 2.2)) * flutter


def wind(ctx):
    """Render the wind as decorrelated pink noise for each ear, with the right ear lagging the gust."""
    stem = Stem('wind')
    stem.L += _wind_channel(ctx, 11, 0.0)
    stem.R += _wind_channel(ctx, 12, EAR_LAG)
    return stem


def _snow_channel(ctx, seed, lag):
    """Return one channel of drifting snow.

    Above a saltation threshold, the density of grain impacts rises steeply with gust
    strength. The layer also contains a high drift hiss and becomes softer when the
    camera is high.
    """
    lis = ctx.listener
    r = np.random.default_rng(seed)
    g = lis.up(lis.shift(gusts(ctx).at_eye, lag + 0.35))
    rate = 3200.0 * np.clip(g - 0.12, 0, None) ** 2.2 + 60.0
    imp = (r.random(N) < rate / SR) * r.lognormal(0.0, 0.8, N)
    grains = lp(hp(np.minimum(imp, 3.0), 2400), 10000)
    c = 3.5 * rms(grains)
    grains = np.tanh(grains / c) * c
    drift = bp(r.standard_normal(N), 3500, 10000) * np.clip(g - 0.1, 0, None) ** 2
    near = lis.up((1.0 / (1.0 + np.maximum(lis.eye[:, 1] - 2.0, 0) / 30.0)) ** 0.5)
    return (unit(grains) * (0.15 + g) ** 1.3 + unit(drift) * 0.4) * near


def snow(ctx):
    """Render blowing snow over the smooth ice, decorrelated between the ears."""
    stem = Stem('snow')
    stem.L += _snow_channel(ctx, 21, 0.0)
    stem.R += _snow_channel(ctx, 22, 0.25)
    return stem


def _forest_proximity(ctx):
    """Return the proximity of the camera to the trees, from 0 to 1, and the nearest tree at each control time."""
    eye = ctx.listener.eye
    trees = ctx.scene.trees
    d, nearest = cKDTree(trees[:, [0, 2]]).query(eye[:, [0, 2]])
    d = np.hypot(d, eye[:, 1] - CANOPY_HEIGHT)
    return 1.0 / (1.0 + (d / 32.0) ** 1.5), nearest


def _forest_channel(ctx, seed, prox):
    """Return one channel of wind in spruce and pine needles.

    The broadband hiss has a granular flutter. It grows loud when the camera is near the
    trees while the gust passes through them.
    """
    lis = ctx.listener
    r = np.random.default_rng(seed)
    nz = r.standard_normal(N)
    shh = bp(nz, 550, 6000, 2)
    gran = 1 + 0.55 * lfo_audio(28.0, seed + 3)
    swell = lis.up(prox * (0.20 + lis.shift(gusts(ctx).in_forest, 0.45)) ** 1.3)
    return unit(shh * gran) * swell


def creak(rng, dur=1.1):
    """Synthesize a frozen trunk creaking in the wind from irregular stick-slip pulses through broad wood resonances."""
    n = int((dur + 0.3) * SR)
    t, times = 0.0, []
    while t < dur:
        t += (1.0 / (30 + 40 * math.sin(math.pi * t / dur) ** 1.5)) * math.exp(0.25 * rng.standard_normal())
        times.append(t)
    idx = (np.array(times) * SR).astype(int)
    idx = idx[idx < n]
    imp = np.zeros(n)
    imp[idx] = np.sin(np.pi * np.clip(idx / SR / dur, 0, 1)) ** 0.7 * rng.lognormal(0, 0.35, len(idx))
    s = bp(imp, 300, 900, 1) + 0.6 * bp(imp, 700, 1800, 1)
    return s + unit(bp(rng.standard_normal(n), 400, 1500)) * rms(s) * 0.25 * np.sin(np.pi * np.clip(np.arange(n) / SR / dur, 0, 1))


def forest(ctx):
    """Render the taiga hiss for each ear and two trunk creaks near the camera."""
    lis, rng, trees = ctx.listener, ctx.rng, ctx.scene.trees
    prox, nearest = _forest_proximity(ctx)
    stem = Stem('forest')
    stem.L += _forest_channel(ctx, 31, prox)
    stem.R += _forest_channel(ctx, 32, prox)
    for tc in CREAK_TIMES:
        g, pan, dist = lis.spatial_at(tc, trees[nearest[int(tc * 100)]], 20.0)
        s = creak(rng, rng.uniform(0.9, 1.3))
        stem.put(dist_lp(peaknorm(s, 0.45), dist, 40.0), tc + dist / C_AIR, pan, g)
    return stem
