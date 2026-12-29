"""Locomotive air horn, synthesized as a diaphragm horn with a 370 Hz fundamental."""
import numpy as np

from ..constants import C_AIR, N, PRE, SR
from ..dsp import bp, hp, lp, sstep, unit
from ..geometry.train import HORN_HEIGHT, HORN_OFFSET
from ..score import HORN_DURATION, HORN_LEAD, HORN_SEARCH
from ..stem import Stem

# echoes from the forested cutting behind the line and then from the distant hills,
# as (delay in s, gain, low-pass cutoff in Hz, pan)
ECHOES = ((0.42, 0.20, 2200.0, 0.35), (1.15, 0.11, 1400.0, -0.45), (2.6, 0.06, 900.0, 0.2))


def typhon(dur=HORN_DURATION, f0=370.0, seed=7):
    """Synthesize the diaphragm air horn.

    The source is a train of Rosenberg-type flow pulses that open slowly and close
    quickly. Their rate starts flat and rises to pitch as the air pressure builds. The
    pulses carry period jitter and shimmer. At low pressure, during the onset and the
    release, alternate pulses are weaker. The horn bell is modeled as a high-pass filter
    with a broad lift and without narrow resonances.
    """
    r = np.random.default_rng(seed)
    n = int((dur + 0.7) * SR)
    t = np.arange(n) / SR
    att, rel = 0.075, 0.18
    pres = sstep(t / att) * sstep((dur - t) / rel)
    jit = lp(r.standard_normal(n), 30.0)
    jit = 0.0028 * jit / (np.abs(jit).max() + 1e-9)
    f = f0 * (1 - 0.075 * (1 - sstep(t / 0.11)) - 0.04 * (1 - sstep((dur - t) / rel)) + jit
              + 0.0012 * np.sin(2 * np.pi * 4.6 * t))
    ph = np.cumsum(f) / SR
    frac = ph % 1.0
    Tp, Tn = 0.34, 0.11
    flow = np.where(frac < Tp, 0.5 * (1 - np.cos(np.pi * frac / Tp)),
                    np.where(frac < Tp + Tn, np.cos(0.5 * np.pi * (frac - Tp) / Tn), 0.0))
    cyc = np.floor(ph).astype(int)
    shim = 1 + 0.03 * r.standard_normal(cyc.max() + 2)[cyc]
    # weaken alternate cycles at low pressure (period doubling) for a rough onset and release
    rough = 1 - 0.35 * (1 - sstep(pres * 1.6)) * (cyc % 2)
    flow = flow * shim * rough
    radiated = np.diff(flow, prepend=0.0) * SR / (2 * np.pi * f0)
    s = hp(radiated, 300.0, 2)
    s = s + 0.6 * bp(s, 650.0, 2600.0, 1)
    s = lp(s, 7000.0)
    s = unit(s * pres) * pres
    breath = bp(r.standard_normal(n), 900, 5000) * (0.5 + flow)
    return s + unit(breath) * 0.06 * pres


def horn(ctx):
    """Render one long warning blast that starts HORN_LEAD seconds before the locomotive's closest pass."""
    lis = ctx.listener
    P = ctx.on_track(HORN_OFFSET, HORN_HEIGHT)
    _, _, dist = lis.spatial(P, 30.0)
    win = (lis.times > HORN_SEARCH[0]) & (lis.times < HORN_SEARCH[1])
    t_close = float(lis.times[win][np.argmin(dist[win])])
    t_horn = t_close - HORN_LEAD
    blast = typhon()
    sig = np.zeros(N + PRE)
    i0 = PRE + int(t_horn * SR)
    sig[i0:i0 + len(blast)] += blast
    stem = Stem('horn')
    lis.moving(stem, sig, P, 30.0, absorb=450.0, lpf=3000.0)
    g0, _, d0 = lis.spatial_at(t_horn, P[int(t_horn * 100)], 30.0)
    for dly, gn, cut, pn in ECHOES:
        stem.put(lp(blast, cut), t_horn + dly + d0 / C_AIR, pn, gn * g0)
    ctx.windows['horn'] = (t_horn, t_horn + HORN_DURATION)
    ctx.info.update(t_horn=t_horn, t_close=t_close, d_close=float(dist[int(t_close * 100)]))
    return stem
